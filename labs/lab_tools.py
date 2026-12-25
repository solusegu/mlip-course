"""Helpers for the course's Colab notebooks (notebooks/): practice data, short training runs, MD and analysis.

The practice data needs no DFT: a simple potential, or a second pretrained model, plays the part of the
reference method. That is enough to learn the workflow, but models trained on it are not for research.
"""
import glob, os, subprocess, time
import numpy as np
from ase import Atoms, units
from ase.build import bulk, fcc111
from ase.md.bussi import Bussi
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary
from ase.md.verlet import VelocityVerlet


# ---------- practice data ----------

def label(atoms, calc, kind=None):
    """Copy of `atoms` that carries the energy, forces and stress of `calc` under the course's keys."""
    a = atoms.copy(); a.calc = calc; e, f, s = a.get_potential_energy(), a.get_forces(), a.get_stress()
    a.calc = None; a.info['REF_stress'] = np.array(s); a.info['REF_energy'] = float(e); a.arrays['REF_forces'] = np.array(f)
    if kind: a.info['config_type'] = kind
    return a


def copper_set(n=300, seed=0, kinds=('rattled', 'strained', 'vacancy', 'surface'), calc=None):
    """Copper structures of several kinds, labelled with ASE's EMT potential in place of DFT."""
    from ase.calculators.emt import EMT
    calc = calc or EMT(); rng = np.random.default_rng(seed); out = []
    for i in range(n):
        kind = kinds[i % len(kinds)]
        if kind == 'surface':
            a = fcc111('Cu', (2, 2, 4), a=3.6 * rng.uniform(0.98, 1.02), vacuum=6.0); a.pbc = True
        else:
            a = bulk('Cu', cubic=True, a=3.6 * rng.uniform(0.97, 1.03)).repeat(2)
        if kind == 'strained': a.set_cell(a.cell.array @ (np.eye(3) + rng.normal(0, 0.03, (3, 3))), scale_atoms=True)
        if kind == 'vacancy': del a[int(rng.integers(len(a)))]
        a.positions += rng.normal(0, rng.uniform(0.02, 0.12), a.positions.shape)
        out.append(label(a, calc, kind))
    return out


def silicon_set(calc, n=60, seed=0, size=2):
    """Rattled and strained silicon cells labelled with `calc`, a stronger model that plays the part of DFT."""
    rng = np.random.default_rng(seed); out = []
    for i in range(n):
        a = bulk('Si', cubic=True, a=5.45 * rng.uniform(0.96, 1.04)).repeat(size)
        if i % 2: a.set_cell(a.cell.array @ (np.eye(3) + rng.normal(0, 0.02, (3, 3))), scale_atoms=True)
        a.positions += rng.normal(0, rng.uniform(0.02, 0.20), a.positions.shape)
        out.append(label(a, calc, 'strained' if i % 2 else 'rattled'))
    return out


def argyrodite(a=9.86, disorder=0.5, seed=0):
    """Li6PS5Cl, 52 atoms. `disorder` is the share of Cl atoms that trade places with free S atoms."""
    from ase.spacegroup import crystal
    x = 0.6182                                    # PS4 tetrahedra; the free S sits in the empty site between them
    c = crystal(['Cl', 'P', 'S', 'S', 'Li'], [(0, 0, 0), (0.5, 0.5, 0.5), (x, x, x), (0.25, 0.25, 0.25), (0.0183, 0.25, 0.25)],
                spacegroup=216, cellpar=[a, a, a, 90, 90, 90])
    s = np.array(c.get_chemical_symbols(), dtype=object); d = c.get_all_distances(mic=True)
    free = [i for i in np.where(s == 'S')[0] if d[i][s == 'P'].min() > 3.0]
    cl = list(np.where(s == 'Cl')[0]); k = int(round(disorder * len(cl))); rng = np.random.default_rng(seed)
    for i, j in zip(rng.permutation(cl)[:k], rng.permutation(free)[:k]): s[i], s[j] = 'S', 'Cl'
    return Atoms(list(s), positions=c.positions, cell=c.cell, pbc=True)


