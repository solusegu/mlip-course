"""Reaction-conditions guide, Figure RC.1: grand-canonical Monte Carlo of a lattice gas.

One adsorbate per hollow site of an fcc(111) surface (triangular lattice), nearest-neighbour repulsion w,
in equilibrium with protons and electrons through the computational hydrogen electrode: mu = -eU.
Compares the simulation with the mean-field isotherm, and shifts the binding energy by +/-0.1 eV to show
what a model error of that size does. Run: python3 compute/gcmc.py  (under a minute)
"""
import json, os, multiprocessing as mp
import numpy as np
kT, W, G0, L = 0.02585, 0.10, 0.0, 48        # eV, eV per pair, eV, lattice size (multiple of 3)
U = np.round(np.arange(0.20, -0.901, -0.025), 3)
x, y = np.meshgrid(np.arange(L), np.arange(L), indexing='ij'); SUB = [(x + 2 * y) % 3 == s for s in range(3)]   # no two sites of a sublattice touch
SH = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]

def isotherm(args):
    shift, seed, sweeps = args; rng = np.random.default_rng(seed); n = np.zeros((L, L), bool); th, order = [], []
    for u in U:
        acc = []; m = []
        for t in range(sweeps):
            for s in SUB:
                nb = sum(np.roll(n, d, (0, 1)) for d in SH)
                dO = (G0 + shift + u) + W * nb                 # grand-potential change of filling a site: dG0 + eU + repulsion
                n = np.where(s, rng.random((L, L)) < 1 / (1 + np.exp(np.clip(dO / kT, -50, 50))), n)
            if t >= sweeps // 3: acc.append(n.mean()); m.append(abs(sum(n[s].mean() * np.exp(2j * np.pi * k / 3) for k, s in enumerate(SUB))))
        th.append(round(float(np.mean(acc)), 4)); order.append(round(float(np.mean(m)), 3))
    return th, order

def mean_field():
    out = []
    for u in U:
        lo, hi = 0.0, 1.0
        for _ in range(60):
            t = (lo + hi) / 2
            if t < 1 / (1 + np.exp(np.clip((G0 + u + 6 * W * t) / kT, -50, 50))): lo = t
            else: hi = t
        out.append(round(t, 4))
    return out

if __name__ == '__main__':
    with mp.Pool(4) as p: r = p.map(isotherm, [(0.0, 1, 900), (0.10, 2, 900), (-0.10, 3, 900), (0.0, 11, 900)])
    out = {'U': U.tolist(), 'theta': r[0][0], 'order': r[0][1], 'weak': r[1][0], 'strong': r[2][0], 'mf': mean_field(),
           'params': {'kT': kT, 'w': W, 'G0': G0, 'L': L}, 'repeat_max_diff': round(float(np.abs(np.array(r[0][0]) - np.array(r[3][0])).max()), 4)}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gcmc.json'), 'w'))
    print('largest difference between two independent runs:', out['repeat_max_diff'])
    for i in range(0, len(U), 2): print(f"U {U[i]:+.2f}  MC {out['theta'][i]:.3f}  mean field {out['mf'][i]:.3f}  weak {out['weak'][i]:.3f}  strong {out['strong'][i]:.3f}  order {out['order'][i]:.2f}")
