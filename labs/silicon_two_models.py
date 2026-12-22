"""Bonus unit B2: two models, two jobs, on silicon.

Model 1 moves the atoms: the Tersoff potential, standing in for an MLIP (swap in any ASE calculator).
Model 2 gives the electrons: the sp3s* tight-binding model of Vogl, Hjalmarson and Dow (1983), with hoppings
scaled as 1/d^2, standing in for a learned Hamiltonian. Nothing is fitted to the temperature dependence.

Run: python3 labs/silicon_two_models.py          two to three minutes on 4 cores; only ASE and NumPy needed
     python3 labs/silicon_two_models.py --quick  static checks only, a few seconds
"""
import json, os, sys, multiprocessing as mp
os.environ.setdefault('OMP_NUM_THREADS', '1')      # one thread per process: the matrices are small
import numpy as np
from ase import units
from ase.build import bulk
from ase.calculators.tersoff import Tersoff, TersoffParameters
from ase.md.langevin import Langevin
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
from ase.neighborlist import neighbor_list

A0 = 5.431
SI = {('Si', 'Si', 'Si'): TersoffParameters(m=3.0, gamma=1.0, lambda3=0.0, c=100390.0, d=16.217, h=-0.59825, n=0.78734, beta=1.1e-6,
                                            lambda2=1.73222, B=471.18, R=2.85, D=0.15, lambda1=2.4799, A=1830.8)}
E_S, E_P, E_X = -4.2, 1.715, 6.685                                         # on-site energies of s, p and s* (eV)
V_SS, V_SP, V_XP = -8.3 / 4, np.sqrt(3) * 5.7292 / 4, np.sqrt(3) * 5.3749 / 4
V_PPS, V_PPP = (1.715 + 2 * 4.575) / 4, (1.715 - 4.575) / 4
KPTS = [np.array(k) for k in ((0, 0, 0), (.5, 0, 0), (0, .5, 0), (0, 0, .5))]   # for the 64-atom cell


def hamiltonian(atoms, k):
    """Tight-binding matrix, five orbitals per atom, at fractional k. No self-consistency, just geometry."""
    n = len(atoms); i, j, D, S = neighbor_list('ijDS', atoms, 3.0); d = np.linalg.norm(D, axis=1); u = D / d[:, None]
    w = (A0 * np.sqrt(3) / 4 / d) ** 2 * np.exp(2j * np.pi * (S @ np.asarray(k))); h = np.zeros((5 * n, 5 * n), complex)
    def add(a, b, v): np.add.at(h, (5 * i + a, 5 * j + b), v * w)
    add(0, 0, V_SS)
    for a in range(3):
        add(0, 1 + a, V_SP * u[:, a]); add(1 + a, 0, -V_SP * u[:, a]); add(4, 1 + a, V_XP * u[:, a]); add(1 + a, 4, -V_XP * u[:, a])
        for b in range(3): add(1 + a, 1 + b, u[:, a] * u[:, b] * (V_PPS - V_PPP) + (a == b) * V_PPP)
    h[np.arange(5 * n), np.arange(5 * n)] += np.tile([E_S, E_P, E_P, E_P, E_X], n)
    return h


def band_gap(atoms, kpts=KPTS):
    occ = 2 * len(atoms); top, bottom = [], []                             # four valence electrons per atom, two per band
    for k in kpts: e = np.linalg.eigvalsh(hamiltonian(atoms, k)); top.append(e[occ - 1]); bottom.append(e[occ])
    return min(bottom) - max(top)


def gaps_from_md(job):
    T, seed = job; atoms = bulk('Si', cubic=True, a=A0).repeat(2); atoms.calc = Tersoff(SI); rng = np.random.default_rng(seed)   # model 1
    MaxwellBoltzmannDistribution(atoms, temperature_K=2 * T, rng=rng); md = Langevin(atoms, 2 * units.fs, temperature_K=T, friction=0.02 / units.fs, rng=rng)
    md.run(400); out = []
    for _ in range(12): md.run(50); out.append(band_gap(atoms))            # model 2, one snapshot every 0.1 ps
    return T, out


