# title: Day 16 lab: conductivity of a sulfide electrolyte (short practice version)
# where: Day 16
# page: day-16.html
# runtime: GPU
# pip: mace-torch
# files: labs/lab_tools.py
# drive: yes
# %% [markdown]
# The full lab takes about 92 hours on a large GPU, so do it on a cluster. This version shows every step on a small box and short runs. Do not quote its numbers.
# %% settings
REPEAT = 1               # 1 gives 52 atoms, 2 gives 416; the lab asks for at least 1,000
TEMPERATURES = [600, 800, 1000]
STEPS = 10000            # 20 ps per temperature; the lab asks for 500 ps
# %% [markdown]
# ## 1. Check the lattice parameter first
# Li₆PS₅Cl measures about 9.86 Å. An error of 1% in the lattice parameter can change the conductivity several times over.
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase.filters import FrechetCellFilter
from ase.optimize import FIRE
from mace.calculators import mace_mp
from lab_tools import argyrodite, run_md, diffusion

calc = mace_mp(model="small", default_dtype="float32")
cell = argyrodite(disorder=0.5)
cell.calc = calc
FIRE(FrechetCellFilter(cell, hydrostatic_strain=True), logfile=None).run(fmax=0.05, steps=200)
a0 = cell.cell.lengths()[0]
print(f"lattice parameter {a0:.2f} Å (experiment about 9.86), difference {100 * (a0 / 9.86 - 1):+.1f}%")
# %% [markdown]
# ## 2. Molecular dynamics and conductivity
# The Nernst–Einstein formula turns the diffusion coefficient into a conductivity. Using the charge diffusion coefficient instead includes the correlated motion of the ions.
# %%
box = cell.repeat(REPEAT)
symbols = np.array(box.get_chemical_symbols()); Li = np.where(symbols == "Li")[0]; host = np.where(symbols != "Li")[0]
e, kB = 1.602176634e-19, 1.380649e-23
rows = []
for T in TEMPERATURES:
    a = box.copy(); a.calc = calc
    run_md(a, T, STEPS // 5, dt=2.0, every=100)
    t, pos, temp, _ = run_md(a, T, STEPS, dt=2.0, every=25, start=False)
    p = pos[:, Li] - pos[:, host].mean(1, keepdims=True)
    D, Dq = diffusion(p, t[1] - t[0])
    to_sigma = len(Li) / (a.get_volume() * 1e-24) * e**2 / (kB * T)             # multiplies cm²/s, gives S/cm
    rows.append((T, D * to_sigma, Dq * to_sigma))
    print(f"{T} K: D = {D:.1e} cm²/s, conductivity {1000 * D * to_sigma:.0f} mS/cm (Nernst–Einstein), {1000 * Dq * to_sigma:.0f} mS/cm (collective)")
# %% [markdown]
# ## 3. Extrapolate to room temperature, with a warning
# Samples of Li₆PS₅Cl measure a few mS/cm at 300 K. An Arrhenius line through hot, short runs can miss that by a factor of ten or more.
# %%
T, sigma, _ = np.array(rows).T
slope, c = np.polyfit(1 / T, np.log(sigma * T), 1)
print(f"activation energy {-slope * 8.617333e-5:.2f} eV, extrapolated conductivity at 300 K {1000 * np.exp(c + slope / 300) / 300:.2g} mS/cm")
x = np.linspace(1 / T.max(), 1 / 300, 50)
plt.semilogy(1000 / T, sigma * T, "o"); plt.semilogy(1000 * x, np.exp(c + slope * x), "k--")
plt.xlabel("1000 / T (1/K)"); plt.ylabel("conductivity × T (S K/cm)"); plt.show()
# %% [markdown]
# ## 4. Average voltage of LiCoO₂
# V = −[E(LiCoO₂) − E(CoO₂) − E(Li)] / e, per formula unit. Measured values are about 3.9 to 4 V.
# %%
from ase.build import bulk
from ase.spacegroup import crystal
fine = mace_mp(model="medium", default_dtype="float64")

def relaxed_energy(a):
    a.calc = fine
    FIRE(FrechetCellFilter(a), logfile=None).run(fmax=0.02, steps=300)
    return a.get_potential_energy()

full = crystal(["Li", "Co", "O"], [(0, 0, 0), (0, 0, 0.5), (0, 0, 0.2395)], spacegroup=166, cellpar=[2.816, 2.816, 14.05, 90, 90, 120])
empty = full.copy(); del empty[[a.symbol == "Li" for a in empty]]
units_in_cell = sum(a.symbol == "Co" for a in full)
E_full, E_empty, E_li = relaxed_energy(full) / units_in_cell, relaxed_energy(empty) / units_in_cell, relaxed_energy(bulk("Li", "bcc", a=3.44))
print(f"average voltage {-(E_full - E_empty - E_li):.2f} V")
# %% [markdown]
# MACE-MP-0 medium gives about 3.3 V, more than half a volt too low. Before you use a model for voltages, check it on a known one like this.
#
# **Left for you, on a cluster:** fine-tune on DFT frames, use at least 1,000 atoms and 500 ps per temperature, and simulate 300 K directly if you can.
