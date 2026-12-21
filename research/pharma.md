# Pharma / molecular — verified (agent report, Dec 2026)
## Molecular MLIPs & datasets
- Ramakrishnan 2014 Sci Data 1, 140022 doi:10.1038/sdata.2014.22 — QM9 133,885 molecules, B3LYP/6-31G(2df,p), equilibrium only.
- Chmiela 2017 Sci Adv 3, e1603015 doi:10.1126/sciadv.1603015 — MD17/GDML; ~1000 geometries → 0.3 kcal/mol.
- Chmiela 2018 Nat Commun 9, 3887 doi:10.1038/s41467-018-06169-2 — sGDML CCSD(T)-level, PIMD.
- Christensen & von Lilienfeld 2020 MLST 1, 045018 doi:10.1088/2632-2153/abba6f — rMD17: 10 molecules × 100,000, PBE/def2-SVP; forces improve energy ~7x.
- Smith 2017 Chem Sci 8, 3192 doi:10.1039/C6SC05720A — ANI-1: ~17.2M conformations, ωB97X/6-31G(d), RMSE 1.3 kcal/mol.
- Smith 2017 Sci Data 4, 170193 doi:10.1038/sdata.2017.193 — ANI-1 dataset >20M conformations of 57,462 molecules.
- Smith 2018 JCP 148, 241733 doi:10.1063/1.5023802 — Less is more: QBC active learning, 10% of data beats ANI-1; COMP6; ANI-1x.
- Smith 2019 Nat Commun 10, 2903 doi:10.1038/s41467-019-10827-4 — ANI-1ccx transfer to ~500k CCSD(T)*/CBS; torsion median MAD 0.23 (ANI-1x 0.47) kcal/mol; reactions 2.5 vs DFT 16.4; 325,248 params × 8.
- Smith 2020 Sci Data 7, 134 doi:10.1038/s41597-020-0473-z — ANI-1x (5M DFT) & ANI-1ccx (500k CC).
- Devereux 2020 JCTC 16, 4192 doi:10.1021/acs.jctc.0c00121 — ANI-2x adds S,F,Cl (7 elements ~90% drug-like), neutral only; 9.65M conformers (data release).
- Unke 2021 Nat Commun 12, 7273 doi:10.1038/s41467-021-27504-0 — SpookyNet: charge/spin, nonlocal attention.
- Eastman 2023 Sci Data 10, 11 doi:10.1038/s41597-022-01882-6 — SPICE >1.1M conformations, 15 elements, ωB97M-D3(BJ)/def2-TZVPPD.
- Eastman 2024 JCTC 20, 8583 doi:10.1021/acs.jctc.4c00794 — SPICE 2 ~2M conformations; Nutmeg models with charges.
- Frank 2024 Nat Commun 15, 6539 doi:10.1038/s41467-024-50620-6 — SO3krates, up to ~30x faster.
- Kovács 2025 JACS 147, 17598 doi:10.1021/jacs.4c07099 — MACE-OFF: 10 elements, neutral closed-shell, ~950k configs, ωB97M-D3(BJ)/def2-TZVPPD; TorsionNet-500 ~0.25 kcal/mol; X23 sublimation MAE 1.8 kcal/mol (M); paracetamol IR; crambin 18,000 atoms.
- Anstine 2025 Chem Sci 16, 10228 doi:10.1039/D4SC08572H — AIMNet2: 14 elements, charged, Coulomb + D3, ~2e7 ωB97M-D3 points.
- Levine 2025 arXiv:2505.08762 — OMol25 >100M calcs ωB97M-V/def2-TZVPD, 83 elements, up to 350 atoms.
## Binding
- Wang 2015 JACS 137, 2695 doi:10.1021/ja512751q — FEP+ σ≈1.1 kcal/mol over 330 perturbations; prospective 0.9–1.1.
- Lahey & Rowley 2020 Chem Sci 11, 2362 doi:10.1039/C9SC06017K — NNP/MM ANI-1ccx ligand + CHARMM; not for charged ligands.
- Rufa 2020 bioRxiv doi:10.1101/2020.07.29.227959 — ML/MM end-state correction TYK2 0.97→0.47 kcal/mol (preprint).
- Galvelis 2023 JCIM 63, 5701 doi:10.1021/acs.jcim.3c00773 — NNP/MM ~5x faster, 1 μs per complex.
- Eastman 2024 JPCB 128, 109 doi:10.1021/acs.jpcb.3c06662 — OpenMM 8 ML potentials.
- Sabanés Zariquiey 2024 JCIM 64, 1481 doi:10.1021/acs.jcim.3c02031 — ATM + ANI-2x NNP/MM; TYK2 MAE 1.1→0.5 kcal/mol.
- Sabanés Zariquiey 2025 JCIM 65, 4081 doi:10.1021/acs.jcim.5c00033 — QuantumBind-RBFE AceFF 1.0.
- Karwounopoulos 2025 JCTC 21, 967 doi:10.1021/acs.jctc.4c01427 — counterpoint: 108 RBFEs, no significant gain (MAE 0.8–0.9).
## Torsions
- Rai 2022 JCIM 62, 785 doi:10.1021/acs.jcim.1c01346 — TorsionNet, TorsionNet500 benchmark.
- Lahey 2020 JCIM 60, 6258 doi:10.1021/acs.jcim.0c00904 — biaryl barrier MAD: ANI-1ccx 0.8, ANI-2x 1.0, CGenFF/OpenFF 1.3, GAFF 2.6, OPLS 3.6 kcal/mol.
- Folmsbee & Hutchison 2021 IJQC 121, e26381 doi:10.1002/qua.26381 — conformer energies benchmark.
- Allinger 1997 JCP 106, 5143 doi:10.1063/1.473993 — butane CCSD(T)/CBS: gauche 0.62 (64.8°), barrier 3.31 (119.6°), syn 5.51 (rec 5.40±0.15) kcal/mol.
- Smith & Jaffe 1996 JPC 100, 18718 doi:10.1021/jp960413f — gauche 0.59, barrier 3.31, cis 5.48.
- Barna 2012 JCTC 8, 479 doi:10.1021/ct2007956 — ΔH(g–a) 0.647 kcal/mol at 298 K.
## Crystals
- Reilly & Tkatchenko 2013 JCP 139, 024705 doi:10.1063/1.4812819 — X23.
- Della Pia 2024 PRL 133, 046401 doi:10.1103/PhysRevLett.133.046401 — DMC lattice energies X23.
- Kapil & Engel 2022 PNAS 119, e2111769119 doi:10.1073/pnas.2111769119 — Gibbs free energies of polymorphs with MLPs + PI-TI; drug polymorph ΔG often <1 kJ/mol.
- Hunnisett 2024 Acta Cryst B 80, 517 doi:10.1107/S2052520624007492 and 548 doi:10.1107/S2052520624008679 — 7th CSP blind test (generation, ranking).
- Della Pia 2025 Chem Sci 16, 11419 doi:10.1039/D5SC01325A — fine-tuned MACE-MP-0b3 with ~200 structures per crystal → sub-chemical accuracy sublimation enthalpies.
## Spectra/solvation/reactions/bio
- Gastegger 2017 Chem Sci 8, 6924 doi:10.1039/C7SC02267K — ML MD IR spectra with NN dipoles.
- Moore, Cole, Csányi 2026 JACS 148, 4928 doi:10.1021/jacs.5c10940 — hydration free energy MACE-OFF24-SC MAE 0.69 vs GAFF 1.09 kcal/mol.
- Schreiner 2022 Sci Data 9, 779 doi:10.1038/s41597-022-01870-w — Transition1x 9.6M calcs, 10k reactions.
- Zhang 2024 Nat Chem 16, 727 doi:10.1038/s41557-023-01427-3 — ANI-1xnr reactive CHNO.
- Wang 2024 Nature 635, 1019 doi:10.1038/s41586-024-08127-z — AI2BMD, proteins up to 13,728 atoms, 0.038 kcal/mol/atom.
- Unke 2024 Sci Adv 10, eadn4397 doi:10.1126/sciadv.adn4397 — GEMS crambin in water >25,000 atoms.
- Kabylda 2025 JACS 147, 33723 doi:10.1021/jacs.5c09558 — SO3LR, 200k atoms on one GPU.
## Numbers
kT 298.15 K = 0.5925 kcal/mol = 25.69 meV; 1 kcal/mol = 4.184 kJ/mol = 43.36 meV; RT ln10 = 1.364 kcal/mol per decade; 1 kcal/mol error = 5.4x in Kd; gauche fraction ~41% at 298 K (ΔE 0.62, degeneracy 2).
## Pitfalls: charge/spin/protonation; element coverage & locality (MACE-OFF short cutoff ~2 kcal/mol offset in ΔHvap); accuracy ceiling & sampling.
