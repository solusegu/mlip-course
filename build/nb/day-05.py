# title: Day 5 lab: compare architectures on one system
# where: Day 5
# page: day-05.html
# runtime: GPU
# pip: mace-torch sevenn
# files: labs/lab_tools.py
# %% [markdown]
# This notebook compares MACE-MP-0 and SevenNet-0. The third model of the lab, UMA, needs another version of a shared package, so it cannot be installed here. Use the [Day 10 UMA notebook](https://colab.research.google.com/github/solusegu/mlip-course/blob/main/notebooks/day-10-uma.ipynb) for it.
# %% settings
from ase.build import bulk
atoms = bulk("MgO", "rocksalt", a=4.21, cubic=True)      # put your own structure here
REPEATS = [2, 3, 4]                                      # box sizes for the timing: 64, 216 and 512 atoms
# %%
import time
import numpy as np
import matplotlib.pyplot as plt
import torch
from ase.filters import FrechetCellFilter
from ase.optimize import FIRE
from mace.calculators import mace_mp
from sevenn.calculator import SevenNetCalculator

device = "cuda" if torch.cuda.is_available() else "cpu"
calcs = {"MACE-MP-0": mace_mp(model="medium", default_dtype="float32"),
         "SevenNet-0": SevenNetCalculator("7net-0", device=device)}
networks = {"MACE-MP-0": calcs["MACE-MP-0"].models[0], "SevenNet-0": calcs["SevenNet-0"].model}
# %% [markdown]
# ## 1. Size, relaxed structure and forces
# %%
rattled = atoms.repeat(2)
rattled.rattle(0.1, seed=0)
forces = {}
for name, calc in calcs.items():
    a = atoms.copy()
    a.calc = calc
    FIRE(FrechetCellFilter(a), logfile=None).run(fmax=0.02, steps=200)
    b = rattled.copy()
    b.calc = calc
    forces[name] = b.get_forces()
    n = sum(p.numel() for p in networks[name].parameters())
    print(f"{name:11s} {n / 1e6:5.2f} M parameters   {a.get_potential_energy() / len(a):8.3f} eV/atom   volume {a.get_volume() / len(a):6.3f} Å³/atom")
one, two = forces.values()
print(f"forces differ by {1000 * np.sqrt(np.mean((one - two) ** 2)):.0f} meV/Å (RMS); typical force {1000 * np.sqrt(np.mean(one ** 2)):.0f} meV/Å")
# %% [markdown]
# ## 2. Time per step
# Every step is timed on slightly moved atoms, so nothing can be reused from the step before.
# %%
for name, calc in calcs.items():
    size, ms = [], []
    for r in REPEATS:
        a = atoms.repeat(r)
        a.calc = calc
        a.rattle(0.02, seed=0); a.get_forces()              # the first call also prepares the model
        t = time.time()
        for k in range(5):
            a.rattle(0.005, seed=k + 1); a.get_forces()
        size.append(len(a)); ms.append((time.time() - t) / 5 * 1000)
        print(f"{name:11s} {len(a):6d} atoms   {ms[-1]:8.0f} ms per step")
    plt.loglog(size, ms, "o-", label=name)
plt.xlabel("atoms"); plt.ylabel("ms per step"); plt.legend(); plt.show()
# %% [markdown]
# Add 8 or 10 to `REPEATS` for 4,096 or 8,000 atoms. If the GPU runs out of memory, that is a result too: write down the largest box each model can hold.
#
# **Finish the lab:** write one paragraph recommending an architecture for your own project.
