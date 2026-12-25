# title: Day 10 lab: see what a cutoff misses
# where: Day 10
# page: day-10.html
# runtime: GPU
# pip: "mace-torch[polar]" torch-dftd
# %% [markdown]
# This notebook covers the ion pair and the dispersion correction with MACE models. The charge and spin example uses UMA, which has its own [Day 10 UMA notebook](https://colab.research.google.com/github/solusegu/mlip-course/blob/main/notebooks/day-10-uma.ipynb).
#
# ## 1. Na⁺ and Cl⁻ pulled apart
# The short-range model here is MACE-MP-0. It has a 6 Å cutoff and no idea of charge. MACE-POLAR-1 adds long-range electrostatics and takes the total charge and spin. It is free for academic use only (ASL licence).
# %% settings
distances = [3, 3.5, 4, 5, 6, 7, 8, 9]       # Å
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase import Atoms
from ase.build import molecule
from mace.calculators import mace_mp, mace_polar

models = {"MACE-MP-0 (short range)": mace_mp(model="small", default_dtype="float64"),
          "MACE-POLAR-1 (long range)": mace_polar(model="polar-1-s", default_dtype="float64")}
curves = {}
for name, calc in models.items():
    e = []
    for d in distances:
        pair = Atoms("NaCl", positions=[[0, 0, 0], [d, 0, 0]])
        pair.info.update(charge=0, spin=1)
        pair.calc = calc
        e.append(pair.get_potential_energy())
    curves[name] = np.array(e)

coulomb = -14.40 / np.array(distances)
for name, e in curves.items():
    plt.plot(distances, e - e[-1], "o-", label=name)
plt.plot(distances, coulomb - coulomb[-1], "k--", label="Coulomb, −14.40/r")
plt.xlabel("distance (Å)"); plt.ylabel("energy relative to 9 Å (eV)"); plt.legend(); plt.show()
for name, e in curves.items():
    print(f"{name:26s} change from 7 to 9 Å: {e[-1] - e[-3]:.3f} eV   (Coulomb {coulomb[-1] - coulomb[-3]:.3f})")
# %% [markdown]
# Beyond its cutoff the short-range model is exactly flat: the two ions no longer know about each other.
#
# ## 2. Dispersion: a correction is only as good as the model under it
# D3 adds the long-range attraction that the PBE functional lacks, as a second calculator on top of the first. Test it on two stacked benzene rings, which attract by about 0.07 eV near 3.9 Å in accurate calculations. MACE-POLAR-1 learned from a functional that already includes dispersion.
# %%
import torch
from ase.calculators.mixing import SumCalculator
from torch_dftd.torch_dftd3_calculator import TorchDFTD3Calculator

device = "cuda" if torch.cuda.is_available() else "cpu"
plain = mace_mp(model="medium", default_dtype="float64")
d3 = TorchDFTD3Calculator(xc="pbe", damping="bj", device=device, dtype=torch.float64)
r = np.arange(3.3, 9.01, 0.3)

def stack(calc):
    e = []
    for d in r:
        ring, other = molecule("C6H6"), molecule("C6H6")
        other.positions[:, 2] += d
        pair = ring + other
        pair.info.update(charge=0, spin=1)
        pair.calc = calc
        e.append(pair.get_potential_energy())
    return np.array(e) - e[-1]

for name, calc in (("MACE-MP-0", plain), ("MACE-MP-0 + D3", SumCalculator([plain, d3])), ("MACE-POLAR-1", models["MACE-POLAR-1 (long range)"])):
    e = stack(calc)
    plt.plot(r, e, "o-", label=name)
    print(f"{name:15s} lowest point {e.min():.3f} eV at {r[e.argmin()]:.1f} Å")
plt.plot(3.9, -0.07, "k*", ms=12, label="accurate reference"); plt.ylim(-0.4, 0.2); plt.axhline(0, color="k", lw=0.8); plt.xlabel("distance between rings (Å)"); plt.ylabel("energy (eV)"); plt.legend(); plt.show()
# %% [markdown]
# The materials model already binds the pair about twice as strongly as it should, although PBE, the functional it learned from, gives almost no attraction. It never saw stacked molecules in training. Adding D3 then makes the answer worse, not better. Before you add a correction, check what the plain model does.
#
# **Left for you:** the path-integral run with i-PI, which needs a longer job than free Colab allows.
