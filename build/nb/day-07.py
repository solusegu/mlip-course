# title: Day 7 lab: zero-shot, then fine-tune
# where: Day 7
# page: day-07.html
# runtime: GPU
# pip: mace-torch
# files: labs/lab_tools.py
# drive: yes
# %% [markdown]
# To run without DFT, a stronger model (MACE-MPA-0) plays the part of the reference and labels the silicon data. The small MACE-MP-0 model is the one you test and fine-tune. With your own DFT data, write `train.xyz` and `test.xyz` in the Day 2 format and skip step 1.
#
# ## 1. Data
# %% settings
N_TRAIN = 100
SIZES = [20, 100]        # how many structures to fine-tune on
EPOCHS = 30
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase.build import bulk
from ase.io import read, write
from mace.calculators import mace_mp
from lab_tools import silicon_set, train_mace, load_mace, predict, error_table

reference = mace_mp(model="medium-mpa-0", default_dtype="float64")
frames = silicon_set(reference, N_TRAIN + 30)
write("test.xyz", frames[:30])
write("train.xyz", frames[30:])
# %% [markdown]
# ## 2. Zero-shot test
# Fit a line through model forces against reference forces. A slope below 1 means the model is too soft.
# %%
base = mace_mp(model="small", default_dtype="float64")
test = read("test.xyz", index=":")

def parity(calc, name):
    p = predict(calc, test)
    f0 = np.concatenate([q["f0"] for q in p]); f1 = np.concatenate([q["f1"] for q in p])
    slope = (f0 @ f1) / (f0 @ f0)
    plt.plot(f0, f1, ".", alpha=0.3, label=f"{name}: slope {slope:.2f}")
    print(f"{name}: slope {slope:.3f}, force RMSE {1000 * np.sqrt(np.mean((f1 - f0) ** 2)):.0f} meV/Å")

def gamma_phonon(calc, a=5.45, h=0.01):
    """Frequency of silicon's optical phonon at Γ in THz: push one atom of the pair and read the force."""
    f = []
    for s in (h, -h):
        si = bulk("Si", a=a)
        si.positions[1, 0] += s
        si.calc = calc
        f.append(si.get_forces()[1, 0])
    k = -(f[0] - f[1]) / (2 * h) * 16.0218            # N/m
    mass = 28.0855 / 2 * 1.66054e-27                  # reduced mass, kg
    return np.sqrt(k / mass) / (2 * np.pi) / 1e12

parity(base, "zero-shot")
plt.axline((0, 0), slope=1, color="k", lw=0.8); plt.xlabel("reference force (eV/Å)"); plt.ylabel("model force (eV/Å)"); plt.legend(); plt.show()
print(f"phonon at Γ: reference {gamma_phonon(reference):.2f} THz, zero-shot {gamma_phonon(base):.2f} THz (experiment 15.6)")
# %% [markdown]
# ## 3. Fine-tune
# This is plain fine-tuning, which is quick. The learning rate is ten times smaller than for training from scratch, so the model does not forget what it knew.
# %%
train = read("train.xyz", index=":")
parity(base, "zero-shot")
for n in SIZES:
    write("part.xyz", train[:n])
    path = train_mace(f"ft_{n}", "part.xyz", epochs=EPOCHS, foundation_model="small", multiheads_finetuning=False, lr=0.001, batch_size=4)
    tuned = load_mace(path)
    parity(tuned, f"{n} structures")
    print(f"   phonon at Γ: {gamma_phonon(tuned):.2f} THz")
plt.axline((0, 0), slope=1, color="k", lw=0.8); plt.xlabel("reference force (eV/Å)"); plt.ylabel("model force (eV/Å)"); plt.legend(); plt.show()
# %% [markdown]
# Look at the phonon as well as the force error. In a short test (40 structures, 15 epochs) the force error fell from 214 to 77 meV/Å, but the phonon went from 10% too low to 10% too high. A phonon depends on tiny displacements, and the training is dominated by large ones. Always check the property you need, not only the force error.
#
# ## 4. Replay mode (slower, optional)
# The lab's own command keeps part of the original training data in the loop, so the model forgets less. It downloads that data first. Remove the `#` signs to run it.
# %%
# !mace_run_train --name=replay --foundation_model=small --multiheads_finetuning=True \
#   --pt_train_file=mp --train_file=train.xyz --valid_fraction=0.1 --test_file=test.xyz \
#   --energy_key=REF_energy --forces_key=REF_forces --E0s=estimated \
#   --max_num_epochs=10 --batch_size=4 --default_dtype=float32 --device=cuda
