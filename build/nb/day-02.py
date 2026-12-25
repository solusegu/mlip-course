# title: Day 2 lab: build and audit a data set
# where: Day 2
# page: day-02.html
# runtime: CPU
# pip: ase
# files: labs/lab_tools.py
# %% [markdown]
# ## 1. Get some data
# If you have DFT outputs, upload them with the folder icon on the left and list them in `MY_FILES`. If not, leave the list empty: the notebook makes 200 copper structures and labels them with a simple potential (EMT) that plays the part of DFT.
# %% settings
MY_FILES = []          # for example ["vasprun.xml"], from VASP, Quantum ESPRESSO or CP2K
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase import Atoms
from ase.io import read, write
from lab_tools import copper_set

if MY_FILES:
    frames = []
    for name in MY_FILES:
        for f in read(name, index=":"):
            f.info["REF_energy"] = f.get_potential_energy()
            f.arrays["REF_forces"] = f.get_forces()
            if f.pbc.all(): f.info["REF_stress"] = f.get_stress()     # needs a DFT run that computed the stress
            f.info["config_type"] = name
            f.calc = None
            frames.append(f)
else:
    frames = copper_set(200)
    # two planted faults, as if some frames came from a run with other settings
    for k in (17, 58, 121):
        frames[k].info["REF_energy"] += 1.0 * len(frames[k])      # a different energy zero
    for k in (30, 77):
        frames[k].arrays["REF_forces"] += 0.02                    # forces that do not add up to zero

write("train.xyz", frames)         # the same keys for every source
print(len(frames), "structures written to train.xyz")
# %% [markdown]
# ## 2. Look at every kind of structure
# A structure whose energy sits far from others of the same kind is suspicious.
# %%
frames = read("train.xyz", index=":")
kinds = sorted({f.info["config_type"] for f in frames})
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
suspects = []
for x, kind in enumerate(kinds):
    index = [i for i, f in enumerate(frames) if f.info["config_type"] == kind]
    e = np.array([frames[i].info["REF_energy"] / len(frames[i]) for i in index])
    fmax = [np.linalg.norm(frames[i].arrays["REF_forces"], axis=1).max() for i in index]
    ax[0].plot(np.full(len(e), x), e, "o", alpha=0.4)
    ax[1].plot(np.full(len(e), x), fmax, "o", alpha=0.4)
    spread = 1.4826 * np.median(abs(e - np.median(e)))            # a spread that outliers cannot stretch
    suspects += [i for i, v in zip(index, e) if abs(v - np.median(e)) > 8 * spread]
for a, label in zip(ax, ("energy (eV/atom)", "largest force (eV/Å)")):
    a.set_xticks(range(len(kinds)), kinds); a.set_ylabel(label)
plt.show()
print("energy outliers:", sorted(suspects))
# %% [markdown]
# ## 3. Check the net force
# Forces on all atoms must add up to zero. A net force above about 1 meV/Å per atom points to loose DFT settings.
# %%
net = np.array([1000 * np.linalg.norm(f.arrays["REF_forces"].sum(0)) / len(f) for f in frames])
print("above 1 meV/Å/atom:", np.where(net > 1)[0], "of", len(net), "structures")
# %% [markdown]
# ## 4. Isolated-atom energies (E0s)
# Compute one atom in a large box with the same settings as the data. Here the EMT potential stands in for DFT.
# %%
from ase.calculators.emt import EMT
atom = Atoms("Cu", cell=[15, 15, 15], pbc=True)
atom.calc = EMT()
print("E0 of Cu:", round(atom.get_potential_energy(), 3), "eV")
# %% [markdown]
# ## 5. Write the clean set
# %%
bad = set(suspects) | set(np.where(net > 1)[0])
clean = [f for i, f in enumerate(frames) if i not in bad]
write("train_clean.xyz", clean)
print("removed", sorted(int(i) for i in bad), "and kept", len(clean))
# %% [markdown]
# **Left for you:** repeat the net-force check on a public data set you plan to use, and compute E0s with your own DFT code.
