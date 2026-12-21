import warnings, json, time; warnings.filterwarnings('ignore')
import numpy as np
from ase.build import bulk
from ase.optimize import BFGS
from ase.phonons import Phonons
from mace.calculators import mace_mp
calc = mace_mp(model='medium', device='cpu', default_dtype='float64')
out = json.load(open('props_part2.json')) if __import__('os').path.exists('props_part2.json') else {}
t0=time.time()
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
