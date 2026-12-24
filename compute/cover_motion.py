"""The water simulation behind the moving homepage cover.

Carries on from the snapshot in compute/cover_water.json with the same classical model (compute/cover_water.py), at constant
energy: 125 flexible TIP3P-like molecules, 0.5 fs steps, 6.4 ps. The snapshot is an equilibrium one, so fresh 300 K velocities
give a valid start. It is a classical model, not an MLIP. Positions are averaged over about 0.1 ps (this removes the fast O-H
vibration), kept every 50 fs from 0.1 to 5 ps, taken relative to the central oxygen and turned to the cover's view. They are
stored as whole steps of 0.02 angstrom: the first frame, then the change from frame to frame.

Writes compute/cover_motion.json, which build/pages.py puts into assets/cover-motion.js with build/cover-motion.js.
Run: python3 compute/cover_motion.py      (about 2 min; only when the motion changes)
"""
import base64, json, os
import numpy as np
from scipy.special import erfc
HERE = os.path.dirname(os.path.abspath(__file__)); d = json.load(open(f'{HERE}/cover_water.json'))
p = np.array(d['pos']); L = d['box']; N = len(p); C = d['centre']; V = np.array(d['view']); rng = np.random.default_rng(2)
r0 = .9572; h0 = 2 * r0 * np.sin(np.radians(104.52 / 2)); ke = 14.399645; qs = np.array([-.834, .417, .417]); QQ = ke * np.outer(qs, qs)
eps = .1521 * .0433641; sig = 3.1507; rc = L / 2 - .05; al = .2; kc = .0433641; m = np.array([15.999, 1.008, 1.008])[None, :, None]; ACC = .00964853; kB = 8.617333e-5
iu, ju = np.triu_indices(N, 1); vs = lambda r: erfc(al * r) / r; fs = lambda r: erfc(al * r) / r**2 + 2 * al / np.sqrt(np.pi) * np.exp(-(al * r)**2) / r; frc = fs(rc)


def force(p):
    """Forces (eV/A) and potential energy: damped shifted-force charges, Lennard-Jones between oxygens, harmonic bonds."""
    d = p[iu, 0] - p[ju, 0]; sh = L * np.round(d / L); keep = ((d - sh)**2).sum(1) < (rc + 1.2)**2; i = iu[keep]; j = ju[keep]; sh = sh[keep]
    D = p[i][:, :, None] - p[j][:, None, :] - sh[:, None, None]; r = np.sqrt((D**2).sum(-1)); q = r < rc
    f = np.where(q, QQ * (fs(r) - frc), 0) / r; E = np.where(q, QQ * (vs(r) - vs(rc) + frc * (r - rc)), 0).sum()
    ro = r[:, 0, 0]; s6 = (sig / ro)**6; f[:, 0, 0] += np.where(ro < rc, 24 * eps * (2 * s6 * s6 - s6) / ro**2, 0); E += np.where(ro < rc, 4 * eps * (s6 * s6 - s6), 0).sum()
    f = f[..., None] * D; F = np.zeros_like(p); np.add.at(F, i, f.sum(2)); np.add.at(F, j, -f.sum(1))
    for x, y, k, l in ((0, 1, 900 * kc, r0), (0, 2, 900 * kc, r0), (1, 2, 140 * kc, h0)):
        b = p[:, x] - p[:, y]; R = np.linalg.norm(b, axis=1)[:, None]; g = -k * (R - l) * b / R; F[:, x] += g; F[:, y] -= g; E += .5 * k * ((R - l)**2).sum()
    return F, E


v = rng.normal(size=p.shape) * np.sqrt(kB * 300 * ACC / m); v -= (m * v).sum((0, 1)) / (m.sum() * N)
dt = .5; F, E = force(p); X = [p.copy()]; EE = []; T = []
for s in range(1, 12801):
    v += .5 * dt * F / m * ACC; p = p + dt * v; F, E = force(p); v += .5 * dt * F / m * ACC
    if s % 20 == 0:
        k = .5 * (m * v * v).sum() / ACC; X.append(p.copy()); EE.append(E + k); T.append(2 * k / (9 * N * kB))
print(f'T {np.mean(T):.0f} K, energy drift {np.polyfit(np.arange(len(EE)) * .01, EE, 1)[0] / N * 1000:.2f} meV per molecule per ps')

w = 8; h = np.hanning(2 * w + 3)[1:-1]; h /= h.sum(); G = .02
X = np.apply_along_axis(lambda a: np.convolve(a, h, 'valid'), 0, np.array(X, dtype='f4').astype(float))[10 - w:500 - w + 1:5]
X = (X - L * np.round((X[0, :, 0] - X[0, C, 0]) / L)[None, :, None] - X[:, C:C + 1, :1]) @ V.T
Q = np.round(X / G).astype(int).reshape(len(X), -1); D = np.diff(Q, axis=0); assert abs(D).max() < 128
b = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode()
json.dump({'about': 'Water trajectory for the moving homepage cover (compute/cover_motion.py)', 'n': N, 'frames': len(X), 'box': L, 'centre': C,
           'view': np.round(V, 5).tolist(), 'g': G, 'first': b(Q[0], '<i2'), 'steps': b(D, 'i1')}, open(f'{HERE}/cover_motion.json', 'w'))
print(f'{len(X)} frames, {os.path.getsize(f"{HERE}/cover_motion.json") // 1024} KB')
