# title: Day 6 lab: train MACE from scratch
# where: Day 6
# page: day-06.html
# runtime: GPU
# pip: mace-torch
# files: labs/lab_tools.py
# drive: yes
# %% [markdown]
# ## 1. Data, with one kind held out
# The notebook makes copper structures of four kinds and labels them with the EMT potential in place of DFT. The model never sees a surface during training, so surfaces test how it copes with something new. To use your own data, write `train.xyz` and `test.xyz` with the Day 2 notebook instead.
# %% settings
N_STRUCTURES = 400
EPOCHS = 100             # the lab asks for 100 to 200
CHANNELS = 64            # the lab asks for 128
# %%
import numpy as np
import matplotlib.pyplot as plt
import torch
from ase.io import read, write
from lab_tools import copper_set, load_mace, predict, error_table, train_mace

frames = copper_set(N_STRUCTURES)
seen = [f for f in frames if f.info["config_type"] != "surface"]
surfaces = [f for f in frames if f.info["config_type"] == "surface"]
k = len(seen) // 6
write("train.xyz", seen[k:])
write("test.xyz", seen[:k] + surfaces[:k])
print(len(seen) - k, "training and", 2 * k, "test structures")
# %% [markdown]
# ## 2. Train
# This uses float32, because the free T4 GPU is very slow in float64. The stress labels matter because these cells differ in volume, and forces barely notice a change of volume. In a test without them, the energy error stayed near 50 meV/atom and grew with the change in volume. With them it fell below 10. `--swa` gives the energies more weight in the last quarter of the training, and `--ema` averages the weights. `--restart_latest` continues from the last checkpoint if Colab disconnects.
# %%
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
!mace_run_train --name=mysys --train_file=train.xyz --valid_fraction=0.1 \
  --test_file=test.xyz --E0s=average --model=MACE --r_max=5.0 \
  --num_channels={CHANNELS} --max_L=0 --energy_key=REF_energy --forces_key=REF_forces \
  --stress_key=REF_stress --compute_stress=True --loss=stress --stress_weight=100 --energy_weight=10 \
  --batch_size=8 --max_num_epochs={EPOCHS} --swa --ema --default_dtype=float32 \
  --device={DEVICE} --restart_latest 2>&1 | grep -E "Epoch|Error:" | tail -25
# %% [markdown]
# ## 3. Errors by kind of structure
# %%
model = load_mace("mysys_stagetwo.model")
pred = predict(model, read("test.xyz", index=":"))
error_table(pred)

fig, ax = plt.subplots(1, 2, figsize=(10, 4.5))
for kind in sorted({p["kind"] for p in pred}):
    s = [p for p in pred if p["kind"] == kind]
    ax[0].plot([p["e0"] for p in s], [p["e1"] for p in s], "o", alpha=0.6, label=kind)
    ax[1].plot(np.concatenate([p["f0"] for p in s]), np.concatenate([p["f1"] for p in s]), ".", alpha=0.4, label=kind)
for a, name in zip(ax, ("energy (eV/atom)", "force (eV/Å)")):
    a.axline((0, 0), slope=1, color="k", lw=0.8)
    a.set_xlabel("reference " + name); a.set_ylabel("model " + name); a.legend()
plt.tight_layout(); plt.show()
# %% [markdown]
# The surfaces should be clearly worse than the kinds the model has seen. That gap is what an average test error hides.
#
# ## 4. Learning curve
# Three models are trained on 10%, 30% and all of the data. The small sets get more epochs, so every model takes about the same number of training steps.
# %%
train = read("train.xyz", index=":")
test = [f for f in read("test.xyz", index=":") if f.info["config_type"] != "surface"]
sizes, errors = [], []
for share in (0.1, 0.3, 1.0):
    part = train[: max(20, int(share * len(train)))]
    write("part.xyz", part)
    path = train_mace(f"curve_{len(part)}", "part.xyz", epochs=int(EPOCHS * len(train) / len(part)), num_channels=CHANNELS)
    p = predict(load_mace(path), test)
    sizes.append(len(part)); errors.append(1000 * np.sqrt(np.mean(np.concatenate([q["f1"] - q["f0"] for q in p]) ** 2)))
    print(f"{len(part):4d} structures: force error {errors[-1]:.1f} meV/Å")
plt.loglog(sizes, errors, "o-"); plt.xlabel("training structures"); plt.ylabel("force RMSE (meV/Å)"); plt.show()
# %% [markdown]
# A straight line that still falls says more data will help. A line that flattens says the model, the labels or the training is now the limit.
