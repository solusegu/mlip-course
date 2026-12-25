# title: Day 17 lab: a carbonate electrolyte (short practice version)
# where: Day 17
# page: day-17.html
# runtime: GPU
# pip: "mace-torch[polar]"
# files: labs/lab_tools.py
# drive: yes
# %% [markdown]
# The full lab takes about 184 hours on a large GPU, so do it on a cluster. This version builds a very small box of 1 M LiPF₆ in EC:DMC and looks at what surrounds the lithium ion. One ion and a few picoseconds are far too little for diffusion or conductivity.
#
# The model is MACE-POLAR-1 small. It includes lithium and long-range electrostatics, and takes the total charge and spin. It is free for academic use only (ASL licence).
# %% settings
COUNTS = {"Li": 1, "PF6": 1, "EC": 6, "DMC": 6}       # 140 atoms, about 1 M
EQUIL_STEPS = 2000       # 1 ps
PROD_STEPS = 6000        # 3 ps; the lab asks for at least 2 ns
# %% [markdown]
# ## 1. Pack the box
# Molecules start on a loose grid and are squeezed step by step to 1.30 g/cm³, close to the measured density. For larger boxes use Packmol.
# %%
import numpy as np
import matplotlib.pyplot as plt
from mace.calculators import mace_polar
from lab_tools import pack_box, run_md, rdf

calc = mace_polar(model="polar-1-s", default_dtype="float32")
box = pack_box(COUNTS, 1.30, calc, info={"charge": 0, "spin": 1})
symbols = np.array(box.get_chemical_symbols())
print(f"{len(box)} atoms in a box of {box.cell[0, 0]:.2f} Å")
# %% [markdown]
# ## 2. Run at 300 K
# %%
run_md(box, 300, EQUIL_STEPS, dt=0.5, every=20, log=25)
t, pos, temp, _ = run_md(box, 300, PROD_STEPS, dt=0.5, every=20, start=False, log=50)
print(f"mean temperature {temp.mean():.0f} K")
# %% [markdown]
# ## 3. What surrounds the lithium ion?
# Experiments and larger simulations find about four oxygen atoms near 2.0 Å in carbonate electrolytes.
# %%
Li, O = np.where(symbols == "Li")[0], np.where(symbols == "O")[0]
r, g = rdf(pos, box.cell.array, Li, O, bins=60)
n = np.cumsum(g * 4 * np.pi * r**2 * (r[1] - r[0])) * len(O) / box.get_volume()
F = np.where(symbols == "F")[0]
rF, gF = rdf(pos, box.cell.array, Li, F, bins=60)
nF = np.cumsum(gF * 4 * np.pi * rF**2 * (rF[1] - rF[0])) * len(F) / box.get_volume()
fig, ax = plt.subplots(); ax.plot(r, g); ax.set_xlabel("Li–O distance (Å)"); ax.set_ylabel("g(r)")
ax2 = ax.twinx(); ax2.plot(r, n, "k--"); ax2.set_ylim(0, 8); ax2.set_ylabel("oxygen atoms within r"); plt.show()
print(f"first peak at {r[g.argmax()]:.2f} Å, {np.interp(2.8, r, n):.1f} oxygen and {np.interp(2.8, rF, nF):.1f} fluorine atoms within 2.8 Å")
# %% [markdown]
# Expect fewer than four oxygen atoms here. The box starts from random positions, and the solvent needs tens of picoseconds or more to arrange itself around the ion. This is why real electrolyte runs are long.
#
# **Left for you, on a cluster:** fine-tune on DFT frames, run about 2,000 atoms at constant pressure and then 2 ns or more, and compute density, diffusion, conductivity and the transference number.
