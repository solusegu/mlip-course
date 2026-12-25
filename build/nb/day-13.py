# title: Day 13 lab: a barrier at 0 K and at temperature
# where: Day 13
# page: day-13.html
# runtime: GPU
# pip: mace-torch
# files: labs/lab_tools.py
# %% [markdown]
# ## 1. A vacancy hop in copper (climbing-image NEB)
# One atom moves into the empty site next to it. Measured migration energies are about 0.7 eV.
# %% settings
IMAGES = 5               # images between the end points
META_STEPS = 20000       # 20 ps of metadynamics
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase.build import bulk
from ase.mep import NEB
from ase.optimize import BFGS, FIRE
from mace.calculators import mace_mp, mace_off

calc = mace_mp(model="small", default_dtype="float64")
crystal = bulk("Cu", cubic=True, a=3.62).repeat(3)
d = crystal.get_distances(0, range(len(crystal)), mic=True)
neighbour = int(np.where(np.isclose(d, 3.62 / np.sqrt(2)))[0][0])

first = crystal.copy(); hole = first.positions[0].copy()
last = crystal.copy()
last.positions[neighbour] += last.get_distance(neighbour, 0, mic=True, vector=True)      # the neighbour fills the hole
del first[0]; del last[0]
for end in (first, last):
    end.calc = calc
    BFGS(end, logfile=None).run(fmax=0.02)

images = [first] + [first.copy() for _ in range(IMAGES)] + [last]
for im in images[1:-1]: im.calc = calc
neb = NEB(images, climb=True, allow_shared_calculator=True)
neb.interpolate(mic=True)
FIRE(neb, logfile=None).run(fmax=0.05, steps=200)
E = np.array([im.get_potential_energy() for im in images]); E -= E[0]
plt.plot(np.linspace(0, 1, len(E)), E, "o-"); plt.xlabel("path"); plt.ylabel("energy (eV)"); plt.show()
print(f"barrier {E.max():.3f} eV")
# %% [markdown]
# ## 2. Free energy of a rotation: metadynamics on butane
# A hop in a crystal is too rare for a short run, so this part uses a quicker event: turning butane around its central bond. Small hills of energy are dropped along the dihedral angle until the molecule crosses the barriers freely. The hills then give the free energy. The mirror image of butane has the same energy, so each hill is dropped at φ and at −φ, which halves the noise. For real work use PLUMED, which does the same with many more collective variables.
# %%
from ase import units
from ase.build import molecule
from ase.calculators.calculator import Calculator, all_changes
from ase.geometry import get_dihedrals, get_dihedrals_derivatives
from ase.md.bussi import Bussi
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution

class Metadynamics(Calculator):
    """Well-tempered metadynamics on one dihedral angle, on top of any ASE calculator."""
    implemented_properties = ["energy", "forces"]

    def __init__(self, base, chain, T, height=0.01, width=12.0, gamma=8.0):
        super().__init__()
        self.base, self.chain, self.height, self.width, self.gamma = base, chain, height, width, gamma
        self.kT, self.centres, self.heights = units.kB * T, [], []

    def angle(self, atoms):
        p = atoms.positions[self.chain]
        return p, get_dihedrals([p[1] - p[0]], [p[2] - p[1]], [p[3] - p[2]])[0]

    def bias(self, phi, n=None):
        """Bias energy (eV) and its slope (eV/degree) at one angle or many, from the first n hills (default all)."""
        x = np.subtract.outer(np.atleast_1d(phi), np.array(self.centres[:n])); x = (x + 180) % 360 - 180
        g = np.array(self.heights[:n]) * np.exp(-x**2 / (2 * self.width**2))
        return g.sum(-1), (-x / self.width**2 * g).sum(-1)

    def add_hill(self, atoms):
        _, phi = self.angle(atoms)
        h = self.height * np.exp(-self.bias(phi)[0][0] / (self.kT * (self.gamma - 1))) if self.centres else self.height
        self.centres += [phi, -phi]; self.heights += [h, h]
        return phi

    def calculate(self, atoms=None, properties=("energy",), system_changes=all_changes):
        super().calculate(atoms, properties, system_changes)
        a = atoms.copy(); a.calc = self.base
        e, f = a.get_potential_energy(), a.get_forces()
        if self.centres:
            p, phi = self.angle(atoms)
            v, dv = self.bias(phi)
            f[self.chain] -= dv[0] * get_dihedrals_derivatives([p[1] - p[0]], [p[2] - p[1]], [p[3] - p[2]])[0]
            e += v[0]
        self.results = {"energy": e, "forces": f}

    def free_energy(self, phi, n=None):
        F = -self.gamma / (self.gamma - 1) * self.bias(phi, n)[0]
        return F - F.min()

T = 300
off = mace_off(model="small", default_dtype="float32")
butane = molecule("trans-butane")
carbons = [i for i, s in enumerate(butane.get_chemical_symbols()) if s == "C"]
ends = [i for i in carbons if sum(butane.get_distance(i, j) < 1.7 for j in carbons if j != i) == 1]
mid = [i for i in carbons if i not in ends]
if butane.get_distance(ends[0], mid[0]) > 1.7: mid.reverse()
chain = [ends[0], *mid, ends[1]]

meta = Metadynamics(off, chain, T)
butane.calc = meta
MaxwellBoltzmannDistribution(butane, temperature_K=T, rng=np.random.default_rng(0))
dyn = Bussi(butane, 1.0 * units.fs, temperature_K=T, taut=50 * units.fs, rng=np.random.default_rng(1))
path = []
for k in range(META_STEPS // 40):
    dyn.run(40)
    path.append(meta.add_hill(butane))                    # one hill every 40 fs
phi = np.arange(0, 361, 5)
F = meta.free_energy(phi)
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(np.arange(len(path)) * 0.04, path, "."); ax[0].set_xlabel("time (ps)"); ax[0].set_ylabel("dihedral (degrees)")
ax[1].plot(phi, F * 23.06, label="whole run"); ax[1].plot(phi, meta.free_energy(phi, len(path)) * 23.06, "--", label="first half"); ax[1].legend(); ax[1].set_xlabel("dihedral (degrees)"); ax[1].set_ylabel("free energy (kcal/mol)")
plt.tight_layout(); plt.show()
# %% [markdown]
# ## 3. Compare with the barrier at 0 K
# %%
from ase.constraints import FixInternals
def relaxed(angle):
    a = molecule("trans-butane"); a.calc = mace_off(model="small", default_dtype="float64")
    group = [chain[3]] + [i for i, s in enumerate(a.get_chemical_symbols()) if s == "H" and a.get_distance(chain[3], i) < 1.25]
    a.set_dihedral(*chain, angle, indices=group)
    a.set_constraint(FixInternals(dihedrals_deg=[[angle, chain]]))
    BFGS(a, logfile=None).run(fmax=0.01, steps=200)
    return a.get_potential_energy()

dE = (relaxed(120) - relaxed(180)) * 23.06
def barrier(F):
    return (F[(phi >= 95) & (phi <= 145)].max() - F[(phi >= 150) & (phi <= 210)].min()) * 23.06
print(f"anti to gauche: ΔE‡ = {dE:.2f} kcal/mol at 0 K, ΔF‡ = {barrier(F):.2f} kcal/mol at {T} K ({barrier(meta.free_energy(phi, len(path))):.2f} from the first half of the run)")
# %% [markdown]
# If the first half and the whole run disagree by more than the difference you want to measure, run longer.
#
# **Left for you:** check one NEB against DFT, and plot the committee spread of your Day 8 models along the path.
