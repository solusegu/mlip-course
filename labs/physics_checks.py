"""Physics checks to run on every MLIP checkpoint, before and after fine-tuning.

None of them needs DFT: each tests an identity that any correct potential obeys, so a failure is the
model's fault. They work with any ASE calculator (MACE, UMA, SevenNet, NequIP, ...).

    from ase.build import bulk
    from physics_checks import run_checks
    run_checks(bulk('Cu', cubic=True).repeat(2), calc)

The limits are starting points chosen for this course. No community standard exists yet, so compare a
fine-tuned model with its parent as well as with the limits. Use float64.
"""
import numpy as np
from ase import units
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary
from ase.md.verlet import VelocityVerlet

LIMITS = {                     # value above the limit = fail
    'net force': 1e-3,         # eV/Angstrom per atom
    'rotation, energy': 1e-4,  # eV/atom
    'rotation, forces': 1e-3,  # eV/Angstrom; models without built-in symmetry exceed this: compare with the parent
    'cell size': 1e-4,         # eV/atom
    'force = -dE/dx': 5e-3,    # eV/Angstrom
    'stress = dE/dstrain': 0.5,  # GPa
    'compression': 0.0,        # eV/atom: any drop in energy on compressing further
    'expansion': 0.0,          # eV/atom: any energy below the starting structure's basin
    'NVE drift': 0.1,          # meV/atom/ps
}


def _rattled(atoms, calc, sigma=0.05, seed=0):
    a = atoms.copy(); a.positions += np.random.default_rng(seed).normal(0, sigma, a.positions.shape)
    a.calc = calc
    return a


def net_force(atoms, calc):
    f = _rattled(atoms, calc).get_forces()
    return np.linalg.norm(f.sum(0)) / len(atoms)


def rotation(atoms, calc, seed=1):
    a = _rattled(atoms, calc); e0, f0 = a.get_potential_energy(), a.get_forces()
    q, r = np.linalg.qr(np.random.default_rng(seed).normal(size=(3, 3))); q *= np.sign(np.diag(r))
    if np.linalg.det(q) < 0: q[:, 0] *= -1
    b = a.copy(); b.set_cell(a.cell @ q.T, scale_atoms=False); b.positions = a.positions @ q.T; b.calc = calc
    return abs(b.get_potential_energy() - e0) / len(a), np.abs(b.get_forces() - f0 @ q.T).max()


def cell_size(atoms, calc, repeats=(1, 2, 3)):
    """Energy per atom must not depend on how many copies of the same cell you simulate."""
    e = []
    for n in repeats:
        a = atoms.repeat([n if p else 1 for p in atoms.pbc]); a.calc = calc
        e.append(a.get_potential_energy() / len(a))
    return max(e) - min(e)


def force_vs_energy(atoms, calc, h=1e-3, n=6, seed=2):
    a = _rattled(atoms, calc); f = a.get_forces(); worst = 0.0
    for i, k in zip(*[np.random.default_rng(seed + s).integers(0, m, n) for s, m in ((0, len(a)), (1, 3))]):
        e = []
        for s in (h, -h):
            b = a.copy(); b.positions[i, k] += s; b.calc = calc; e.append(b.get_potential_energy())
        worst = max(worst, abs(f[i, k] + (e[0] - e[1]) / (2 * h)))
    return worst


def stress_vs_energy(atoms, calc, h=1e-4):
    """Compare the reported pressure with -dE/dV. A wrong stress ruins NPT while forces look perfect."""
    a = _rattled(atoms, calc); a.set_cell(a.cell * 0.99, scale_atoms=True)
    p = -a.get_stress(voigt=False).trace() / 3; e = []
    for s in (1 + h, 1 - h):
        b = a.copy(); b.set_cell(a.cell * s, scale_atoms=True); b.calc = calc; e.append((b.get_volume(), b.get_potential_energy()))
    return abs(p + (e[0][1] - e[1][1]) / (e[0][0] - e[1][0])) / units.GPa


def volume_scan(atoms, calc, vmin=0.5, vmax=1.6, n=23):
    """E(V) for uniform scaling. Compression must always cost energy; expansion must never pay."""
    v = np.linspace(vmin, vmax, n); e = []
    for x in v:
        a = atoms.copy(); a.set_cell(a.cell * x ** (1 / 3), scale_atoms=True); a.calc = calc
        e.append(a.get_potential_energy() / len(a))
    e = np.array(e); near = (v > 0.85) & (v < 1.15); i0 = np.where(near)[0][e[near].argmin()]
    drop = max(0.0, np.max(np.diff(e[:i0 + 1]), initial=0.0))       # going to larger V below V0, E must fall
    below = max(0.0, e[i0] - e[i0:].min())
    return drop, below, v, e


def nve_drift(atoms, calc, T=300, ps=2.0, dt=2.0, seed=3):
    a = _rattled(atoms, calc, 0.0); MaxwellBoltzmannDistribution(a, temperature_K=2 * T, rng=np.random.default_rng(seed)); Stationary(a)
    dyn = VelocityVerlet(a, dt * units.fs); t, e = [], []
    dyn.run(100)
    for k in range(int(ps * 1000 / dt / 10)):
        dyn.run(10); t.append(k * 10 * dt / 1000); e.append(a.get_total_energy() / len(a) * 1000)
    return abs(np.polyfit(t, e, 1)[0])


def approach_scan(slab, adsorbate, site_xy, calc, heights=np.arange(1.0, 6.01, 0.25)):
    """Energy of an atom or molecule lowered onto a surface, relative to far away (no relaxation).

    A species that should bind must go downhill as it approaches. If O or F on V, Cr, Mn, Fe, Co, Ni, Mo or W
    goes uphill, suspect mixed PBE/PBE+U training labels.
    """
    top = slab.positions[:, 2].max(); e = []
    for h in heights:
        ads = adsorbate.copy(); ads.positions += np.array([*site_xy, top + h]) - ads.positions[0]
        a = slab.copy(); a.extend(ads); a.calc = calc; e.append(a.get_potential_energy())
    return heights, np.array(e) - e[-1]


def run_checks(atoms, calc, nve=True, verbose=True):
    re, rf = rotation(atoms, calc); comp, expa, _, _ = volume_scan(atoms, calc)
    val = {'net force': net_force(atoms, calc), 'rotation, energy': re, 'rotation, forces': rf, 'cell size': cell_size(atoms, calc),
           'force = -dE/dx': force_vs_energy(atoms, calc), 'stress = dE/dstrain': stress_vs_energy(atoms, calc),
           'compression': comp, 'expansion': expa}
    if nve: val['NVE drift'] = nve_drift(atoms, calc)
    res = {k: (float(v), bool(v <= LIMITS[k])) for k, v in val.items()}
    if verbose:
        for k, (v, ok) in res.items(): print(f'{k:22s} {v:10.2e}  limit {LIMITS[k]:.0e}  {"pass" if ok else "FAIL"}')
    return res
