# title: Day 14 lab: phonons and elastic constants
# where: Day 14
# page: day-14.html
# runtime: GPU
# pip: mace-torch phonopy
# %% [markdown]
# Everything here uses float64, because phonons depend on very small force differences.
# %% settings
MODEL = "medium"         # MACE-MP-0; try "medium-mpa-0" too
SUPERCELLS = [2, 4]      # repeats of the 8-atom cube: 64 and 512 atoms
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase import Atoms
from ase.build import bulk
from ase.filters import FrechetCellFilter
from ase.optimize import BFGS
from ase.units import GPa
from mace.calculators import mace_mp

calc = mace_mp(model=MODEL, default_dtype="float64")
si = bulk("Si", cubic=True, a=5.45)
si.calc = calc
BFGS(FrechetCellFilter(si), logfile=None).run(fmax=1e-4)
a0 = si.cell.lengths()[0]
print(f"lattice constant {a0:.4f} Å (experiment 5.431)")
# %% [markdown]
# ## 1. Elastic constants
# Strain the crystal by ±1%, let the atoms relax, and read the stress.
# %%
def stress(strain):
    """Stress (GPa, Voigt order xx yy zz yz xz xy) after applying a 3 x 3 strain."""
    a = si.copy(); a.calc = calc
    a.set_cell(si.cell.array @ (np.eye(3) + strain), scale_atoms=True)
    BFGS(a, logfile=None).run(fmax=1e-3)
    return a.get_stress() / GPa

h = 0.01
xx = np.zeros((3, 3)); xx[0, 0] = h
yz = np.zeros((3, 3)); yz[1, 2] = yz[2, 1] = h / 2
s1 = (stress(xx) - stress(-xx)) / (2 * h)
s4 = (stress(yz) - stress(-yz)) / (2 * h)
for name, value, exp in (("C11", s1[0], 165.6), ("C12", s1[1], 63.9), ("C44", s4[3], 79.5)):
    print(f"{name} = {value:6.1f} GPa   (experiment {exp})")
# %% [markdown]
# ## 2. Phonons, and whether the supercell is large enough
# %%
from phonopy import Phonopy
from phonopy.structure.atoms import PhonopyAtoms
from phonopy.phonon.band_structure import get_band_qpoints_and_path_connections

points = [[[0, 0, 0], [0.5, 0, 0.5], [0.625, 0.25, 0.625]], [[0.375, 0.375, 0.75], [0, 0, 0], [0.5, 0.5, 0.5]]]
labels = ["Γ", "X", "U|K", "Γ", "L"]
for n, colour in zip(SUPERCELLS, ("tab:orange", "tab:blue", "tab:green")):
    ph = Phonopy(PhonopyAtoms(symbols=si.get_chemical_symbols(), cell=si.cell.array, scaled_positions=si.get_scaled_positions()),
                 supercell_matrix=np.eye(3, dtype=int) * n, primitive_matrix="auto")
    ph.generate_displacements(distance=0.01)
    forces = []
    for s in ph.supercells_with_displacements:
        a = Atoms(s.symbols, cell=s.cell, scaled_positions=s.scaled_positions, pbc=True)
        a.calc = calc
        forces.append(a.get_forces())
    ph.forces = forces
    ph.produce_force_constants()
    q, connections = get_band_qpoints_and_path_connections(points, npoints=41)
    ph.run_band_structure(q, path_connections=connections)
    bands = ph.get_band_structure_dict() if hasattr(ph, "get_band_structure_dict") else ph.band_structure
    x = bands["distances"] if isinstance(bands, dict) else bands.distances
    y = bands["frequencies"] if isinstance(bands, dict) else bands.frequencies
    for k, (d, f) in enumerate(zip(x, y)):
        plt.plot(d, f, color=colour, lw=1.2, label=[f"{8 * n**3} atoms"] + [None] * (f.shape[1] - 1) if k == 0 else None)
    ph.run_qpoints([[0, 0, 0]])
    top = np.max(ph.qpoints.frequencies if hasattr(ph.qpoints, "frequencies") else ph.get_qpoints_dict()["frequencies"])
    print(f"{8 * n**3:4d} atoms: optical phonon at Γ {top:.2f} THz (experiment 15.6)")
ticks = [x[0][0]] + [d[-1] for d in x]
plt.xticks(ticks, labels); plt.ylabel("frequency (THz)"); plt.ylim(bottom=min(0, plt.ylim()[0])); plt.legend(); plt.show()
# %% [markdown]
# A frequency below experiment means the model is too soft, which is the problem Day 7 describes. The [Day 7 notebook](https://colab.research.google.com/github/solusegu/mlip-course/blob/main/notebooks/day-07.ipynb) shows how fine-tuning changes the phonon at Γ.
#
# **Left for you:** fine-tuning on displaced cells only, and thermal conductivity with phono3py.
