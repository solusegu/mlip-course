import warnings, json, time; warnings.filterwarnings('ignore')
import numpy as np
from ase.build import bulk, fcc111, add_adsorbate, molecule
from ase.eos import EquationOfState
from ase.optimize import BFGS
from ase.constraints import FixAtoms
from ase.units import kJ
from ase.phonons import Phonons
from mace.calculators import mace_mp
calc = mace_mp(model='medium', device='cpu', default_dtype='float64')
out = {}
t0 = time.time()
import os
if os.path.exists('props_part1.json'):
    out.update(json.load(open('props_part1.json'))); a0 = out['cu_eos']['a0']
else:
  pass
# 1. Cu equation of state
a_vals = 3.615 * np.linspace(0.94, 1.06, 13)
vols, ens = [], []
for a in a_vals:
    at = bulk('Cu', 'fcc', a=a, cubic=True); at.calc = calc
    vols.append(at.get_volume()); ens.append(at.get_potential_energy())
eos = EquationOfState(vols, ens, eos='birchmurnaghan'); v0, e0, B = eos.fit()
a0 = (v0) ** (1/3)
out['cu_eos'] = dict(a=[round(float(x),4) for x in a_vals], E_per_atom=[round(float(e/4),5) for e in ens],
                     V_per_atom=[round(float(v/4),4) for v in vols], a0=round(float(a0),4), B_GPa=round(float(B / kJ * 1e24),1), E0_per_atom=round(float(e0/4),4))
print('EOS', out['cu_eos']['a0'], out['cu_eos']['B_GPa'], round(time.time()-t0,1)); t0=time.time()
# 2. Cu vacancy formation energy (108-atom cell, positions relaxed, cell fixed)
sc = bulk('Cu', 'fcc', a=a0, cubic=True).repeat(3); sc.calc = calc
Ebulk = sc.get_potential_energy(); N = len(sc)
vac = sc.copy(); del vac[0]; vac.calc = calc
BFGS(vac, logfile=None).run(fmax=0.005, steps=300)
Ev = vac.get_potential_energy() - (N-1)/N * Ebulk
out['cu_vac'] = dict(N=N, Ev_eV=round(float(Ev),3))
print('VAC', out['cu_vac'], round(time.time()-t0,1)); t0=time.time()
json.dump({k:out[k] for k in ('cu_eos','cu_vac')}, open('props_part1.json','w'))
# 3. CO on Cu(111): top vs fcc hollow
co = molecule('CO'); co.center(vacuum=8); co.pbc=True; co.calc = calc
BFGS(co, logfile=None).run(fmax=0.005); Eco = co.get_potential_energy(); dco = co.get_distance(0,1)
def slab0():
    s = fcc111('Cu', size=(3,3,4), a=a0, vacuum=10.0)
    z = s.positions[:,2]; s.set_constraint(FixAtoms(mask=z < z.min()+2.5)); return s
s = slab0(); s.info = {}; s.calc = calc; BFGS(s, logfile=None).run(fmax=0.01, steps=300); Eslab = s.get_potential_energy()
res = {}
for site, h in (('ontop',1.85),('fcc',1.35),('hcp',1.35),('bridge',1.5)):
    a = slab0(); add_adsorbate(a, 'C', h, site); add_adsorbate(a, 'O', h+1.15, site); a.info = {}; a.calc = calc
    BFGS(a, logfile=None).run(fmax=0.01, steps=400)
    E = a.get_potential_energy() - Eslab - Eco
    C = [i for i,x in enumerate(a.get_chemical_symbols()) if x=='C'][0]
    res[site] = dict(Eads_eV=round(float(E),3), d_CO=round(float(a.get_distance(C,C+1)),3))
out['co_cu111'] = dict(sites=res, d_CO_gas=round(float(dco),3))
print('CO', res, round(time.time()-t0,1)); t0=time.time()
json.dump({k:out[k] for k in ('cu_eos','cu_vac','co_cu111')}, open('props_part2.json','w'))
# 4. Si phonons

si = bulk('Si', 'diamond', a=5.43); si.calc = calc
from ase.filters import FrechetCellFilter
BFGS(FrechetCellFilter(si), logfile=None).run(fmax=0.001)
aSi = float(si.cell.cellpar()[0] * np.sqrt(2))
ph = Phonons(si, calc, supercell=(5,5,5), delta=0.03, name='ph_si')
ph.run(); ph.read(acoustic=True); ph.clean()
path = si.cell.bandpath('GXWKGL', npoints=120)
bs = ph.get_band_structure(path)
THz = 241.79893  # 1 eV = 241.79893 THz
freqs = np.asarray(bs.energies)[0] * THz
x, X, labels = path.get_linear_kpoint_axis()
G = np.asarray(ph.band_structure(np.array([[0.,0.,0.]])))[0] * THz
out['si_ph'] = dict(a=round(aSi,4), x=[round(float(v),4) for v in x], X=[round(float(v),4) for v in X], labels=list(labels),
                    bands=[[round(float(f),3) for f in col] for col in freqs.T], gamma_THz=[round(float(f),3) for f in G])
print('SI', round(aSi,4), out['si_ph']['gamma_THz'], round(time.time()-t0,1))
json.dump(out, open('props.json','w'))
