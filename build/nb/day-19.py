# title: Day 19 lab: torsions
# where: Day 19
# page: day-19.html
# runtime: GPU
# pip: mace-torch
# %% [markdown]
# Turn butane around its central bond, relax everything else, and compare two models with coupled-cluster results. MACE-OFF was trained on organic molecules (free for academic use only, ASL licence). MACE-MP-0 was trained on inorganic crystals.
# %% settings
STEP = 15                # degrees between scan points
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase.build import molecule
from ase.constraints import FixInternals
from ase.optimize import BFGS
from mace.calculators import mace_mp, mace_off

butane = molecule("trans-butane")
symbols = butane.get_chemical_symbols()
carbons = [i for i, s in enumerate(symbols) if s == "C"]
bonded = lambda i, j: butane.get_distance(i, j) < 1.7
ends = [i for i in carbons if sum(bonded(i, j) for j in carbons if j != i) == 1]
mid = [i for i in carbons if i not in ends]
if not bonded(ends[0], mid[0]): mid.reverse()
chain = [ends[0], *mid, ends[1]]
methyl = [chain[3]] + [i for i, s in enumerate(symbols) if s == "H" and butane.get_distance(chain[3], i) < 1.25]

def scan(calc):
    a = butane.copy(); a.calc = calc
    BFGS(a, logfile=None).run(fmax=0.005, steps=300)
    angles, energy = np.arange(180, -1, -STEP), []
    for phi in angles:
        a.set_constraint()
        a.set_dihedral(*chain, phi, indices=methyl)                      # rotate the whole CH3 group
        a.set_constraint(FixInternals(dihedrals_deg=[[phi, chain]]))
        BFGS(a, logfile=None).run(fmax=0.005, steps=500)
        energy.append(a.get_potential_energy() * 23.0605)
    return angles, np.array(energy) - min(energy)
# %%
for name, calc in (("MACE-OFF23 small", mace_off(model="small", default_dtype="float64")), ("MACE-MP-0 medium", mace_mp(model="medium", default_dtype="float64"))):
    angles, e = scan(calc)
    plt.plot(angles, e, "o-", label=name)
    at = lambda phi: np.interp(phi, angles[::-1], e[::-1])
    print(f"{name:17s} gauche {at(60):.2f}, barrier at 120° {at(120):.2f}, syn {at(0):.2f} kcal/mol")
print("coupled cluster   gauche 0.62, barrier at 120° 3.31, syn 5.51 kcal/mol")
plt.plot([60, 120, 0], [0.62, 3.31, 5.51], "ks", label="coupled cluster (Allinger 1997)")
plt.xlabel("C–C–C–C angle (degrees)"); plt.ylabel("energy (kcal/mol)"); plt.legend(); plt.show()
# %% [markdown]
# **Left for you:** scan a biaryl torsion of a drug fragment (build it from SMILES with RDKit), and set up a ligand in water with openmm-ml.
