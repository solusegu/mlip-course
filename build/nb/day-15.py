# title: Day 15 lab: defects and adsorbates
# where: Day 15
# page: day-15.html
# runtime: GPU
# pip: mace-torch
# %% settings
MODEL = "medium"         # MACE-MP-0
CELLS = [2, 3, 4]        # repeats of the 4-atom cube: 32, 108 and 256 atoms
HOPS = 60                # trial moves in the cluster search
# %% [markdown]
# ## 1. Vacancy formation energy of copper
# The course gets 1.04 eV with 108 atoms. Experiment gives about 1.1 to 1.3 eV.
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase import Atoms
from ase.build import bulk, fcc100, fcc111, add_adsorbate, molecule
from ase.constraints import FixAtoms
from ase.optimize import BFGS
from mace.calculators import mace_mp

calc = mace_mp(model=MODEL, default_dtype="float64")
A0 = 3.626                                                # this model's lattice constant (Day 1)

def relax(atoms, fmax=0.01, steps=300):
    atoms.info.pop("adsorbate_info", None)                # ASE notes that MACE cannot compare
    atoms.calc = calc
    BFGS(atoms, logfile=None).run(fmax=fmax, steps=steps)
    return atoms.get_potential_energy()

one = bulk("Cu", a=A0); one.calc = calc
E_bulk = one.get_potential_energy()                       # per atom
for n in CELLS:
    a = bulk("Cu", cubic=True, a=A0).repeat(n)
    N = len(a)
    del a[0]
    print(f"{N:4d} atoms: vacancy formation energy {relax(a) - (N - 1) * E_bulk:.3f} eV")
# %% [markdown]
# ## 2. Surface energies
# The close-packed (111) surface should cost less than (100).
# %%
for name, build in (("111", fcc111), ("100", fcc100)):
    slab = build("Cu", (1, 1, 9), a=A0, vacuum=10); slab.pbc = True
    e = relax(slab)
    area = np.linalg.norm(np.cross(slab.cell[0], slab.cell[1]))
    print(f"({name}): {(e - len(slab) * E_bulk) / (2 * area) * 16.0218:.2f} J/m²")
# %% [markdown]
# ## 3. Where does CO sit on Cu(111)?
# The course gets −1.13 eV on top and −1.49 eV in the hollow. Experiment says on top. The model repeats a known error of the PBE functional it learned from.
# %%
gas = molecule("CO"); gas.center(vacuum=8); gas.pbc = True
E_gas = relax(gas)

def slab():
    s = fcc111("Cu", (3, 3, 4), a=A0, vacuum=10); s.pbc = True
    z = s.positions[:, 2]
    s.set_constraint(FixAtoms(mask=z < z.min() + 2.5))    # the two lowest layers stay put
    return s

E_slab = relax(slab(), 0.02)
result = {}
for site, height in (("ontop", 1.85), ("bridge", 1.5), ("fcc", 1.35), ("hcp", 1.35)):
    s = slab()
    add_adsorbate(s, molecule("CO"), height, site, mol_index=1)          # carbon points down
    result[site] = relax(s, 0.02) - E_slab - E_gas
for site, e in sorted(result.items(), key=lambda x: x[1]):
    print(f"{site:7s} {e:.3f} eV")
# %% [markdown]
# A molecule started on a bridge can slide into a hollow, so always look at where it ended.
#
# ## 4. Search for the best 13-atom cluster
# Basin hopping: move all atoms at random, relax, and keep the new shape if it is better, or sometimes if it is a little worse. For many metals the known answer is the icosahedron.
# %%
from ase.cluster import Icosahedron
small = mace_mp(model="small", default_dtype="float32")
rng = np.random.default_rng(0)

def quench(a):
    a = a.copy(); a.calc = small
    BFGS(a, logfile=None).run(fmax=0.05, steps=150)
    return a.get_potential_energy(), a

ball = rng.normal(size=(13, 3)); ball *= 2.8 / np.linalg.norm(ball, axis=1)[:, None] * rng.uniform(0.3, 1, (13, 1)) ** (1 / 3)
for _ in range(200):                                      # push atoms apart until none overlap
    d = ball[:, None] - ball[None]; r = np.linalg.norm(d, axis=-1) + np.eye(13) * 9
    ball += 0.1 * (d / r[..., None] * np.clip(2.3 - r, 0, None)[..., None]).sum(1)
e, now = quench(Atoms("Cu13", positions=ball + 10, cell=[20] * 3))
best, trace = (e, now), [e]
for k in range(HOPS):
    trial = now.copy(); trial.positions += rng.uniform(-0.6, 0.6, trial.positions.shape)
    e1, t = quench(trial)
    if np.ptp(t.positions, axis=0).max() < 9 and (e1 < e or rng.random() < np.exp(-(e1 - e) / 0.2)): e, now = e1, t
    if e < best[0]: best = (e, now)
    trace.append(best[0])
ico = Icosahedron("Cu", 2, latticeconstant=A0); ico.set_cell([20] * 3); ico.center()
e_ico, _ = quench(ico)
plt.plot(trace); plt.axhline(e_ico, color="k", ls="--", label="icosahedron"); plt.xlabel("trial moves"); plt.ylabel("lowest energy (eV)"); plt.legend(); plt.show()
print(f"best found {best[0]:.2f} eV, icosahedron {e_ico:.2f} eV")
# %% [markdown]
# **Left for you:** put the cluster on a support, and check your two best adsorption sites with DFT single points.
