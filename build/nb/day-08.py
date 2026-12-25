# title: Day 8 lab: active learning
# where: Day 8
# page: day-08.html
# runtime: GPU
# pip: mace-torch
# files: labs/lab_tools.py
# drive: yes
# %% [markdown]
# A committee of small models explores hot copper, and the structures it disagrees about most are labelled and added to the training set. ASE's EMT potential stands in for DFT, so labels are free and you can check the true error, which you cannot do in real work.
# %% settings
START = 20               # structures in the first training set
MODELS = 3               # size of the committee; the lab uses 4
ROUNDS = 2               # rounds of new labels
TRAIN_STEPS = 1000       # training steps per model, however large the data set is
MD_STEPS = 2000          # 4 ps per round
PICK = 20                # new structures per round
T = 900                  # 1.5 times a target of 600 K
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase.build import bulk
from ase.calculators.emt import EMT
from ase.io import write
from lab_tools import copper_set, label, train_mace, load_mace, run_md

data = copper_set(START, kinds=("strained",))            # a poor start on purpose: one kind of structure only
history = []

def spread(committee, atoms):
    """Largest standard deviation of the force on any atom (eV/Å)."""
    F = []
    for m in committee:
        a = atoms.copy(); a.calc = m
        F.append(a.get_forces())
    return np.linalg.norm(np.std(F, axis=0), axis=1).max(), np.mean(F, axis=0)

for r in range(ROUNDS + 1):
    write("train.xyz", data)
    epochs = max(1, 2 * TRAIN_STEPS // len(data))         # with two structures per step
    committee = [load_mace(train_mace(f"round{r}_{s}", "train.xyz", epochs=epochs, seed=s, batch_size=2), "float32") for s in range(1, MODELS + 1)]

    atoms = bulk("Cu", cubic=True, a=3.65).repeat(2)
    atoms.calc = committee[0]
    _, positions, _, _ = run_md(atoms, T, MD_STEPS, dt=2.0, every=20, seed=r)

    sigma, error, frames = [], [], []
    for p in positions:
        f = atoms.copy(); f.calc = None; f.positions = p
        if f.get_all_distances(mic=True)[np.triu_indices(len(f), 1)].min() < 1.7:
            print("   the simulation broke down here: later frames are nonsense, so they are not labelled")
            break
        s, mean = spread(committee, f)
        f.calc = EMT()
        sigma.append(s); error.append(np.linalg.norm(mean - f.get_forces(), axis=1).max()); frames.append(f)
    history.append((len(data), np.max(sigma), np.mean(sigma), np.mean(error)))
    print(f"round {r}: {len(data)} structures, largest spread {np.max(sigma):.3f}, mean spread {np.mean(sigma):.3f}, true error {np.mean(error):.3f} eV/Å")
    if r < ROUNDS:
        best = []                                        # most uncertain first, but never two neighbours in time
        for k in np.argsort(sigma)[::-1]:
            if all(abs(k - b) > 1 for b in best): best.append(k)
            if len(best) == PICK: break
        data += [label(frames[k], EMT(), "active") for k in best]
# %% [markdown]
# ## Did it work?
# %%
n, top, mean, true = zip(*history)
plt.plot(range(len(n)), top, "o-", label="largest committee spread")
plt.plot(range(len(n)), mean, "s-", label="mean committee spread")
plt.plot(range(len(n)), true, "^-", label="true error (only known here)")
plt.xticks(range(len(n)), [f"round {i}\n{k} structures" for i, k in enumerate(n)])
plt.ylabel("force (eV/Å)"); plt.ylim(0); plt.legend(); plt.show()
# %% [markdown]
# **Think about it:** is the spread larger or smaller than the true error? A committee usually underestimates it, because its members share the same data and the same blind spots (Day 9). In a short test, one round cut the true error from 0.33 to 0.20 eV/Å while the spread went up, and the spread stayed 4 to 10 times smaller than the true error.
#
# **In real work:** replace `EMT()` in the `label(...)` line by DFT single points, use longer runs, and stop when the spread and your target property no longer change.
