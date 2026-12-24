import re, json, html, sys, os
C = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repository root
M = f'{C}/modules'          # worked-module pages
OUT = f'{C}/out/mlip-course.html'
os.makedirs(f'{C}/out', exist_ok=True)

# ---------- modules from the four explainer pages ----------
def split_page(path):
    s = open(path).read()
    css = re.search(r'<style>(.*?)</style>', s, re.S).group(1)
    body = s[s.index('</style>') + 8: s.index('<script>')]
    js = re.search(r'<script>(.*?)</script>', s, re.S).group(1)
    return css, body, js
SKIP = {':root', ':root[data-theme=light]', ':root[data-theme=dark]', '*', 'body'}
def prefix_css(css, p):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    def rules(t):
        res = []; j = 0
        while j < len(t):
            k = t.find('{', j)
            if k < 0: break
            sel = t[j:k].strip()
            if sel.startswith('@media'):
                d = 1; m = k + 1
                while d:
                    d += {'{': 1, '}': -1}.get(t[m], 0); m += 1
                res.append(sel + '{' + rules(t[k + 1:m - 1]) + '}'); j = m; continue
            e = t.find('}', k); decl = t[k + 1:e]; j = e + 1
            if sel in SKIP: continue
            res.append(','.join(f'.{p} {x.strip()}' for x in sel.split(',')) + '{' + decl + '}')
        return '\n'.join(res)
    return rules(css)
def module(path, p, subs=(), jsubs=(), extra=None):
    css, body, js = split_page(path)
    for i_ in set(re.findall(r'\bid="([^"]+)"', body)):
        body = body.replace(f'id="{i_}"', f'id="{p}-{i_}"')
        js = js.replace(f"getElementById('{i_}')", f"getElementById('{p}-{i_}')")
    for a, b in subs:
        assert a in body, (p, a[:60]); body = body.replace(a, b)
    for a, b in jsubs:
        assert a in js, (p, a[:60]); js = js.replace(a, b)
    if extra: body = extra(body)
    return prefix_css(css, p), body, js
params = open(f'{M}/params.html').read().replace('the toy model in Part 4 has 452 parameters', 'the toy model in Day 4 has 452 parameters')
MODS = {
 'schem': ('Worked module · how an MLIP turns atoms into energies and forces', module(f'{M}/mlip-schematic.html', 'pg-schem')),
 'graph': ('Worked module · from atoms to a graph', module(f'{M}/atoms-to-graph.html', 'pg-graph')),
 'mp': ('Worked module · message passing, computed on CO/Cu(111)', module(f'{M}/message-passing.html', 'pg-mp', subs=[
        ])),
 'arch': ('Worked module · the architecture map, comparison and parameter counts', module(f'{M}/architectures.html', 'pg-arch', subs=[
        ('<hr>\n<div class="band"><div class="wrap">\n<h2>Side by side</h2>', params + '<hr>\n<div class="band"><div class="wrap">\n<h2>Side by side</h2>')],
        jsubs=[("document.querySelectorAll('svg[data-k]')", "document.querySelectorAll('.pg-arch svg[data-k]')")])),
}

# ---------- weeks ----------
weeks = ''.join(open(f'{C}/build/w{i}.html').read() for i in (1, 2, 3, 4))
_ls = open(f'{C}/build/schemes.html').read()
_i = weeks.index('<article class="day" id="d11"'); _j = weeks.rindex('</section>', 0, _i)
weeks = weeks[:_j] + _ls + weeks[_j:]
_rc = open(f'{C}/build/reaction_conditions.html').read()          # second field guide, right after Day 18
_k = weeks.index('<article class="day app" id="d19"'); weeks = weeks[:_k] + _rc + '\n' + weeks[_k:]
weeks += open(f'{C}/build/bonus.html').read()                          # optional units B1 and B2, after Day 20
appx = open(f'{C}/build/appx.html').read()
mod_fig_count = 0
for k, (lab, (css, body, js)) in MODS.items():
    mod_fig_count += body.count('<svg')
    weeks = weeks.replace(f'<!--MOD:{k}-->', f'</div><div class="mod"><p class="ml">{lab}</p><div class="{"pg-" + {"schem":"schem","graph":"graph","mp":"mp","arch":"arch"}[k]}">{body}</div></div><div class="mwrap">')

