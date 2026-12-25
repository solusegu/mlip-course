# title: Day 4 lab: build a graph and test equivariance
# where: Day 4
# page: day-04.html
# runtime: CPU
# pip: ase
# %% [markdown]
# ## 1. The neighbour list
# A one-atom cell has no other atoms, so every edge goes to an image of the atom itself. For copper and a 5 Å cutoff there are 42.
# %%
import itertools
import numpy as np
from ase.build import bulk
from ase.neighborlist import neighbor_list

RC = 5.0
one = bulk("Cu", "fcc", a=3.615)
i, j, S = neighbor_list("ijS", one, RC)
print(len(one), "atom,", len(i), "edges, all to images:", bool((abs(S).sum(1) > 0).all()))
# %% [markdown]
# ## 2. The same graph by hand
# This is `build_graph` from the first worked module of Day 4. Change `atoms` to a structure of your own.
# %% settings
atoms = bulk("NaCl", "rocksalt", a=5.64, cubic=True)
atoms.rattle(0.05, seed=0)
atoms.wrap()
# %%
def build_graph(pos, cell, pbc, rc):
    pos, cell, pbc = np.asarray(pos, float), np.asarray(cell, float), np.asarray(pbc, bool)
    d = 1.0 / np.linalg.norm(np.linalg.inv(cell).T, axis=1)          # spacing of the lattice planes
    n = np.where(pbc, np.ceil(rc / d), 0).astype(int)                # images needed along each axis
    src, dst, shifts = [], [], []
    for S in itertools.product(*(range(-k, k + 1) for k in n)):
        S = np.array(S)
        D = pos[None] + S @ cell - pos[:, None]                      # vectors from i to j
        mask = np.linalg.norm(D, axis=-1) < rc
        if not S.any():
            np.fill_diagonal(mask, False)                            # no edge from an atom to itself
        a, b = np.nonzero(mask)
        src += list(a); dst += list(b); shifts += [S] * len(a)
    return np.array(src), np.array(dst), np.array(shifts).reshape(-1, 3)

mine = build_graph(atoms.positions, atoms.cell.array, atoms.pbc, RC)
ase_ = neighbor_list("ijS", atoms, RC)
as_set = lambda g: {(int(a), int(b), *map(int, s)) for a, b, s in zip(*g)}
print(len(as_set(mine)), "edges by hand,", len(as_set(ase_)), "from ASE, identical:", as_set(mine) == as_set(ase_))
# %% [markdown]
# ## 3. A toy equivariant network
# Each atom carries plain numbers (`hs`) and vectors (`hv`). The four messages below are the ones from the second worked module. The weights are random, because symmetry has to hold before any training.
# %%
C, LAYERS = 8, 2
rng = np.random.default_rng(0)
silu = lambda x: x / (1 + np.exp(-x))
sigmoid = lambda x: 1 / (1 + np.exp(-x))
W = [dict(radial=rng.normal(size=(4, 6, C)), Wu=rng.normal(size=(C, C)), Wg=rng.normal(size=(C, C))) for _ in range(LAYERS)]
embed = {z: rng.normal(size=C) for z in range(1, 95)}
W_out = rng.normal(size=C)

def network(atoms):
    i, j, S = neighbor_list("ijS", atoms, RC)
    r = atoms.positions[j] - atoms.positions[i] + S @ atoms.cell.array
    d = np.linalg.norm(r, axis=1); u = r / d[:, None]
    envelope = 0.5 * (np.cos(np.pi * d / RC) + 1)
    basis = np.sin(np.arange(1, 7) * np.pi * d[:, None] / RC) / d[:, None] * envelope[:, None]
    hs = np.array([embed[z] for z in atoms.numbers]); hv = np.zeros((len(atoms), C, 3))
    degree = len(i) / len(atoms)
    for w in W:
        R1, R2, R3, R4 = (basis @ w["radial"][k] for k in range(4))
        m_s = R1 * hs[j] + R2 * np.einsum("ecx,ex->ec", hv[j], u)             # to numbers
        m_v = np.einsum("ec,ex->ecx", R3 * hs[j], u) + R4[:, :, None] * hv[j]  # to vectors
        ms, mv = np.zeros_like(hs), np.zeros_like(hv)
        np.add.at(ms, i, m_s / degree); np.add.at(mv, i, m_v / degree)
        hs = hs + silu(ms @ w["Wu"])
        hv = hv + mv * sigmoid(ms @ w["Wg"])[:, :, None]
    return float((silu(hs) @ W_out).sum()), hv

Q, _ = np.linalg.qr(np.random.default_rng(3).normal(size=(3, 3)))
turned = atoms.copy()
turned.set_cell(atoms.cell.array @ Q.T)
turned.positions = atoms.positions @ Q.T

E0, v0 = network(atoms)
E1, v1 = network(turned)
print("energy change after rotation  ", abs(E1 - E0))
print("vectors rotate with the atoms  ", np.abs(v1 - v0 @ Q.T).max())
# %% [markdown]
# Both numbers should be about 10⁻¹² or smaller. Now break it: replace `sigmoid(...)[:, :, None]` by `sigmoid(...)[:, :, None] + np.array([0.1, 0, 0])` and run the cell again. The energy stops being invariant.
#
# ## 4. How far does information travel?
# With T layers, an atom sees everything it can reach in T hops.
# %%
i, j, S = neighbor_list("ijS", one, RC)
reached = {(0, 0, 0)}; edge = {(0, 0, 0)}
for hop in (1, 2, 3):
    edge = {tuple(int(v) for v in np.array(a) + s) for a in edge for s in S} - reached
    reached |= edge
    print(f"T = {hop}: {len(reached) - 1:5d} atoms within reach, up to {hop * RC:.0f} Å away")
