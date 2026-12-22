"""Day 9, Table 9.1: break a working copper potential (EMT) in five ways and see what notices.

The "test error" is the force RMSE against the unbroken potential on rattled bulk cells, the number a
training log reports. Run: python3 compute/broken_models.py  (about half a minute on a laptop)
"""
import json, os, sys, multiprocessing as mp
import numpy as np
from ase import Atoms
from ase.build import bulk
from ase.calculators.calculator import Calculator, all_changes
from ase.calculators.emt import EMT
from ase.neighborlist import neighbor_list
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'labs'))
from physics_checks import run_checks, LIMITS

class Broken(Calculator):
    implemented_properties = ['energy', 'forces', 'stress']
    def __init__(self, kind=None): super().__init__(); self.kind = kind; self.base = EMT()
    def calculate(self, atoms=None, properties=('energy',), system_changes=all_changes):
        super().calculate(atoms, properties, system_changes)
        a = atoms.copy(); a.calc = self.base; e = a.get_potential_energy(); f = a.get_forces().copy(); n = len(a)
        periodic = a.cell.rank == 3 and a.pbc.all(); s = a.get_stress().copy() if periodic else np.zeros(6); k = self.kind
        if k == 'non-conservative':        # forces scaled by local density: no energy has them as its gradient
            i, d = neighbor_list('id', a, 4.0); rho = np.bincount(i, np.exp(-d), minlength=n)
            f *= (1 + 0.15 * np.tanh(20 * (rho - rho.mean())))[:, None]
        elif k == 'size-dependent':        # a mean-pooling style bug: energy per atom depends on N
            e += 2e-5 * n * n
        elif k == 'not rotation invariant':  # a weak preference for bonds along x
            i, j, d, D = neighbor_list('ijdD', a, 3.6); w = 0.03; c = np.where(d < 3.6, 0.5 * (1 + np.cos(np.pi * d / 3.6)), 0)
            dc = -0.5 * np.pi / 3.6 * np.sin(np.pi * d / 3.6); u = D / d[:, None]; q = u[:, 0] ** 2
            e += 0.5 * w * (c * q).sum()
            g = w * ((dc * q)[:, None] * u + (c * 2 * u[:, 0] / d)[:, None] * (np.array([1., 0, 0]) - u[:, :1] * u))
            f += np.array([np.bincount(i, g[:, x], minlength=n) for x in range(3)]).T
            if periodic:
                v = 0.5 * np.einsum('ki,kj->ij', g, D) / a.get_volume(); v = (v + v.T) / 2; s += np.array([v[0, 0], v[1, 1], v[2, 2], v[1, 2], v[0, 2], v[0, 1]])
        elif k == 'hole under compression':  # many-body: needs several very close neighbours, so a dimer never shows it
            i, j, d, D = neighbor_list('ijdD', a, 4.0); p = 1 / (1 + np.exp((d - 2.15) / 0.04)); rho = np.bincount(i, p, minlength=n)  # neighbours closer than 2.15 A
            x = 1 / (1 + np.exp(-(rho - 6) / 0.4)); A = 4.0; e -= A * x.sum()         # on when six or more are that close
            dE = -A * x * (1 - x) / 0.4; dp = -p * (1 - p) / 0.04; g = ((dE[i] + dE[j]) * dp / d)[:, None] * D
            f += np.array([np.bincount(i, g[:, y], minlength=n) for y in range(3)]).T
            if periodic:
                v = 0.5 * np.einsum('ki,kj->ij', g, D) / a.get_volume(); s += np.array([v[0, 0], v[1, 1], v[2, 2], v[1, 2], v[0, 2], v[0, 1]])
        elif k == 'wrong stress': s = s * 0.6
        self.results = {'energy': e, 'free_energy': e, 'forces': f, 'stress': s}

cell = bulk('Cu', 'fcc', a=3.59, cubic=True).repeat(2)
KINDS = [None, 'non-conservative', 'size-dependent', 'not rotation invariant', 'wrong stress', 'hole under compression']

def rattled_set():
    rng = np.random.default_rng(7); out = []
    for _ in range(20):
        a = cell.copy(); a.set_cell(a.cell * (1 + rng.normal(0, 0.01)), scale_atoms=True); a.positions += rng.normal(0, 0.08, a.positions.shape); out.append(a)
    return out

def one(kind):
    f, ref = [], []
    for a in rattled_set():
        b = a.copy(); b.calc = Broken(kind); f.append(b.get_forces()); b = a.copy(); b.calc = EMT(); ref.append(b.get_forces())
    f, ref = np.concatenate(f), np.concatenate(ref); rmse = float(np.sqrt(((f - ref) ** 2).mean())) * 1000
    r = run_checks(cell, Broken(kind), verbose=False); dim = []
    for d in np.arange(0.8, 4.0, 0.1):
        b = Atoms('Cu2', [[0, 0, 0], [0, 0, d]], cell=[20, 20, 20], pbc=True); b.calc = Broken(kind); dim.append(b.get_potential_energy())
    dim = np.array(dim); dimer_ok = bool((np.diff(dim[:dim.argmin() + 1]) < 1e-9).all())
    return {'kind': kind or 'unbroken', 'force_rmse_meVA': round(rmse, 1), 'fails': [k for k, (v, ok) in r.items() if not ok], 'dimer_ok': dimer_ok,
            'values': {k: float('%.3g' % v) for k, (v, _) in r.items()}}, float(np.sqrt((ref ** 2).mean()))

if __name__ == '__main__':
    with mp.Pool(4) as pool: res = pool.map(one, KINDS, chunksize=1)
    out = {'model': 'EMT copper, 32 atoms', 'force_rms_eVA': round(res[0][1], 3), 'limits': LIMITS, 'rows': [r for r, _ in res]}
    for r in out['rows']:
        print(f"{r['kind']:24s} force RMSE {r['force_rmse_meVA']:6.1f} meV/A | dimer {'ok' if r['dimer_ok'] else 'BAD'} | fails: {', '.join(r['fails']) or 'none'}")
    print('typical force', out['force_rms_eVA'], 'eV/A'); json.dump(out, open(os.path.join(HERE, 'broken_models.json'), 'w'), indent=1)
