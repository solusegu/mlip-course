# title: Day 11 lab: liquid water
# where: Day 11
# page: day-11.html
# runtime: GPU
# pip: mace-torch
# files: labs/lab_tools.py
# drive: yes
# %% [markdown]
# ## 1. Build 64 water molecules at the density of water
# `"off"` is MACE-OFF23 small, made for organic molecules and water (free for academic use only, ASL licence). `"mp"` is MACE-MP-0 small, a materials model. Run the notebook once with each and compare.
# %% settings
MODEL = "off"            # "off" or "mp"
EQUIL_STEPS = 4000       # 2 ps with the thermostat (the lab asks for 10 ps)
PROD_STEPS = 8000        # 4 ps without it (the lab asks for 20 ps)
# %%
import time
import numpy as np
import matplotlib.pyplot as plt
from ase import Atoms
from ase.build import molecule
from ase.optimize import FIRE
from mace.calculators import mace_mp, mace_off
from lab_tools import run_md, rdf

make = mace_off if MODEL == "off" else mace_mp
rng = np.random.default_rng(1)
n = 4                                                     # 4 x 4 x 4 molecules
L = (n**3 * 18.015 / 6.02214076e23 / 0.997) ** (1 / 3) * 1e8
water = molecule("H2O")
water.positions -= water.get_center_of_mass()
symbols, positions = [], []
for cell in np.ndindex(n, n, n):
    Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))          # a random orientation
    positions += list(water.positions @ Q.T + (np.array(cell) + 0.5) * L / n)
    symbols += water.get_chemical_symbols()
atoms = Atoms(symbols, positions=positions, cell=[L] * 3, pbc=True)
atoms.calc = make(model="small", default_dtype="float32")
FIRE(atoms, logfile=None).run(fmax=0.3, steps=100)
print(f"{len(atoms)} atoms in a box of {L:.2f} Å")
# %% [markdown]
# ## 2. Run: first with a thermostat, then without
# The time step is 0.5 fs because hydrogen moves fast. The second part has no thermostat, so its total energy shows whether the forces and the time step are sound.
# %%
t0 = time.time()
t1, _, T1, E1 = run_md(atoms, 300, EQUIL_STEPS, dt=0.5, every=20, log=50)
t2, pos, T2, E2 = run_md(atoms, 300, PROD_STEPS, dt=0.5, every=20, nve=True, start=False, log=50)
speed = len(atoms) * (EQUIL_STEPS + PROD_STEPS) / (time.time() - t0)
np.savez("water.npz", pos=pos, dt=t2[1] - t2[0], L=L, symbols=symbols)        # Day 12 uses this file

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(t1, T1); ax[0].plot(t1[-1] + t2, T2); ax[0].set_ylabel("temperature (K)")
ax[1].plot(t2, (E2 - E2[0]) / len(atoms) * 1000); ax[1].set_ylabel("total energy, NVE (meV/atom)")
for a in ax: a.set_xlabel("time (ps)")
plt.tight_layout(); plt.show()
print(f"mean temperature {T2.mean():.0f} K, drift {np.polyfit(t2, E2 / len(atoms) * 1000, 1)[0]:.3f} meV/atom/ps, speed {speed:,.0f} atom-steps per second")
# %% [markdown]
# ## 3. Structure of the liquid
# X-ray experiments give a first oxygen–oxygen peak at 2.80 Å with a height of 2.57.
# %%
O = np.array([i for i, s in enumerate(symbols) if s == "O"])
r, g = rdf(pos, atoms.cell.array, O, O, bins=100)
plt.plot(r, g); plt.plot(2.80, 2.57, "k*", ms=12, label="experiment, first peak")
plt.xlabel("O–O distance (Å)"); plt.ylabel("g(r)"); plt.legend(); plt.show()
print(f"first peak at {r[g.argmax()]:.2f} Å, height {g.max():.2f}")
# %% [markdown]
# ## 4. GPU against CPU
# %%
cpu = atoms.copy()
cpu.calc = make(model="small", device="cpu", default_dtype="float32")
cpu.get_forces()
t0 = time.time()
for k in range(5):
    cpu.rattle(0.001, seed=k); cpu.get_forces()
print(f"CPU: {5 * len(cpu) / (time.time() - t0):,.0f} atom-steps per second")
# %% [markdown]
# **Left for you:** the export to LAMMPS or OpenMM and the run on two GPUs, which need a machine where you can build LAMMPS.
