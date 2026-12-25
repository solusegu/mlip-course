# title: Day 9 lab: break your model on purpose
# where: Day 9
# page: day-09.html
# runtime: GPU
# pip: mace-torch
# files: labs/lab_tools.py labs/physics_checks.py
# drive: yes
# %% [markdown]
# ## 1. A committee to test
# The notebook trains three small copper models on EMT data. To test your own models, put their paths in `MY_MODELS`.
# %% settings
MY_MODELS = []           # for example ["mysys.model"]; two or more give a committee
N_STRUCTURES = 200
EPOCHS = 40
NVE_STEPS = 5000         # 10 ps; the lab asks for 50 ps
HOT = 1500               # K, for the stress test
HOT_STEPS = 3000
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase import Atoms
from ase.build import bulk
from ase.io import read, write
from lab_tools import copper_set, train_mace, load_mace, predict, run_md

frames = copper_set(N_STRUCTURES, kinds=("rattled", "strained", "vacancy"))
write("train.xyz", frames[40:]); write("test.xyz", frames[:40])
paths = MY_MODELS or [train_mace(f"member{s}", "train.xyz", epochs=EPOCHS, seed=s, batch_size=4) for s in (1, 2, 3)]
committee = [load_mace(p) for p in paths]
# %% [markdown]
# ## 2. Energy conservation
# Without a thermostat the total energy must stay constant. A steady slope means the forces are not the exact slope of the energy, or the time step is too long.
# %%
atoms = bulk("Cu", cubic=True, a=3.62).repeat(2)
atoms.calc = load_mace(paths[0], "float32")
t, _, temp, energy = run_md(atoms, 600, NVE_STEPS, dt=2.0, nve=True, every=10)
drift = np.polyfit(t, energy / len(atoms) * 1000, 1)[0]
plt.plot(t, (energy - energy[0]) / len(atoms) * 1000); plt.xlabel("time (ps)"); plt.ylabel("total energy (meV/atom)"); plt.show()
print(f"drift {drift:.4f} meV/atom/ps")
# %% [markdown]
# ## 3. Two atoms pushed together
# The energy should rise steeply at short distance. A dip below about 1.8 Å is a hole that hot atoms can fall into.
# %%
r = np.arange(0.5, 5.01, 0.05)
for k, m in enumerate(committee):
    e = []
    for d in r:
        pair = Atoms("Cu2", positions=[[0, 0, 0], [d, 0, 0]], cell=[20, 20, 20], pbc=True)
        pair.calc = m
        e.append(pair.get_potential_energy())
    plt.plot(r, np.array(e) - e[-1], label=f"model {k + 1}")
plt.ylim(-10, 20); plt.xlabel("distance (Å)"); plt.ylabel("energy (eV)"); plt.legend(); plt.show()
# %% [markdown]
# ## 4. Too hot
# Watch when the committee starts to disagree.
# %%
def spread(atoms):
    F = []
    for m in committee:
        a = atoms.copy(); a.calc = m
        F.append(a.get_forces())
    return np.linalg.norm(np.std(F, axis=0), axis=1).max()

atoms = bulk("Cu", cubic=True, a=3.7).repeat(2)
atoms.calc = load_mace(paths[0], "float32")
t, positions, temp, _ = run_md(atoms, HOT, HOT_STEPS, dt=2.0, every=30)
s = []
for p in positions:
    f = atoms.copy(); f.positions = p
    s.append(spread(f))
plt.plot(t, s); plt.xlabel("time (ps)"); plt.ylabel("largest committee spread (eV/Å)"); plt.show()
print(f"temperature {temp[len(temp) // 2:].mean():.0f} K, spread from {min(s):.2f} to {max(s):.2f} eV/Å")
# %% [markdown]
# ## 5. Is the spread an honest error bar?
# If it were, the points would scatter around the line.
# %%
P = [predict(m, read("test.xyz", index=":")) for m in committee]
f0 = np.concatenate([q["f0"] for q in P[0]])
F = np.array([np.concatenate([q["f1"] for q in p]) for p in P])
sigma, error = F.std(0), abs(F.mean(0) - f0)
bins = np.quantile(sigma, np.linspace(0, 1, 11)); which = np.clip(np.digitize(sigma, bins) - 1, 0, 9)
x = [sigma[which == b].mean() for b in range(10)]; y = [error[which == b].mean() for b in range(10)]
plt.loglog(x, y, "o-"); plt.axline((x[0], x[0]), (x[-1], x[-1]), color="k", lw=0.8)
plt.xlabel("committee spread (eV/Å)"); plt.ylabel("true error (eV/Å)"); plt.show()
print(f"the true error is on average {np.mean(error) / np.mean(sigma):.1f} times the spread")
# %% [markdown]
# ## 6. Nine physics checks
# None of them needs reference data. Compare your model with a pretrained one.
# %%
from mace.calculators import mace_mp
from physics_checks import run_checks
print("your model"); run_checks(bulk("Cu", cubic=True).repeat(2), committee[0])
print("\nMACE-MP-0 small"); run_checks(bulk("Cu", cubic=True).repeat(2), mace_mp(model="small", default_dtype="float64"));
