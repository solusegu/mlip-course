# title: Bonus 1 lab: one proton, one potential
# where: Bonus unit 1
# page: bonus-constant-potential.html
# runtime: CPU
# files: labs/potentiostat.py
# %% [markdown]
# ## 1. The loop that holds a potential
# `slab_potential` stands in for a DFT run: it takes the extra electrons on the slab and returns the electrode potential. `fix_potential` changes the number of electrons until the potential is right.
# %%
import numpy as np
import matplotlib.pyplot as plt
import potentiostat as ps

n, history = ps.fix_potential(-1.0)
for k, (electrons, U) in enumerate(history): print(f"run {k}: {electrons:7.4f} electrons   {U:7.4f} V")
x = np.linspace(-0.3, 1.1, 100)
plt.plot(x, [ps.slab_potential(v) for v in x]); plt.plot(*zip(*history), "o"); plt.axhline(-1.0, ls="--", color="k")
plt.xlabel("extra electrons"); plt.ylabel("potential (V)"); plt.show()
# %% [markdown]
# ## 2. When does it need many runs?
# Change the targets and first guesses (the capacitance in electrons per volt). Every run stands for a full DFT calculation. The loop normally corrects its guess from the last two runs; the second number shows what happens without that.
# %%
def runs(target, guess, update):
    n, h = ps.fix_potential(target, capacitance=guess, update=update)
    return str(len(h)) if abs(h[-1][1] - target) < 0.005 else "no answer after 20"

for target in (-0.5, -1.0, -1.5):
    for guess in (0.1, 0.3, 1.0, 3.0):
        print(f"target {target:4.1f} V, first guess {guess}: {runs(target, guess, True)} runs, without correction {runs(target, guess, False)}")
# %% [markdown]
# ## 3. How wrong is a calculation at fixed charge?
# A step that moves 0.6 electrons lets the potential drift. A larger cell drifts less.
# %%
for name, a in (("3 × 3", 50.9), ("4 × 4", 90.5), ("6 × 6", 203.7), ("8 × 8", 362.1)):
    drift, error = ps.fixed_charge_error(0.6, a)
    print(f"{name}: potential drifts by {drift:.2f} V, energy error {error:.2f} eV")
# %% [markdown]
# ## 4. The energy to compare at fixed potential
# The grand potential Ω is a downward parabola in U, and its curvature gives the capacitance.
# %%
electrons = np.linspace(-0.6, 0.6, 25)
U = np.array([ps.slab_potential(v) for v in electrons])
energy = -np.concatenate([[0], np.cumsum(0.5 * (U[1:] + U[:-1]) * np.diff(electrons))])       # dE = −U dN
omega = ps.grand_potential(energy, U, electrons)
c = -2 * np.polyfit(U, omega, 2)[0]
print(f"capacitance {c:.2f} e/V, or {c * 1.602e-19 / (ps.AREA * 1e-16) * 1e6:.0f} µF/cm²")
plt.plot(U, omega, "o-"); plt.xlabel("potential (V)"); plt.ylabel("Ω (eV)"); plt.show()
# %% [markdown]
# **Left for you, on a cluster:** H on Cu(111) with a real DFT code at fixed charge and at fixed potential.
