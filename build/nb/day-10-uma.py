# title: Day 10 lab with UMA: charge and spin
# where: Day 10
# page: day-10.html
# runtime: GPU
# pip: fairchem-core torchvision
# %% [markdown]
# The install above also swaps Colab's PyTorch for the version UMA needs, so it takes a few minutes.
#
# ## 1. Get access to UMA (once)
# 1. Make a free account at [huggingface.co](https://huggingface.co).
# 2. Open the [UMA model page](https://huggingface.co/facebook/UMA), read the licence and request access.
# 3. Create a read token under Settings → Access Tokens, and paste it into the box that the next cell shows. Never write the token into the notebook itself.
# %%
from huggingface_hub import login
login()
# %% [markdown]
# ## 2. Load the model
# %%
import numpy as np
import matplotlib.pyplot as plt
import torch
from ase import Atoms
from ase.build import molecule
from fairchem.core import pretrained_mlip, FAIRChemCalculator

device = "cuda" if torch.cuda.is_available() else "cpu"
unit = pretrained_mlip.get_predict_unit("uma-s-1p2p1", device=device, inference_settings="single_point")

def energy(atoms, charge, spin):                 # spin = 2S + 1
    atoms.info.update({"charge": charge, "spin": spin})
    atoms.calc = FAIRChemCalculator(unit, task_name="omol")      # a new calculator each time, so no result is reused
    return atoms.get_potential_energy()
# %% [markdown]
# ## 3. Charge and spin change the answer
# %%
print("CH2, singlet minus triplet:", round(energy(molecule("CH2_s1A1d"), 0, 1) - energy(molecule("CH2_s3B1d"), 0, 3), 3), "eV")
print("OH radical minus OH- anion:", round(energy(molecule("OH"), 0, 2) - energy(molecule("OH"), -1, 1), 3), "eV")
# %% [markdown]
# Experiment gives about 0.39 eV for CH₂ and 1.83 eV for OH (its electron affinity). Now comment out the `atoms.info.update` line, run both cells again, and see how far the results move.
#
# ## 4. Na⁺ and Cl⁻ pulled apart
# %%
distances = np.array([3, 3.5, 4, 5, 6, 7, 8, 9])
e = np.array([energy(Atoms("NaCl", positions=[[0, 0, 0], [d, 0, 0]], cell=[40, 40, 40]), 0, 1) for d in distances])
plt.plot(distances, e - e[-1], "o-", label="UMA (omol)")
plt.plot(distances, -14.40 / distances + 14.40 / distances[-1], "k--", label="Coulomb, −14.40/r")
plt.xlabel("distance (Å)"); plt.ylabel("energy relative to 9 Å (eV)"); plt.legend(); plt.show()
