# title: Field guide lab: fine-tune several ways
# where: the learning-schemes guide
# page: learning-schemes.html
# runtime: GPU
# pip: mace-torch
# files: labs/lab_tools.py
# drive: yes
# %% [markdown]
# MACE-MPA-0 plays the part of the reference, so no DFT is needed. MACE-MP-0 small is fine-tuned on silicon in four ways, and each result is tested on silicon, on other materials (did it forget?) and on a phonon.
# %% settings
N_TRAIN, N_TEST = 100, 50
EPOCHS = 30              # the lab uses 50
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase.build import bulk
from ase.io import write
from mace.calculators import mace_mp
from lab_tools import silicon_set, label, predict, train_mace, load_mace

reference = mace_mp(model="medium-mpa-0", default_dtype="float64")
frames = silicon_set(reference, N_TRAIN + N_TEST)
test = frames[:N_TEST]
write("train.xyz", frames[N_TEST:])

others = []                                               # materials that are not in the training set
rng = np.random.default_rng(1)
for a in (bulk("MgO", "rocksalt", a=4.21, cubic=True), bulk("Cu", cubic=True, a=3.61), bulk("NaCl", "rocksalt", a=5.64, cubic=True), bulk("GaAs", "zincblende", a=5.65, cubic=True)):
    for _ in range(5):
        b = a.repeat(2); b.positions += rng.normal(0, 0.08, b.positions.shape)
        others.append(label(b, reference))

def rmse(calc, frames):
    p = predict(calc, frames)
    return 1000 * np.sqrt(np.mean(np.concatenate([q["f1"] - q["f0"] for q in p]) ** 2))

def gamma_phonon(calc, a=5.45, h=0.01):
    f = []
    for s in (h, -h):
        si = bulk("Si", a=a); si.positions[1, 0] += s; si.calc = calc
        f.append(si.get_forces()[1, 0])
    return np.sqrt(-(f[0] - f[1]) / (2 * h) * 16.0218 / (28.0855 / 2 * 1.66054e-27)) / (2 * np.pi) / 1e12
# %% [markdown]
# ## Train and compare
# `freeze=5` trains only the last products and the readouts, `freeze=6` only the readouts. LoRA adds small extra matrices and leaves the original weights alone. MACE normally keeps only the elements in your training data; `foundation_model_elements=True` keeps all 89, so that the other materials can be tested.
# %%
variants = {"full": {}, "freeze 5": dict(freeze=5), "freeze 6": dict(freeze=6), "LoRA": dict(lora=True, lora_rank=8)}
results = {"before": mace_mp(model="small", default_dtype="float64")}
for name, options in variants.items():
    results[name] = load_mace(train_mace("ft_" + name.replace(" ", ""), "train.xyz", epochs=EPOCHS, foundation_model="small",
                                         multiheads_finetuning=False, foundation_model_elements=True, lr=0.001, batch_size=4, **options))
rows = [(name, rmse(c, test), rmse(c, others), gamma_phonon(c)) for name, c in results.items()]
print(f"{'':10s}{'silicon':>12s}{'other materials':>18s}{'phonon at Γ':>14s}")
for name, a, b, g in rows: print(f"{name:10s}{a:8.0f} meV/Å{b:12.0f} meV/Å{g:10.2f} THz")
print(f"{'reference':10s}{'':32s}{gamma_phonon(reference):14.2f} THz")
for name, a, b, _ in rows: plt.plot(a, b, "o", ms=9, label=name)
plt.xlabel("force error on silicon (meV/Å)"); plt.ylabel("force error on other materials (meV/Å)"); plt.legend(); plt.show()
# %% [markdown]
# The best model sits at the lower left: better on silicon without getting worse elsewhere.
#
# **Left for you:** multihead replay (the last cell of the [Day 7 notebook](https://colab.research.google.com/github/solusegu/mlip-course/blob/main/notebooks/day-07.ipynb)), hot MD to test stability, and the Δ-model.
