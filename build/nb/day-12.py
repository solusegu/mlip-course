# title: Day 12 lab: diffusion in a liquid and a solid
# where: Day 12
# page: day-12.html
# runtime: GPU
# pip: mace-torch
# files: labs/lab_tools.py
# drive: yes
# %% [markdown]
# The full lab takes about 26 hours on a large GPU. This version shows every step on short runs, so expect large error bars.
# %% settings
TEMPERATURES = [600, 700, 800, 900]
STEPS = 10000            # 20 ps per temperature; the lab asks for at least 200 ps
# %% [markdown]
# ## 1. Water
# This part reads `water.npz` from the Day 11 notebook. Keep both notebooks in Google Drive, or upload the file with the folder icon on the left. Without it, this part is skipped.
# %%
import os
import numpy as np
import matplotlib.pyplot as plt
from ase import units
from lab_tools import msd, diffusion, argyrodite, run_md

if os.path.exists("water.npz"):
    w = np.load("water.npz")
    O = w["pos"][:, w["symbols"] == "O"]
    O = O - O.mean(1, keepdims=True)                      # remove any drift of the whole box
    lag, m = msd(O)
    D, _ = diffusion(O, float(w["dt"]))
    kT, eta, L = 1.380649e-23 * 300, 0.89e-3, float(w["L"]) * 1e-10
    correction = 2.837297 * kT / (6 * np.pi * eta * L) * 1e4         # Yeh–Hummer, cm²/s
    plt.plot(lag * float(w["dt"]), m); plt.xlabel("time (ps)"); plt.ylabel("MSD of O (Å²)"); plt.show()
    print(f"D = {D:.2e} cm²/s, corrected for box size {D + correction:.2e} (experiment 2.3e-05 at 298 K)")
else:
    print("no water.npz here: run the Day 11 notebook first, or go on to part 2")
# %% [markdown]
# ## 2. Lithium in a solid electrolyte
# Li₆PS₅Cl (argyrodite) with half of the Cl and free S atoms swapped, because that disorder opens the paths between lithium cages. The model is MACE-MP-0 small.
# %%
from ase.optimize import FIRE
from mace.calculators import mace_mp

calc = mace_mp(model="small", default_dtype="float32")
start = argyrodite(a=10.0, disorder=0.5)
start.calc = calc
FIRE(start, logfile=None).run(fmax=0.1, steps=100)
Li = np.array([i for i, s in enumerate(start.get_chemical_symbols()) if s == "Li"])

rows = []
for T in TEMPERATURES:
    a = start.copy(); a.calc = calc
    run_md(a, T, STEPS // 5, dt=2.0, every=100)                         # let it settle
    t, pos, temp, _ = run_md(a, T, STEPS, dt=2.0, every=25, start=False)
    host = np.setdiff1d(np.arange(len(a)), Li)
    p = pos[:, Li] - pos[:, host].mean(1, keepdims=True)                # motion relative to the framework
    tracer, charge = diffusion(p, t[1] - t[0])
    rows.append((T, tracer, charge))
    lag, m = msd(p)
    plt.plot(lag * (t[1] - t[0]), m, label=f"{T} K")
    print(f"{T} K: tracer D = {tracer:.2e} cm²/s, charge D = {charge:.2e} cm²/s")
plt.xlabel("time (ps)"); plt.ylabel("MSD of Li (Å²)"); plt.legend(); plt.show()
# %% [markdown]
# A flat MSD means the ions only rattle in place. Then the fitted D is noise, and you need a hotter or longer run.
#
# ## 3. Activation energy and Haven ratio
# %%
T, tracer, charge = np.array(rows).T
kB = 8.617333e-5
slope, intercept = np.polyfit(1 / T, np.log(tracer), 1)
plt.semilogy(1000 / T, tracer, "o", label="tracer"); plt.semilogy(1000 / T, np.exp(intercept + slope / T), "k-")
plt.xlabel("1000 / T (1/K)"); plt.ylabel("D (cm²/s)"); plt.legend(); plt.show()
print(f"activation energy {-slope * kB:.2f} eV")
print("Haven ratio (tracer / charge):", np.round(tracer / charge, 2), " very noisy in short runs")
print(f"extrapolated to 300 K: {np.exp(intercept + slope / 300):.1e} cm²/s")
# %% [markdown]
# **Left for you:** the runs at 300 to 400 K. They must be long enough to see hops, and they show whether the extrapolation above can be trusted.