MOLECULES = {   # starting shapes; the model relaxes them while the box is packed
    'EC': (['C', 'C', 'O', 'C', 'O', 'O', 'H', 'H', 'H', 'H'],
           [[-0.683, -0.694, -0.023], [-0.564, 0.794, 0.028], [0.784, 0.988, 0.412], [1.47, -0.118, -0.005], [2.685, -0.216, -0.01],
            [0.614, -1.101, -0.417], [-0.904, -1.13, 0.957], [-1.435, -1.03, -0.743], [-1.247, 1.245, 0.752], [-0.719, 1.261, -0.951]]),
    'DMC': (['C', 'O', 'C', 'O', 'O', 'C', 'H', 'H', 'H', 'H', 'H', 'H'],
            [[2.324, -0.125, 0.161], [1.06, -0.453, -0.412], [0.0, -0.001, 0.303], [0.057, 0.632, 1.346], [-1.135, -0.374, -0.34], [-2.331, 0.043, 0.314],
             [3.106, -0.531, -0.486], [2.426, -0.578, 1.153], [2.451, 0.961, 0.217], [-2.401, -0.404, 1.311], [-3.181, -0.305, -0.28], [-2.376, 1.135, 0.375]]),
    'PF6': (['P'] + ['F'] * 6, [[0, 0, 0], [1.6, 0, 0], [-1.6, 0, 0], [0, 1.6, 0], [0, -1.6, 0], [0, 0, 1.6], [0, 0, -1.6]]),
    'Li': (['Li'], [[0, 0, 0]]),
}


def pack_box(counts, density, calc, seed=0, stages=12, info=None):
    """A periodic liquid box: molecules on a loose grid, squeezed in stages to `density` (g/cm³) while they relax."""
    from ase.optimize import FIRE
    rng = np.random.default_rng(seed); names = [n for n, c in counts.items() for _ in range(c)]; rng.shuffle(names)
    m = int(np.ceil(len(names) ** (1 / 3))); L = 7.5 * m; sym, pos, mol = [], [], []
    for k, (name, cell) in enumerate(zip(names, rng.permutation(list(np.ndindex(m, m, m))))):
        s, p = MOLECULES[name]; p = np.array(p, float); q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        sym += s; pos += list((p - p.mean(0)) @ (q * np.sign(np.linalg.det(q))) + (np.array(cell) + 0.5) * 7.5); mol += [k] * len(s)
    a = Atoms(sym, positions=pos, cell=[L] * 3, pbc=True); a.info.update(info or {}); a.calc = calc; mol = np.array(mol)
    target = (a.get_masses().sum() / 6.02214076e23 / density) ** (1 / 3) * 1e8
    for L_new in np.geomspace(L, target, stages + 1)[1:]:
        f = L_new / a.cell[0, 0]; p = a.get_positions()
        for k in range(mol.max() + 1): c = p[mol == k].mean(0); p[mol == k] += c * (f - 1)
        a.set_cell([L_new] * 3); a.set_positions(p); FIRE(a, logfile=None, maxstep=0.1).run(fmax=1.0, steps=30)
    FIRE(a, logfile=None).run(fmax=0.3, steps=200)
    return a


# ---------- training ----------

def train_mace(name, train_file, epochs=30, seed=1, device=None, **options):
    """Run mace_run_train with the course's usual settings and return the path of the model it writes.

    Extra keyword arguments become command-line options, for example num_channels=64 or foundation_model='small'.
    """
    import torch
    opt = dict(name=name, train_file=train_file, valid_fraction=0.1, energy_key='REF_energy', forces_key='REF_forces',
               stress_key='REF_stress', compute_stress=True, loss='stress', stress_weight=100, energy_weight=10, E0s='average', batch_size=8, max_num_epochs=epochs, seed=seed, default_dtype='float32',
               device=device or ('cuda' if torch.cuda.is_available() else 'cpu'), work_dir=f'runs/{name}')
    if 'foundation_model' not in options: opt.update(model='MACE', r_max=5.0, num_channels=32, max_L=0, swa=True, ema=True)   # swa: energies count more in the last quarter; ema: average the weights
    else: opt.update(E0s='estimated')                    # starts from the pretrained model's own energies
    opt.update(options); t0 = time.time()
    r = subprocess.run(['mace_run_train'] + [f'--{k}' if k in ('swa', 'ema') else f'--{k}={v}' for k, v in opt.items()], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f'training of {name} failed:\n' + (r.stderr or r.stdout)[-3000:])
    made = glob.glob(f'runs/{name}/**/{name}_stagetwo.model', recursive=True) or [p for p in glob.glob(f'runs/{name}/**/*.model', recursive=True) if 'compiled' not in p and 'checkpoints' not in p]
    print(f'{name}: {epochs} epochs in {time.time() - t0:.0f} s')
    return max(made, key=os.path.getmtime)