def bands(n=60):
    p = bulk('Si', a=A0); path = [('L', (.5, .5, .5)), ('Γ', (0, 0, 0)), ('X', (0, .5, .5))]; x, e, ticks, s = [], [], [0.0], 0.0
    rec = 2 * np.pi * np.linalg.inv(p.cell.array).T
    for (_, a), (_, b) in zip(path, path[1:]):
        a, b = np.array(a), np.array(b); L = np.linalg.norm((b - a) @ rec)
        for t in np.linspace(0, 1, n): x.append(s + t * L); e.append(np.linalg.eigvalsh(hamiltonian(p, a + t * (b - a)))[:8])
        s += L; ticks.append(s)
    return {'x': np.round(x, 4).tolist(), 'e': np.round(e, 4).T.tolist(), 'ticks': np.round(ticks, 4).tolist(), 'labels': [l for l, _ in path]}


def dos(n=18, width=0.10, error=0.06):
    """Density of states near the gap, exact and with a smooth synthetic error, plus the Fermi level when the count is 2% low."""
    p = bulk('Si', a=A0); g = (np.arange(n) + .5) / n; e = np.concatenate([np.linalg.eigvalsh(hamiltonian(p, (a, b, c))) for a in g for b in g for c in g[g <= .5]])
    x = np.linspace(-14, 8, 881); d = sum((2 * np.exp(-((x[:, None] - q) / width) ** 2 / 2) / width / np.sqrt(2 * np.pi)).sum(1) for q in np.array_split(e, 40)) / (len(e) / 10)
    w = np.random.default_rng(4).normal(size=len(x)); k = np.exp(-np.linspace(-3, 3, 41) ** 2 / 2); w = np.convolve(w, k / np.sqrt((k ** 2).sum()), 'same')
    pred = np.clip(d + error * w, 0, None); ef = x[np.searchsorted(np.cumsum(0.98 * d) * (x[1] - x[0]), 8.0)]; m = (x > -1.6) & (x < 2.6)
    return {'x': x[m].round(3).tolist(), 'true': d[m].round(4).tolist(), 'pred': pred[m].round(4).tolist(), 'peak': round(float(d.max()), 3), 'ef_low': round(float(ef), 3)}


if __name__ == '__main__':
    p = bulk('Si', a=A0); t = np.linspace(0, 1, 101); e = np.array([np.linalg.eigvalsh(hamiltonian(p, (0, s / 2, s / 2))) for s in t])
    cell = bulk('Si', cubic=True, a=A0).repeat(2); cell.calc = Tersoff(SI)
    chk = {'gap': round(float(e[:, 4].min() - e[:, 3].max()), 3), 'at': round(float(t[e[:, 4].argmin()]), 2), 'cohesive': round(float(cell.get_potential_energy()) / 64, 3),
           'cell_gap': round(float(band_gap(cell)), 3), 'cell_gap_gamma': round(float(band_gap(cell, KPTS[:1])), 3)}
    print('checks against known values:', chk)
    if '--quick' in sys.argv: sys.exit()
    with mp.Pool(4) as pool: runs = pool.map(gaps_from_md, [(T, s) for T in (300, 600, 900) for s in (1, 2)], chunksize=1)
    rows = []
    for T in (300, 600, 900):
        g = np.array([r for t_, r in runs if t_ == T]); exp = 1.17 - 4.73e-4 * T * T / (T + 636)
        rows.append({'T': T, 'gap': round(float(g.mean()), 3), 'sd': round(float(g.std()), 3), 'exp': round(exp, 3)}); print(rows[-1])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump({'checks': chk, 'T': rows, 'dos': dos(), 'bands': bands()}, open(os.path.join(here, '..', 'compute', 'silicon_gap.json'), 'w'), ensure_ascii=False)
