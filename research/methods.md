# Methods/datasets/materials — verified (agent report, Dec 2026)
## Datasets (frames)
QM9 133,885 (B3LYP) doi:10.1038/sdata.2014.22 | MD17 3,611,115 frames 8 molecules doi:10.1126/sciadv.1603015 | rMD17 ~1.0M (10×100k) PBE/def2-SVP doi:10.1088/2632-2153/abba6f | ANI-1x ~5M ωB97x, ANI-1ccx ~0.5M CCSD(T) doi:10.1038/s41597-020-0473-z | SPICE v1 >1.1M doi:10.1038/s41597-022-01882-6 | SPICE 2 2,008,628 doi:10.1021/acs.jctc.4c00794 | Transition1x 9.6M doi:10.1038/s41597-022-01870-w | OMol25 >100M (v2 >140M) ωB97M-V arXiv:2505.08762 | MPtrj 1,580,395 structures, 49.3M forces, PBE/PBE+U (CHGNet paper doi:10.1038/s42256-023-00716-3; CHGNet 400,438 params) | Alexandria >5M PBE doi:10.1016/j.mtphys.2024.101560; doi:10.1002/adma.202210788 | OMat24 118M PBE/PBE+U, Barroso-Luque 2026 Nat Comput Sci 6, 642 doi:10.43588/... -> doi:10.1038/s43588-026-00996-w | MatPES 434,712 PBE + 387,897 r2SCAN arXiv:2503.04070 | MP-ALOE ~1M r2SCAN doi:10.1038/s41524-025-01834-9 | MAD 95,595 PBEsol doi:10.1038/s41597-025-06109-y | OC20 264.89M SP doi:10.1021/acscatal.0c04525 | OC22 9.85M SP doi:10.1021/acscatal.2c05426 | ODAC23 >38M PBE+D3 doi:10.1021/acscentsci.3c01629 | ODAC25 ~60M Nat Chem Eng 3, 656 (2026) doi:10.1038/s44286-026-00445-5 | OMC25 Sci Data 13, 354 (2026) doi:10.1038/s41597-026-06628-2.
## Benchmarks/foundation
- Riebesell 2025 Nat Mach Intell 7, 836 doi:10.1038/s42256-025-01055-1 — Matbench Discovery, WBM 256,963; F1 0.57–0.82, DAF up to 6x.
- Póta 2026 Nat Commun 17, 10566 doi:10.1038/s41467-026-76391-w — κSRME on 103 binaries; arXiv: MACE-MP-0 0.669, SevenNet 0.761, M3GNet 1.409, CHGNet 1.717, ORB-v1 1.786; fine-tune LiBr <0.1.
- Loew 2025 npj Comput Mater 11, 178 doi:10.1038/s41524-025-01650-1 — ~10,000 phonon calcs; ω_max MAE: MatterSim 17 K, SevenNet-0 40 K, MACE-MP-0 61 K, CHGNet 89 K, M3GNet 98 K, ORB 291 K, eqV2-M 780 K.
- Deng 2025 npj 11, 9 doi:10.1038/s41524-024-01500-6 — softening.
- Chiang 2025 NeurIPS 38 doi:10.52202/085713-4410 — MLIP Arena.
- Batatia 2025 JCP 163, 184110 doi:10.1063/5.0297006 — MACE-MP-0.
- Wood 2025 NeurIPS 38 doi:10.52202/085713-4310 — UMA.
- Mazitov 2025 Nat Commun 16, 10653 doi:10.1038/s41467-025-65662-7 — PET-MAD.
- Yuan 2026 Nat Rev Chem 10, 212 doi:10.1038/s41570-025-00793-5 — foundation models review.
## Methods
- Smith 2018 JCP 148, 241733 doi:10.1063/1.5023802 — QBC AL.
- Podryabinkin & Shapeev 2017 Comput Mater Sci 140, 171 doi:10.1016/j.commatsci.2017.08.031 — D-optimality.
- Vandermause 2020 npj 6, 20 doi:10.1038/s41524-020-0283-z — FLARE.
- Kulichenko 2023 Nat Comput Sci 3, 230 doi:10.1038/s43588-023-00406-5 — uncertainty-driven dynamics.
- Tan 2023 npj 9, 225 doi:10.1038/s41524-023-01180-8 — single-model UQ not better than ensembles.
- Kellner & Ceriotti 2024 MLST 5, 035006 doi:10.1088/2632-2153/ad594a — shallow ensembles.
- Bilbrey 2025 npj 11, 109 doi:10.1038/s41524-025-01572-y — UQ for foundation models (MACE-MP-0).
- Ko 2021; Cheng 2025 LES; Kosmala 2023 ICML PMLR 202, 17544 arXiv:2303.04791 — Ewald MP, 10% OC20, 16% OE62.
- Radova 2025 npj 11, 237 doi:10.1038/s41524-025-01727-x — frozen fine-tuning 10–20% data.
- Gardner 2025 arXiv:2506.10956 — distillation >10x, >100x into ACE.
- Litman 2024 JCP 161, 062504 doi:10.1063/5.0215869 — i-PI 3.0.
- Reviews: Behler 2021 doi:10.1021/acs.chemrev.0c00868; Unke 2021 doi:10.1021/acs.chemrev.0c01111; Deringer 2019 Adv Mater 31, 1902765 doi:10.1002/adma.201902765; Kulichenko 2024 Chem Rev 124, 13681 doi:10.1021/acs.chemrev.4c00572; Jacobs 2025 COSSMS 35, 101214 doi:10.1016/j.cossms.2025.101214.
## Materials & other
- Korotaev 2019 PRB 100, 144308 doi:10.1103/PhysRevB.100.144308; Mortazavi 2021 CPC 258, 107583 doi:10.1016/j.cpc.2020.107583 — thermal conductivity MTP+ShengBTE.
- Bartók 2018 PRX 8, 041048 doi:10.1103/PhysRevX.8.041048 — Si GAP-18.
- Deringer 2021 Nature 589, 59 doi:10.1038/s41586-020-03072-z — a-Si 100k atoms.
- Maresca 2018 npj 4, 69 doi:10.1038/s41524-018-0125-4 — Fe screw dislocation GAP, kink ~1 eV (exp 0.84).
- Kostiuchenko 2019 npj 5, 55 doi:10.1038/s41524-019-0195-y — NbMoTaW HEA MTP+MC.
- Byggmästar 2021 PRB 104, 104101 doi:10.1103/PhysRevB.104.104101 — refractory HEAs.
- Song 2024 Nat Commun 15, 10208 doi:10.1038/s41467-024-54554-x — UNEP-v1 16 metals.
- Byggmästar 2019 PRB 100, 144105 doi:10.1103/PhysRevB.100.144105 — W radiation damage GAP.
- Goryaeva 2021 PRMater 5, 103803 doi:10.1103/PhysRevMaterials.5.103803.
- Mosquera-Lois 2024 npj 10, 121 doi:10.1038/s41524-024-01303-9 — defect reconstructions, 73% fewer DFT.
- Kavanagh 2025 J Phys Energy 7, 045002 doi:10.1088/2515-7655/ade916 — split vacancies.
- Rowe 2018 PRB 97, 054303 doi:10.1103/PhysRevB.97.054303 — graphene GAP.
- Mortazavi 2020 Appl Mater Today 20, 100685 doi:10.1016/j.apmt.2020.100685 — 2D phonons.
- Vandenhaute 2023 npj 9, 19 doi:10.1038/s41524-023-00969-x — MOFs incremental learning.
- Jin 2026 Chem Sci 17, 10177 doi:10.1039/d5sc09058j — MIL-120 MACE.
- Deng & Stixrude 2021 GRL 48, e2021GL093806 doi:10.1029/2021GL093806 — MgSiO3 liquid κ 1.1→4.0 W/m/K.
- Deng 2023 PRB 107, 064103 doi:10.1103/PhysRevB.107.064103 — MgSiO3 melting.
- Zhang, Csányi, Alfè 2020 GCA 291, 5 doi:10.1016/j.gca.2020.03.028 — S partitioning core.
- Wu 2024 Geosci Front 15, 101925 doi:10.1016/j.gsf.2024.101925 — Fe inner core melting DP.
- Deringer & Csányi 2017 PRB 95, 094203 doi:10.1103/PhysRevB.95.094203 — a-C GAP.
- Rowe 2020 JCP 153, 034702 doi:10.1063/5.0005084 — GAP-20 carbon.
- Zhou 2023 Nat Electron 6, 746 doi:10.1038/s41928-023-01030-x — GST device-scale >0.5M atoms.
- Sosso 2012 PRB 85, 174103 doi:10.1103/PhysRevB.85.174103 — GeTe NN.
- Simm 2026 Nat Commun 17, 12509 doi:10.1038/s41467-026-78736-x — SimPoly 130 polymers, density MAE 0.04 g/cm3, Tg MAE 43 K (arXiv numbers).
- Srivastava 2026 JCIM 66, 11129 doi:10.1021/acs.jcim.6c02116 — polymer Tg on-the-fly.
## Reference numbers
Cu a 3.6150 Å (Swanson & Tatge 1953 doi:10.6028/NBS.CIRC.539v1); Cu B 137.6 GPa (Ledbetter & Naimon 1974 doi:10.1063/1.3253150); Cu E_vac 1.28±0.05 eV (Ehrhart 1991 doi:10.1007/10011948_61) vs revised ~1.06 (Glensk 2014 PRX 4, 011018 doi:10.1103/PhysRevX.4.011018), PBE 1.06; Si a 5.43102 Å (CODATA 2022); Si Raman 520.2 cm-1 = 15.60 THz (Parker 1967 doi:10.1103/PhysRev.155.712); Si B 97.8 GPa (Hall 1967 doi:10.1103/PhysRev.161.756); water 997.048 kg/m3 (Wagner & Pruss 2002 doi:10.1063/1.1461829).
