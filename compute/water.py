import warnings, json, time; warnings.filterwarnings('ignore')
import numpy as np
from ase import Atoms, units
from ase.build import molecule
from ase.md.langevin import Langevin
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
from ase.optimize import FIRE
from mace.calculators import mace_mp
rng = np.random.default_rng(1)
MODEL = 'small'
n = 4; N = n**3
L = (N * 18.015 / 6.02214076e23 / 0.997) ** (1/3) * 1e8  # angstrom
w0 = molecule('H2O'); w0.positions -= w0.get_center_of_mass()
pos, sym = [], []
for i in range(n):
    for j in range(n):
        for k in range(n):
            c = (np.array([i, j, k]) + 0.5) * L / n
            q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
            pos += list(w0.positions @ q.T + c); sym += w0.get_chemical_symbols()
atoms = Atoms(sym, positions=pos, cell=[L]*3, pbc=True)
atoms.calc = mace_mp(model=MODEL, device='cpu', default_dtype='float32')
FIRE(atoms, logfile=None).run(fmax=0.2, steps=200)
MaxwellBoltzmannDistribution(atoms, temperature_K=300, rng=rng)
dyn = Langevin(atoms, 0.5 * units.fs, temperature_K=300, friction=0.02, rng=rng)
O = [a.index for a in atoms if a.symbol == 'O']
frames = []; t0 = time.time()
def grab():
    frames.append(atoms.get_positions()[O].copy())
nequil, nprod, every = 600, 2400, 20
import torch; torch.set_num_threads(4)
for _k in range(nequil//100):
    dyn.run(100); print('equil', (_k+1)*100, round(time.time()-t0), 's', flush=True)
print('equil done', round(time.time() - t0), 's', flush=True)
for s in range(nprod // every):
    dyn.run(every); grab()
    if s % 20 == 19: print('prod', (s+1)*every, round(time.time()-t0), 's', flush=True)
print('prod done', round(time.time() - t0), 's', flush=True)
# O-O RDF with minimum image
bins = np.linspace(0, L / 2, 121); h = np.zeros(len(bins) - 1)
for P in frames:
    d = P[:, None, :] - P[None, :, :]; d -= L * np.round(d / L)
    r = np.linalg.norm(d, axis=-1)[np.triu_indices(len(O), 1)]
    h += np.histogram(r, bins)[0]
rho = len(O) / L**3; shell = 4 / 3 * np.pi * (bins[1:]**3 - bins[:-1]**3)
g = h / (len(frames) * len(O) / 2 * rho * shell)
rc = 0.5 * (bins[1:] + bins[:-1]); k = int(np.argmax(g))
json.dump(dict(model='MACE-MP-0 ' + MODEL, L=round(L, 3), N=N, T=300, dt_fs=0.5, equil_ps=nequil * 0.5e-3, prod_ps=nprod * 0.5e-3,
               r=[round(float(x), 3) for x in rc], g=[round(float(x), 3) for x in g],
               peak_r=round(float(rc[k]), 3), peak_g=round(float(g[k]), 2)), open('water.json', 'w'))
print('peak', rc[k], g[k])
