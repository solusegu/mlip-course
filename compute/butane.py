import warnings, json; warnings.filterwarnings('ignore')
import numpy as np
from ase.build import molecule
from ase.constraints import FixInternals
from ase.optimize import BFGS
from mace.calculators import mace_off, mace_mp
b0 = molecule('trans-butane')
C = [i for i, s in enumerate(b0.get_chemical_symbols()) if s == 'C']
# order carbons along the chain
P = b0.positions[C]; ends = [C[k] for k in np.argsort(P[:, 0])] if np.ptp(P[:, 0]) > np.ptp(P[:, 1]) else [C[k] for k in np.argsort(P[:, 1])]
chain = ends
print('chain', chain, 'start dihedral', round(b0.get_dihedral(*chain), 1))
out = {}
for name, calc in (('MACE-OFF23 small', mace_off(model='small', device='cpu', default_dtype='float64')),
                   ('MACE-MP-0 medium', mace_mp(model='medium', device='cpu', default_dtype='float64'))):
    a = b0.copy(); a.calc = calc; BFGS(a, logfile=None).run(fmax=0.002, steps=500)
    c4 = chain[3]
    grp = [c4] + [i for i, sy in enumerate(a.get_chemical_symbols()) if sy == 'H' and a.get_distance(c4, i) < 1.25]
    res = []
    for phi in range(180, -1, -15):
        a.set_constraint()
        a.set_dihedral(*chain, phi, indices=grp)
        a.set_constraint(FixInternals(dihedrals_deg=[[a.get_dihedral(*chain), chain]]))
        BFGS(a, logfile=None).run(fmax=0.002, steps=800)
        res.append((phi, round(float(a.get_dihedral(*chain)), 1), float(a.get_potential_energy())))
    res = res[::-1]
    Emin = min(r[2] for r in res)
    kcal = 23.0605
    out[name] = [dict(phi=r[0], phi_actual=r[1], dE_kcal=round((r[2] - Emin) * kcal, 3)) for r in res]
    print(name, [(r['phi'], r['dE_kcal']) for r in out[name]])
json.dump(out, open('butane.json', 'w'))