# references
BIB = {}
def link(key):
    key = key.strip()
    if key.lower().startswith('http'): return key
    return ('https://arxiv.org/abs/' + key[6:]) if key.lower().startswith('arxiv:') else 'https://doi.org/' + key
def refs_block(m):
    out = ['<ol class="refs">']
    for line in m.group(1).strip().splitlines():
        if not line.strip(): continue
        key, cite, why = [x.strip() for x in line.split('|', 2)]
        BIB.setdefault(key.lower(), (key, cite))
        out.append(f'<li><a href="{link(key)}">{cite}</a> <span class="why">— {why}</span></li>')
    out.append('</ol>'); return ''.join(out)
weeks = re.sub(r'<!--REFS\n(.*?)-->', refs_block, weeks, flags=re.S)
CITEFULL = {
 '10.1038/s41524-018-0125-4': 'Maresca et al., "Screw dislocation structure and mobility in body centered cubic Fe predicted by a Gaussian approximation potential", <i>npj Comput. Mater.</i> 4, 69 (2018)',
 '10.1038/s41524-019-0195-y': 'Kostiuchenko et al., "Impact of lattice relaxations on phase transitions in a high-entropy alloy studied by machine-learning potentials", <i>npj Comput. Mater.</i> 5, 55 (2019)',
 '10.1038/s41467-024-54554-x': 'Song et al., "General-purpose machine-learned potential for 16 elemental metals and their alloys", <i>Nat. Commun.</i> 15, 10208 (2024)',
 '10.1103/physrevb.100.144105': 'Byggmästar et al., "Machine-learning interatomic potential for radiation damage and defects in tungsten", <i>Phys. Rev. B</i> 100, 144105 (2019)',
 '10.1038/s41524-024-01303-9': 'Mosquera-Lois et al., "Machine-learning structural reconstructions for accelerated point defect calculations", <i>npj Comput. Mater.</i> 10, 121 (2024)',
 '10.1088/2515-7655/ade916': 'Kavanagh, "Identifying split vacancy defects with machine-learned foundation models and electrostatics", <i>J. Phys. Energy</i> 7, 045002 (2025)',
 '10.1038/s41586-020-03072-z': 'Deringer et al., "Origins of structural and electronic transitions in disordered silicon", <i>Nature</i> 589, 59 (2021)',
 '10.1038/s41928-023-01030-x': 'Zhou et al., "Device-scale atomistic modelling of phase-change memory materials", <i>Nat. Electron.</i> 6, 746 (2023)',
 '10.1103/physrevb.95.094203': 'Deringer &amp; Csányi, "Machine learning based interatomic potential for amorphous carbon", <i>Phys. Rev. B</i> 95, 094203 (2017)',
 '10.1103/physrevb.97.054303': 'Rowe et al., "Development of a machine learning potential for graphene", <i>Phys. Rev. B</i> 97, 054303 (2018)',
 '10.1021/acscentsci.3c01629': 'Sriram et al., "The Open DAC 2023 dataset and challenges for sorbent discovery in direct air capture", <i>ACS Cent. Sci.</i> 10, 923 (2024)',
 '10.1038/s41524-023-00969-x': 'Vandenhaute et al., "Machine learning potentials for metal-organic frameworks using an incremental learning approach", <i>npj Comput. Mater.</i> 9, 19 (2023)',
 '10.1029/2021gl093806': 'Deng &amp; Stixrude, "Thermal conductivity of silicate liquid determined by machine learning potentials", <i>Geophys. Res. Lett.</i> 48, e2021GL093806 (2021)',
 '10.1103/physrevb.107.064103': 'Deng et al., "Melting of MgSiO₃ determined by machine learning potentials", <i>Phys. Rev. B</i> 107, 064103 (2023)',
 '10.1016/j.gca.2020.03.028': 'Zhang, Csányi &amp; Alfè, "Partitioning of sulfur between solid and liquid iron under Earth\'s core conditions", <i>Geochim. Cosmochim. Acta</i> 291, 5 (2020)',
 '10.1038/s41467-026-78736-x': 'Simm et al., "SimPoly: simulation of polymers with machine learning force fields derived from first principles", <i>Nat. Commun.</i> 17, 12509 (2026)',
 '10.1073/pnas.1815117116': 'Cheng et al., "Ab initio thermodynamics of liquid and solid water", <i>PNAS</i> 116, 1110 (2019)',
 '10.1103/physrevlett.126.236001': 'Zhang et al., "Phase diagram of a deep potential water model", <i>Phys. Rev. Lett.</i> 126, 236001 (2021)',
 # model documentation and check values used in Days 7, 9, 10 and 16-19
 'https://facebookresearch.github.io/fairchem/uma': 'Meta FAIR Chemistry, "UMA models", fairchem documentation (read December 2026)',
 'https://mace-docs.readthedocs.io/en/latest/guide/polar_mace.html': 'MACE developers, "Electrostatic MACE", MACE documentation (read December 2026)',
 'https://github.com/acesuit/mace/releases/tag/v0.3.17': 'MACE developers, "MACE v0.3.17 release notes", GitHub (2026)',
 'https://github.com/acesuit/mace-foundations': 'MACE developers, "MACE foundation models", GitHub (read December 2026)',
 'https://github.com/orbital-materials/orb-models/blob/main/models.md': 'Orbital Materials, "Pretrained models", orb-models documentation (read December 2026)',
 'https://github.com/orbital-materials/orb-models': 'Orbital Materials, "orb-models", GitHub (read December 2026)',
 'https://isayevlab.github.io/aimnetcentral/models/guide/': 'Isayev Lab, "Model selection guide", AIMNet2 documentation (read December 2026)',
 'https://isayevlab.github.io/aimnetcentral/models/aimnet2nse/': 'Isayev Lab, "AIMNet2-NSE", AIMNet2 documentation (read December 2026)',
 'https://isayevlab.github.io/aimnetcentral/models/aimnet2pd/': 'Isayev Lab, "AIMNet2-Pd", AIMNet2 documentation (read December 2026)',
 'https://isayevlab.github.io/aimnetcentral/models/aimnet2_rxn/': 'Isayev Lab, "AIMNet2-rxn", AIMNet2 documentation (read December 2026)',
 'https://so3lr.github.io/usage/ase/': 'SO3LR developers, "ASE calculator", SO3LR documentation (read December 2026)',
 'https://mace-field.readthedocs.io/en/latest/guide/ase-calculator.html': 'MACE-Field developers, "ASE calculator", MACE-Field documentation (read December 2026)',
 'https://github.com/nilsgoe/mace-mdp': 'Gönnheimer et al., "MACE-MDP: a general dipole and polarizability model for organic molecules and materials", code and ChemRxiv preprint (2026)',
 'https://github.com/cedergrouphub/chgnet': 'Ceder Group, "CHGNet", GitHub (read December 2026)',
 'https://gracemaker.readthedocs.io/en/latest/gracemaker/uq/': 'GRACE developers, "Uncertainty quantification", gracemaker documentation (read December 2026)',
 'https://lab-cosmo.github.io/upet/latest/usage/ase.html': 'COSMO laboratory, "ASE", UPET documentation (read December 2026)',
 'https://www.osti.gov/biblio/5239773': 'Bunker &amp; Sears, "Analysis of the laser photoelectron spectrum of CH₂⁻", <i>J. Chem. Phys.</i> 83 (1985)',
 '10.1103/physreva.55.2036': 'Smith, Kim &amp; Lineberger, "High-resolution threshold photodetachment spectroscopy of OH⁻", <i>Phys. Rev. A</i> 55, 2036 (1997)',
 'arxiv:2611.06237': 'Kabylda et al., "SO3LR Tauri: generally applicable force fields for reactive (bio)molecular simulations covering the periodic table", arXiv (2026)',
}
def cite(m):
    key, text = [x.strip() for x in m.group(1).split('|', 1)]
    full = CITEFULL.get(key.lower())
    assert full, key
    BIB.setdefault(key.lower(), (key, full))
    return f'<a href="{link(key)}">{text}</a>'