def load_mace(path, dtype='float64'):
    import logging, torch
    from mace.calculators import MACECalculator
    logging.getLogger().setLevel(logging.ERROR)      # hide the note about changing the model's precision
    return MACECalculator(model_paths=path, device='cuda' if torch.cuda.is_available() else 'cpu', default_dtype=dtype)


def predict(calc, frames):
    """Reference and predicted energies (eV/atom) and forces (eV/Å), with the kind of every structure."""
    out = []
    for f in frames:
        a = f.copy(); a.calc = calc
        out.append(dict(kind=f.info.get('config_type', 'all'), e0=f.info['REF_energy'] / len(f), e1=a.get_potential_energy() / len(f),
                        f0=f.arrays['REF_forces'].ravel(), f1=a.get_forces().ravel()))
    return out


def error_table(pred):
    """Print RMSEs per kind of structure: energy in meV/atom, forces in meV/Å."""
    for k in sorted({p['kind'] for p in pred}):
        s = [p for p in pred if p['kind'] == k]
        e = np.sqrt(np.mean([(p['e1'] - p['e0']) ** 2 for p in s])) * 1000
        f = np.sqrt(np.mean(np.concatenate([p['f1'] - p['f0'] for p in s]) ** 2)) * 1000
        print(f'{k:10s} {len(s):4d} structures   energy {e:7.1f} meV/atom   forces {f:7.1f} meV/Å')


# ---------- molecular dynamics and analysis ----------

def run_md(atoms, T, steps, dt=1.0, every=10, nve=False, seed=0, start=True, log=None):
    """NVT (Bussi thermostat) or NVE. Returns times (ps), unwrapped positions, temperatures and total energies."""
    rng = np.random.default_rng(seed)
    if start: MaxwellBoltzmannDistribution(atoms, temperature_K=T, rng=rng); Stationary(atoms)
    dyn = VelocityVerlet(atoms, dt * units.fs) if nve else Bussi(atoms, dt * units.fs, temperature_K=T, taut=100 * units.fs, rng=rng)
    t, pos, temp, etot = [], [], [], []; t0 = time.time()
    for k in range(steps // every):
        dyn.run(every); t.append((k + 1) * every * dt / 1000); pos.append(atoms.get_positions())
        temp.append(atoms.get_temperature()); etot.append(atoms.get_total_energy())
        if log and (k + 1) % log == 0: print(f'{t[-1]:7.2f} ps   {temp[-1]:6.0f} K   {time.time() - t0:5.0f} s')
    return np.array(t), np.array(pos), np.array(temp), np.array(etot)


def rdf(pos, cell, a, b, rmax=None, bins=120):
    """Radial distribution function between the atoms listed in a and b (orthorhombic cell)."""
    L = np.diag(np.asarray(cell)); rmax = rmax or L.min() / 2; h = np.zeros(bins); same = np.array_equal(a, b)
    for p in pos:
        d = p[a][:, None] - p[b][None]; d -= L * np.round(d / L); r = np.linalg.norm(d, axis=-1)
        h += np.histogram(r[r > 1e-6], bins, (0, rmax))[0]
    edge = np.linspace(0, rmax, bins + 1); shell = 4 / 3 * np.pi * np.diff(edge ** 3)
    n = len(a) * (len(b) - same) * len(pos) / L.prod()
    return (edge[1:] + edge[:-1]) / 2, h / (n * shell)


def msd(pos):
    """Mean-squared displacement against lag, averaged over atoms and time origins. pos: (frames, atoms, 3), unwrapped."""
    lag = np.arange(1, len(pos) // 2)
    return lag, np.array([np.mean(np.sum((pos[l:] - pos[:-l]) ** 2, axis=-1)) for l in lag])


def diffusion(pos, dt_ps):
    """Tracer and collective (charge) diffusion coefficients in cm²/s, from the last three quarters of the MSD."""
    k = lambda p: np.polyfit(*(lambda l, m: (l[len(l) // 4:] * dt_ps, m[len(l) // 4:]))(*msd(p)), 1)[0] / 6 * 1e-4
    return k(pos), k(pos.sum(1, keepdims=True)) / pos.shape[1]
