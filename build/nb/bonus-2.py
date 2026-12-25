# title: Bonus 2 lab: the band gap of silicon with two models
# where: Bonus unit 2
# page: bonus-electrons.html
# runtime: GPU
# pip: mace-torch
# files: labs/silicon_two_models.py
# %% [markdown]
# ## 1. Check the electronic model against known values
# One model moves the atoms (the Tersoff potential). A second one, a tight-binding model, gives the electrons. The gap should be 1.17 eV, and the cohesive energy −4.63 eV per atom.
# %% settings
TEMPERATURES = [300, 600, 900]
SEEDS = [1, 2]
MACE_STEPS = 1000        # 2 ps with the MLIP at each temperature
# %%
!python silicon_two_models.py --quick
import numpy as np
import matplotlib.pyplot as plt
from ase import units
from ase.build import bulk
from ase.md.bussi import Bussi
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
from silicon_two_models import KPTS, band_gap, gaps_from_md
# %% [markdown]
# ## 2. The gap against temperature
# %%
varshni = lambda T: 1.17 - 4.73e-4 * T**2 / (T + 636)      # fit to experiment
tersoff = []
for T in TEMPERATURES:
    g = np.concatenate([gaps_from_md((T, s))[1] for s in SEEDS])
    tersoff.append((g.mean(), g.std()))
    print(f"{T} K: gap {g.mean():.2f} ± {g.std():.2f} eV (experiment {varshni(T):.2f})")
# %% [markdown]
# ## 3. Replace the potential with an MLIP
# Only the model that moves the atoms changes. The electrons still come from the tight-binding model.
# %%
from mace.calculators import mace_mp
calc = mace_mp(model="small", default_dtype="float32")
mlip = []
for T in TEMPERATURES:
    a = bulk("Si", cubic=True, a=5.431).repeat(2); a.calc = calc
    rng = np.random.default_rng(0)
    MaxwellBoltzmannDistribution(a, temperature_K=2 * T, rng=rng)
    md = Bussi(a, 2 * units.fs, temperature_K=T, taut=50 * units.fs, rng=rng)
    md.run(MACE_STEPS // 4)
    g = []
    for _ in range(15):
        md.run(max(1, MACE_STEPS // 20)); g.append(band_gap(a))
    mlip.append((np.mean(g), np.std(g)))
    print(f"{T} K: gap {np.mean(g):.2f} ± {np.std(g):.2f} eV with MACE")
for name, d in (("Tersoff", tersoff), ("MACE-MP-0", mlip)):
    m, s = np.array(d).T; plt.errorbar(TEMPERATURES, m, s, fmt="o-", capsize=4, label=name)
t = np.linspace(0, 1000, 50); plt.plot(t, varshni(t), "k--", label="experiment"); plt.xlabel("temperature (K)"); plt.ylabel("gap (eV)"); plt.legend(); plt.show()
# %% [markdown]
# ## 4. One k-point instead of four
# %%
perfect = bulk("Si", cubic=True, a=5.431).repeat(2)
print(f"four k-points {band_gap(perfect):.2f} eV, Γ only {band_gap(perfect, KPTS[:1]):.2f} eV")
# %% [markdown]
# Γ alone misses the bottom of the conduction band, so the gap comes out too large. Figure B2.2 on the course page shows why.