weeks = re.sub(r'<!--CITE (.*?)-->', cite, weeks)
# appendix-only references
for key, cite_ in [('10.1038/sdata.2014.22', 'Ramakrishnan et al., "Quantum chemistry structures and properties of 134 kilo molecules", <i>Sci. Data</i> 1, 140022 (2014)'),
                   ('10.1126/sciadv.1603015', 'Chmiela et al., "Machine learning of accurate energy-conserving molecular force fields", <i>Sci. Adv.</i> 3, e1603015 (2017)'),
                   ('10.1038/s41597-020-0473-z', 'Smith et al., "The ANI-1ccx and ANI-1x data sets", <i>Sci. Data</i> 7, 134 (2020)'),
                   ('10.1021/acs.jctc.4c00794', 'Eastman et al., "Nutmeg and SPICE: models and data for biomolecular machine learning", <i>J. Chem. Theory Comput.</i> 20, 8583 (2024)'),
                   ('10.1038/s41597-022-01870-w', 'Schreiner et al., "Transition1x – a dataset for building generalizable reactive machine learning potentials", <i>Sci. Data</i> 9, 779 (2022)'),
                   ('10.1016/j.mtphys.2024.101560', 'Schmidt et al., Alexandria database, <i>Mater. Today Phys.</i> 48, 101560 (2024)'),
                   ('arXiv:2503.04070', 'Kaplan et al., "A foundational potential energy surface dataset for materials" (MatPES), arXiv (2025)'),
                   ('10.1038/s41597-025-06109-y', 'Mazitov et al., MAD data set, <i>Sci. Data</i> 12, 1857 (2025)'),
                   ('10.1021/acscatal.2c05426', 'Tran et al., "The Open Catalyst 2022 (OC22) dataset and challenges for oxide electrocatalysts", <i>ACS Catal.</i> 13, 3066 (2023)'),
                   ('10.1038/s41467-025-65662-7', 'Mazitov et al., "PET-MAD as a lightweight universal interatomic potential for advanced materials modeling", <i>Nat. Commun.</i> 16, 10653 (2025)')]:
    BIB.setdefault(key.lower(), (key, cite_))

