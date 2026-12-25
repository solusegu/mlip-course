# title: Day 3 lab: write and test a descriptor
# where: Day 3
# page: day-03.html
# runtime: CPU
# pip: ase dscribe
# %% [markdown]
# ## 1. Behler–Parrinello descriptors by hand
# G² sees only distances. G⁴ also sees the angle between two neighbours.
# %%
import numpy as np
import matplotlib.pyplot as plt
from ase import Atoms
from ase.build import bulk
from ase.neighborlist import neighbor_list

RC = 5.0

def cutoff(r):
    return np.where(r < RC, 0.5 * (np.cos(np.pi * r / RC) + 1), 0.0)

def neighbours(atoms, i=0):
    """Vectors from atom i to every neighbour inside the cutoff."""
    first, vectors = neighbor_list("iD", atoms, RC)
    return vectors[first == i]

def G2(D, eta=1.0, rs=2.5):
    r = np.linalg.norm(D, axis=1)
    return np.sum(np.exp(-eta * (r - rs) ** 2) * cutoff(r))

def G4(D, eta=0.05, zeta=4, lam=1):
    r = np.linalg.norm(D, axis=1)
    total = 0.0
    for j in range(len(D)):
        for k in range(j + 1, len(D)):
            rjk = np.linalg.norm(D[j] - D[k])
            cos = D[j] @ D[k] / (r[j] * r[k])
            total += ((1 + lam * cos) ** zeta * np.exp(-eta * (r[j]**2 + r[k]**2 + rjk**2))
                      * cutoff(r[j]) * cutoff(r[k]) * cutoff(rjk))
    return 2 ** (1 - zeta) * total

atoms = bulk("Cu", cubic=True).repeat(2)
atoms.rattle(0.1, seed=1)
D = neighbours(atoms)
print(len(D), "neighbours   G2 =", G2(D), "  G4 =", G4(D))
# %% [markdown]
# ## 2. Test the symmetries
# Moving, turning or renumbering the atoms must not change the numbers. Differences should be around 10⁻¹² or smaller.
# %%
rng = np.random.default_rng(0)
Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))

turned = atoms.copy()
turned.set_cell(atoms.cell.array @ Q.T)
turned.positions = atoms.positions @ Q.T
moved = atoms.copy()
moved.positions += rng.normal(size=3)
shuffled = D[rng.permutation(len(D))]

for name, d in (("rotation", neighbours(turned)), ("translation", neighbours(moved)), ("swapped neighbours", shuffled)):
    print(f"{name:20s} change in G2 {abs(G2(d) - G2(D)):.1e}   in G4 {abs(G4(d) - G4(D)):.1e}")
# %% [markdown]
# ## 3. Two environments that G² cannot tell apart
# Four neighbours at 2.5 Å: once as a square, once as a tetrahedron. The distances are the same, the angles are not.
# %%
square = 2.5 * np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]], float)
tetra = 2.5 / np.sqrt(3) * np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float)
print("G2  square", round(G2(square), 6), "  tetrahedron", round(G2(tetra), 6))
print("G4  square", round(G4(square), 6), "  tetrahedron", round(G4(tetra), 6))
# %% [markdown]
# ## 4. SOAP for fcc, bcc and hcp
# The normalised dot product is 1 for identical environments. The three crystals below have the same volume per atom.
# %%
from dscribe.descriptors import SOAP
crystals = {"fcc": bulk("Cu", "fcc", a=3.61), "bcc": bulk("Cu", "bcc", a=2.865), "hcp": bulk("Cu", "hcp", a=2.553, c=2.553 * 1.633)}
soap = SOAP(species=["Cu"], r_cut=RC, n_max=8, l_max=6, sigma=0.15, periodic=True)
p = {}
for name, c in crystals.items():
    v = soap.create(c, centers=[0])[0]
    p[name] = v / np.linalg.norm(v)
names = list(p)
print("      " + "      ".join(names))
for a in names:
    print(a, "  ".join(f"{p[a] @ p[b]:.4f}" for b in names))
# %% [markdown]
# fcc and hcp come out most alike: an atom has the same 12 nearest neighbours in both, and only the stacking differs. Now set `sigma` to 0.3 and run the cell again. Does the ranking survive? A descriptor's settings decide what it can tell apart.
