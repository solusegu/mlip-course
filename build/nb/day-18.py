# title: Day 18 lab: from adsorption energies to a free-energy diagram
# where: Day 18
# page: day-18.html
# runtime: GPU
# pip: mace-torch
# %% [markdown]
# The lab suggests UMA with the task `oc20`, which was trained for catalysis. UMA needs a Hugging Face account and a licence (see the [Day 10 UMA notebook](https://colab.research.google.com/github/solusegu/mlip-course/blob/main/notebooks/day-10-uma.ipynb)). So that you can start at once, this notebook uses MACE-MPA-0, a general materials model.
#
# To switch to UMA: change the install line above to `%pip install -q fairchem-core torchvision`, restart, log in as in the Day 10 UMA notebook, and set `MODEL = "uma"`.
# %% settings
MODEL = "mace"           # "mace" or "uma"
METAL, A_GUESS = "Pt", 3.95
SIZE = (3, 3, 4)
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase import Atoms
from ase.build import add_adsorbate, bulk, fcc111, molecule
from ase.constraints import FixAtoms
from ase.eos import EquationOfState
from ase.optimize import BFGS

if MODEL == "uma":
    import torch
    from fairchem.core import pretrained_mlip, FAIRChemCalculator
    device = "cuda" if torch.cuda.is_available() else "cpu"
    calc = FAIRChemCalculator(pretrained_mlip.get_predict_unit("uma-s-1p2p1", device=device, inference_settings="single_point"), task_name="oc20")
else:
    from mace.calculators import mace_mp
    calc = mace_mp(model="medium-mpa-0", default_dtype="float64")

def relax(atoms, fmax=0.03, steps=200):
    atoms.info.pop("adsorbate_info", None)                # ASE notes that MACE cannot compare
    atoms.calc = calc
    BFGS(atoms, logfile=None).run(fmax=fmax, steps=steps)
    return atoms.get_potential_energy()

V, E = [], []
for a in A_GUESS * np.linspace(0.97, 1.03, 7):
    b = bulk(METAL, a=a); b.calc = calc
    V.append(b.get_volume()); E.append(b.get_potential_energy())
a0 = (4 * EquationOfState(V, E).fit()[0]) ** (1 / 3)
print(f"{METAL}: lattice constant {a0:.3f} Å")
# %% [markdown]
# ## 1. Place O, OH and OOH on every site
# Energies are relative to the clean slab, H₂O and H₂, so no O₂ molecule is needed. DFT describes O₂ badly.
# %%
def slab():
    s = fcc111(METAL, SIZE, a=a0, vacuum=10); s.pbc = True
    z = s.positions[:, 2]
    s.set_constraint(FixAtoms(mask=z < z.mean()))         # the lower half stays put
    return s

def gas(name):
    m = molecule(name); m.set_cell([15, 15, 15]); m.center(); m.pbc = True
    return relax(m)

E_slab, H2, H2O = relax(slab()), gas("H2"), gas("H2O")
species = {"O": Atoms("O"),
           "OH": Atoms("OH", positions=[[0, 0, 0], [0.75, 0, 0.60]]),
           "OOH": Atoms("OOH", positions=[[0, 0, 0], [1.20, 0, 0.75], [1.05, 0, 1.72]])}
reference = {"O": H2O - H2, "OH": H2O - H2 / 2, "OOH": 2 * H2O - 1.5 * H2}
height = {"ontop": 2.0, "bridge": 1.6, "fcc": 1.3, "hcp": 1.3}
best = {}
for name, ads in species.items():
    for site, h in height.items():
        s = slab()
        add_adsorbate(s, ads, h + (0.3 if name != "O" else 0), site)
        e = relax(s) - E_slab - reference[name]
        whole = name == "O" or s.get_distance(-2, -1, mic=True) < 1.2                   # O–H still intact
        if name == "OOH": whole = whole and s.get_distance(-3, -2, mic=True) < 1.8      # O–O too
        print(f"{name:4s} started {site:7s} ΔE = {e:6.2f} eV{'' if whole else '   fell apart, not used'}")
        if whole and (name not in best or e < best[name][0]): best[name] = (e, site)
print("lowest:", {k: (round(float(v[0]), 2), v[1]) for k, v in best.items()})
# %% [markdown]
# ## 2. Free-energy diagram
# The corrections for zero-point energy and entropy are the usual literature values (0.05 eV for O, 0.35 for OH, 0.40 for OOH). Problem 18.1 on the course page uses 1.58 eV for O and 0.80 eV for OH on Pt(111).
# %%
correction = {"O": 0.05, "OH": 0.35, "OOH": 0.40}
if len(best) < 3:
    print("one species never stayed whole: try another SIZE or starting height before you trust a diagram")
else:
    G = {k: best[k][0] + correction[k] for k in best}
    levels = np.array([4.92, G["OOH"], G["O"], G["OH"], 0.0])          # O2, OOH*, O*, OH*, H2O
    down = levels[:-1] - levels[1:]                                    # energy released by each reduction step
    U_orr, U_oer = down.min(), down.max()
    for U, style in ((0.0, "-"), (U_orr, "--")):
        y = levels - U * np.arange(4, -1, -1)
        for k, v in enumerate(y): plt.plot([k - 0.3, k + 0.3], [v, v], "C0" if U == 0 else "C1", lw=3, label=f"U = {U:.2f} V" if k == 0 else None)
        plt.plot(np.arange(5), y, style, color="gray", lw=0.8)
    plt.xticks(range(5), ["O₂", "OOH*", "O*", "OH*", "H₂O"]); plt.ylabel("free energy (eV)"); plt.legend(); plt.show()
    print({k: round(float(v), 2) for k, v in G.items()})
    print(f"oxygen reduction: limiting potential {U_orr:.2f} V, overpotential {1.23 - U_orr:.2f} V")
    print(f"oxygen evolution: limiting potential {U_oer:.2f} V, overpotential {U_oer - 1.23:.2f} V")
# %% [markdown]
# **Left for you:** check the three winners with DFT single points, and run the metal–water interface for 1 ns on a cluster.