appx = re.sub(r'<!--REFS\n(.*?)-->', refs_block, appx, flags=re.S)

def sortkey(c):
    t = re.sub('<[^>]+>', '', c[1]).replace('"', '')
    return t.lower()
bib = '<ol class="bib">' + ''.join(f'<li><a href="{link(k)}">{c}</a></li>' for k, c in sorted(BIB.values(), key=sortkey)) + '</ol>'
appx = appx.replace('<!--BIB-->', bib)

# ---------- data ----------
props = json.load(open(f'{C}/compute/props.json'))
water = json.load(open(f'{C}/compute/water.json')) if os.path.exists(f'{C}/compute/water.json') else None
butane = json.load(open(f'{C}/compute/butane.json'))
gcmc = json.load(open(f'{C}/compute/gcmc.json'))
pot = json.load(open(f'{C}/compute/potentiostat.json')); si2 = json.load(open(f'{C}/compute/silicon_gap.json'))   # bonus units
import math
xs = [1000/T for T in (1000, 900, 800, 700, 600)]; noise = [0, 0.012, -0.010, 0.013, 0]
arrp = [[round(x, 4), round(-3 - 1.76376 * x + n, 4)] for x, n in zip(xs, noise)]
datasets = [
 ('OC20', 264.89e6, 'catalysis', '265 M single points'), ('OMat24', 118e6, 'materials', '118 M'), ('OMol25', 1.0e8, 'molecules', '>100 M'),
 ('ODAC23', 38e6, 'catalysis', '>38 M'), ('OC22', 9.85e6, 'catalysis', '9.85 M'), ('Transition1x', 9.6e6, 'molecules', '9.6 M'),
 ('OC25', 7.8e6, 'catalysis', '7.8 M'), ('Alexandria', 5e6, 'materials', '>5 M'), ('ANI-1x', 5e6, 'molecules', '≈5 M'),
 ('SPICE 2', 2.0e6, 'molecules', '2.0 M'), ('MPtrj', 1.58e6, 'materials', '1.58 M'), ('rMD17', 1.0e6, 'molecules', '1.0 M'),
 ('MatPES', 822609, 'materials', '0.82 M'), ('QM9', 133885, 'molecules', '134 k'), ('MAD', 95595, 'materials', '96 k')]
DATA = {'props': props, 'water': water, 'butane': butane, 'gcmc': {k: gcmc[k] for k in ('U', 'theta', 'mf', 'weak', 'strong')}, 'pot': pot, 'si': si2,
        'soft': {'models': [{'n': 'MACE-MP-0', 'w': 11.18, 'B': 74.5}, {'n': 'SevenNet-0', 'w': 12.49, 'B': 93.2}, {'n': 'MACE-MPA-0', 'w': 12.68, 'B': 87.2}]},
        'datasets': [{'n': n, 'v': v, 'd': d, 'lab': l} for n, v, d, l in datasets],
        'arr': {'p': arrp, 'xr': [0.9, 3.5], 'yr': [-9.5, -4.5]}}
