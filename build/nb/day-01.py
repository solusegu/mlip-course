# title: Day 1 lab: an equation of state with a foundation model
# where: Day 1
# page: day-01.html
# runtime: GPU
# pip: mace-torch
# %% [markdown]
# ## 1. Compute the energy at 13 lattice constants
# The function below squeezes and stretches a crystal by up to 6%, then fits the Birch–Murnaghan equation of state. The minimum gives the lattice constant and the curvature gives the bulk modulus.
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase.build import bulk
from ase.eos import EquationOfState
from ase.units import kJ
from mace.calculators import mace_mp

def equation_of_state(make, a_guess, calc, n=13):
    """make(a) builds the crystal with lattice constant a. Returns a0 (Å), B (GPa) and the points."""
    a_values = a_guess * np.linspace(0.94, 1.06, n)
    V, E = [], []
    for a in a_values:
        atoms = make(a)
        atoms.calc = calc
        V.append(atoms.get_volume())
        E.append(atoms.get_potential_energy())
    v0, e0, B = EquationOfState(V, E, eos="birchmurnaghan").fit()
    a0 = a_guess * (v0 / make(a_guess).get_volume()) ** (1 / 3)
    return a0, B / kJ * 1e24, a_values, (np.array(E) - e0) / len(atoms)
# %% [markdown]
# ## 2. Copper with two models
# The course gets 3.626 Å and 143 GPa with `medium` (MACE-MP-0). Experiment gives 3.615 Å. If your first line is close to the course's, your setup works.
# %% settings
MODELS = ["medium", "medium-mpa-0"]     # MACE-MP-0 and MACE-MPA-0
# %%
copper = lambda a: bulk("Cu", "fcc", a=a, cubic=True)
calcs = {m: mace_mp(model=m, default_dtype="float64") for m in MODELS}

for name, calc in calcs.items():
    a0, B, a_values, E = equation_of_state(copper, 3.615, calc)
    print(f"{name:14s} a0 = {a0:.3f} Å   B = {B:.0f} GPa")
    plt.plot(a_values, E * 1000, "o-", label=name)
plt.xlabel("lattice constant (Å)"); plt.ylabel("energy (meV/atom)"); plt.legend(); plt.show()
# %% [markdown]
# ## 3. Your turn: a material from your own research
# Change the two lines below. Silicon is there as an example (experiment: 5.431 Å and about 98 GPa).
# %% settings
my_crystal = lambda a: bulk("Si", "diamond", a=a, cubic=True)
my_guess = 5.43
# %%
for name, calc in calcs.items():
    a0, B, _, _ = equation_of_state(my_crystal, my_guess, calc)
    print(f"{name:14s} a0 = {a0:.3f} Å   B = {B:.0f} GPa")
# %% [markdown]
# **Think about it:** the models differ from each other and from experiment. Which part of the difference comes from the DFT functional the models learned from, and which part from the models?
