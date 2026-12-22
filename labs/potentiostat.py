"""Bonus unit B1: the loop that turns a fixed-charge calculation into a fixed-potential one.

`slab_potential` stands in for a DFT run: given the excess electrons on the slab it returns the electrode
potential, here from the Gouy-Chapman-Stern model of a metal in 0.1 M electrolyte. Practise with it, then
replace it with a function that runs your DFT code and reads the potential from the work function.

Run: python3 labs/potentiostat.py      (a second; writes compute/potentiostat.json for the figures)
"""
import json, os
import numpy as np

E, KT, EPS0, NA = 1.602176634e-19, 0.02585, 8.8541878128e-12, 6.02214076e23
AREA = 50.9            # Angstrom^2, a 3x3 Cu(111) cell
C_STERN = 25e-2        # F/m^2 = 25 uF/cm^2
CONC, EPSR = 0.1, 78.4  # mol/L, water
U_PZC = 0.0            # potential of zero charge, V


def slab_potential(n):
    """Electrode potential (V) of a slab with n excess electrons. One call = one converged DFT run."""
    sigma = -n * E / (AREA * 1e-20)                                        # C/m^2; extra electrons make it negative
    s0 = np.sqrt(8 * EPSR * EPS0 * KT * E * CONC * 1000 * NA)
    return U_PZC + sigma / C_STERN + 2 * KT * np.arcsinh(sigma / s0)


def fix_potential(target, n=0.0, capacitance=1.0, tol=0.005, max_iter=20, run=slab_potential, update=True):
    """Change the electron number until the slab sits at `target`. Returns n and the history of (n, U).

    capacitance: first guess in e/V. With update=True it is corrected from the last two runs (secant method).
    """
    hist = [(n, run(n))]
    for _ in range(max_iter):
        if abs(hist[-1][1] - target) < tol: break
        n = hist[-1][0] + capacitance * (hist[-1][1] - target)             # potential too high -> add electrons
        hist.append((n, run(n)))
        (n0, u0), (n1, u1) = hist[-2:]
        if update and abs(u1 - u0) > 1e-9: capacitance = -(n1 - n0) / (u1 - u0)
    return n, hist


def grand_potential(energy, potential, n):
    """Omega = E + e U n: the energy to compare, and to train on, at a fixed potential."""
    return energy + potential * n


def fixed_charge_error(q, area=AREA, c_uF=20.0):
    """Capacitor estimate for a step that moves q electrons: potential drift (V) and energy error (eV)."""
    c = c_uF * 1e-6 * area * 1e-16 / E                                     # e/V
    return q / c, q * q / (2 * c)


if __name__ == '__main__':
    target = -1.0
    n, h1 = fix_potential(target); _, h2 = fix_potential(target, update=False)
    print(f'target {target} V reached with {n:.3f} excess electrons'); print(' run  electrons  potential (V)')
    for k, (a, b) in enumerate(h1): print(f'{k:4d} {a:10.4f} {b:12.4f}')
    print(f'secant: {len(h1)} runs; fixed guess of 1 e/V: {len(h2)} runs')
    for name, a in (('3x3', 50.9), ('4x4', 90.5), ('6x6', 203.7), ('8x8', 362.1)): print(name, 'drift %.2f V, error %.2f eV' % fixed_charge_error(0.6, a))
    ns = np.linspace(-0.3, 1.1, 71); here = os.path.dirname(os.path.abspath(__file__))
    json.dump({'target': target, 'n': ns.round(4).tolist(), 'U': [round(float(slab_potential(x)), 4) for x in ns], 'secant': [[round(float(a), 5), round(float(b), 5)] for a, b in h1],
               'fixed': [[round(float(a), 5), round(float(b), 5)] for a, b in h2]}, open(os.path.join(here, '..', 'compute', 'potentiostat.json'), 'w'))