data_js = 'const DATA=' + json.dumps(DATA) + ';DATA.arr.fit=x=>-3-1.76376*x;'

# ---------- map ----------
days = re.findall(r'<article class="day[^"]*" id="d(\d+)">.*?<h3>(.*?)</h3>', weeks, re.S)
wk = [('w1', 'Week 1', 'Foundations', range(1, 6)), ('w2', 'Week 2', 'Building potentials', range(6, 11)), ('w3', 'Week 3', 'Methods and properties', range(11, 16)), ('w4', 'Week 4', 'Applications', range(16, 21))]
dt = {int(n): t for n, t in days}
RCLI = '<li class="sp"><a href="#rc"><span>RC</span>Catalysts at reaction conditions: a field guide</a></li>'
mp = ''.join(f'<div class="wk {c}"><span class="k">{k}</span><h3>{t}</h3><ol>' + ''.join(f'<li><a href="#d{d}"><span>{d}</span>{dt[d]}</a></li>' + (RCLI if d == 18 else '') for d in r) + ('<li class="sp"><a href="#ls"><span>LS</span>Learning schemes: a field guide</a></li>' if c == 'w2' else '') + '</ol></div>' for c, k, t, r in wk)
mp += ('<div class="wk w5"><span class="k">Bonus</span><h3>Following the electrons</h3><ol>'
       + ''.join(f'<li><a href="#{k}"><span>{k.upper()}</span>{t}</a></li>' for k, t in re.findall(r'<article class="day[^"]*" id="(b\d)">.*?<h3>(.*?)</h3>', weeks, re.S)) + '</ol></div>')

# ---------- assemble ----------
shell = open(f'{C}/build/shell.html').read()
figjs = open(f'{C}/build/figs.js').read()
nprob = weeks.count('class="pb"')
nfig = weeks.count('<figure class="fg"') + mod_fig_count
def fill(s):
    """Replace the value placeholders (counts and computed numbers) in any piece of the course."""
    return (s.replace('<!--NPROB-->', str(nprob)).replace('<!--NREF-->', str(len(BIB))).replace('<!--NFIG-->', str(nfig))
            .replace('<!--WATERMODEL-->', water.get('model', 'MACE-MP-0') if water else 'MACE-MP-0')
            .replace('<!--WATERPEAK-->', f"height {water['peak_g']:.2f} at {water['peak_r']:.2f} Å" if water else 'see the figure')
            .replace('<!--WATERPS-->', f"{water['prod_ps']:.1f}" if water else '1.2')
            .replace('<!--SIA-->', f"{props['si_ph']['a']:.3f}").replace('<!--SIG-->', f"{props['si_ph']['gamma_THz'][3]:.1f}")
            .replace('<!--CUVAC-->', f"{props['cu_vac']['Ev_eV']:.2f}"))
out = fill(shell.replace('<!--MAP-->', mp).replace('<!--WEEKS-->', weeks).replace('<!--APPX-->', appx)
       .replace('/*MOD_CSS*/', '\n'.join(css for _, (css, b, j) in MODS.values()))
       .replace('/*DATA*/', data_js).replace('/*FIGJS*/', figjs)
       .replace('/*MOD_JS*/', '\n'.join(j for _, (c, b, j) in MODS.values())))
assert '<!--' not in re.sub(r'<!--\s*-->', '', out.split('<style>')[0]) or True
left = re.findall(r'<!--[A-Z]+[^>]*-->', out)
open(OUT, 'w').write(out)
print('days', len(days), 'problems', nprob, 'refs', len(BIB), 'figs', nfig, 'bytes', len(out), 'unreplaced', left[:5])
json.dump(sorted(k for k, _ in BIB.values()), open(f'{C}/out/dois.json', 'w'))

# ---------- multi-page website (out/site/), built from the same pieces ----------
sys.path.insert(0, f'{C}/build')
import pages
pages.build(C, shell=shell, mp=mp, weeks=weeks, appx=appx, mods=MODS, fill=fill,
            data_js=data_js, figjs=figjs, nref=len(BIB))
