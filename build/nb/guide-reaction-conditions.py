# title: Field guide lab: from a clean slab to a working surface
# where: the reaction-conditions guide
# page: reaction-conditions.html
# runtime: GPU
# pip: mace-torch
# files: labs/physics_checks.py compute/gcmc.py
# %% [markdown]
# ## 1. Does oxygen go downhill?
# Lower an O atom onto nickel and copper. Oxygen binds to both, so the energy must fall. `medium-mpa-0` learned from data that mixes two kinds of DFT (with and without a +U correction). `mace-matpes-pbe-0` learned from data without U; it is free for academic use only (ASL licence).
# %% settings
MODELS = ["medium-mpa-0", "mace-matpes-pbe-0"]
METAL, A_METAL = "Cu", 3.63                # for the hydrogen part
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase import Atoms
from ase.build import add_adsorbate, fcc111, molecule
from ase.constraints import FixAtoms
from ase.optimize import BFGS
from mace.calculators import mace_mp
from physics_checks import approach_scan

calcs = {m: mace_mp(model=m, default_dtype="float64") for m in MODELS}
fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for a, metal, lattice in zip(ax, ("Ni", "Cu"), (3.52, 3.63)):
    slab = fcc111(metal, (2, 2, 4), a=lattice, vacuum=10)
    z = slab.positions[:, 2]
    third = (z > z.max() - 4.6) & (z < z.max() - 3.6)     # the hollow lies above the third layer
    xy = slab.positions[third][0, :2]
    for name, calc in calcs.items():
        h, e = approach_scan(slab, Atoms("O"), xy, calc)
        a.plot(h, e, "o-", label=name)
        close = e[h < 2.5].min()                          # the best energy near the surface
        print(f"O on {metal}, {name:18s} {close:6.2f} eV near the surface: {'downhill, as it should be' if close < -2 else 'does not bind properly'}")
    a.set_title(f"O on {metal}(111)"); a.set_xlabel("height (Å)"); a.legend()
ax[0].set_ylabel("energy relative to 6 Å (eV)"); ax[0].set_ylim(-7, 5); plt.show()
# %% [markdown]
# Experiments and DFT give about −5 eV on nickel. A model that fails here should not be used for oxides or oxygen on that metal. Copper passes with both models, because the mixed data has no +U for copper.
#
# ## 2. Hydrogen at four coverages
# The last model in `MODELS` is used. One H per nine sites, then a third, two thirds and all of them.
# %%
calc = calcs[MODELS[-1]]
def relax(a, fmax=0.03):
    a.info.pop("adsorbate_info", None)                    # ASE notes that MACE cannot compare
    a.calc = calc; BFGS(a, logfile=None).run(fmax=fmax, steps=200)
    return a.get_potential_energy()

def slab():
    s = fcc111(METAL, (3, 3, 4), a=A_METAL, vacuum=10); s.pbc = True
    s.set_constraint(FixAtoms(mask=s.positions[:, 2] < s.positions[:, 2].mean()))
    return s

gas = molecule("H2"); gas.set_cell([12] * 3); gas.center(); gas.pbc = True
E_H2, E_slab = relax(gas), relax(slab())
sites = sorted(np.ndindex(3, 3), key=lambda s: (s[0] - s[1]) % 3)       # fills sites that do not touch first
bind = {}
for n in (1, 3, 6, 9):
    s = slab()
    for k in sites[:n]: add_adsorbate(s, "H", 1.0, "fcc", offset=k)
    bind[n] = (relax(s) - E_slab - n * E_H2 / 2) / n
    print(f"coverage {n}/9: {bind[n]:.3f} eV per H")
G0 = bind[1] + 0.24                        # zero-point energy and entropy (Day 18)
W = (bind[9] - bind[1]) / 3                # a full layer has three neighbour pairs per H
print(f"ΔG_H = {G0:.2f} eV, repulsion {W:.3f} eV per neighbour pair")
# %% [markdown]
# ## 3. Coverage against potential
# A Monte Carlo simulation of the surface, with your two numbers. The second curve shows what a model error of 0.1 eV does.
# %%
import gcmc
gcmc.G0, gcmc.W = G0, W
for shift in (0.0, -0.1):
    coverage, _ = gcmc.isotherm((shift, 1, 150))
    plt.plot(gcmc.U, coverage, label="your ΔG_H" if shift == 0 else "stronger by 0.1 eV")
plt.xlabel("potential (V vs RHE)"); plt.ylabel("H coverage"); plt.gca().invert_xaxis(); plt.legend(); plt.show()
