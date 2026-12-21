# Catalysis & electrocatalysis — verified (agent report, Dec 2026)

## Datasets/models/screening
- Chanussot 2021 ACS Catal 11, 6059 doi:10.1021/acscatal.0c04525 — OC20: 1,281,040 relaxations, ~264,890,000 single points, RPBE no dispersion.
- Tran 2023 ACS Catal 13, 3066 doi:10.1021/acscatal.2c05426 — OC22 oxides: 62,331 relaxations, ~9,854,504 single points, PBE+U.
- Lan 2023 npj Comput Mater 9, 172 doi:10.1038/s41524-023-01121-5 — AdsorbML: finds lowest-energy adsorbate config 87.36% at ~2000x speedup (balanced); OC20-Dense.
- Wander 2025 ACS Catal 15, 5283 doi:10.1021/acscatal.4c04272 — CatTSunami: TS within 0.1 eV for 91%, 28x; network of 61 intermediates/174 reactions in 12 GPU-days vs ~52 GPU-years.
- Sahoo 2025 arXiv:2509.17862 — OC25 solid–liquid: 7,801,261 calcs, 1,511,270 explicit-solvent environments, 88 elements, RPBE+D3.
- Wood 2025 arXiv:2506.23971 (NeurIPS 2025) — UMA ~500M structures; OC20 ads MAE 31.8 meV (UMA-M-1.1).
- UMA task heads (fairchem docs): oc20 = RPBE no D; oc22 = PBE+U; oc25 = RPBE+D3 (UMA-1.2); non-omol tasks charge=0 spin=0.
- Abed 2024 arXiv:2411.11783 — OCx24: 572 samples, 441 GDEs tested CO2RR/HER; ~20,000 materials, 685M relaxations.
- Tran & Ulissi 2018 Nat Catal 1, 696 doi:10.1038/s41929-018-0142-1 — active-learning screening of intermetallics for CO2RR/HER.
- Zhong 2020 Nature 581, 178 doi:10.1038/s41586-020-2242-8 — Cu–Al CO2→C2H4 >80% FE at 400 mA/cm2, ML-guided.

## Dynamics
- Vandermause 2022 Nat Commun 13, 5183 doi:10.1038/s41467-022-32294-0 — FLARE on-the-fly, H2 turnover on Pt(111), 2x faster than ReaxFF.
- Sumaria 2023 JACS 145, 392 doi:10.1021/jacs.2c10179 — STM + NNP: high CO coverage breaks Pt step edges into sub-nano islands.
- Tao 2026 JACS 148, 25651 doi:10.1021/jacs.6c02758 — Pt nanoclusters shrink 3.2→2.3 nm (CO 2e-8→1 Torr), coalesce 4.6 nm at 750 Torr.
- Halim 2023 JPCM 35, 495001 doi:10.1088/1361-648x/acf2d8 — CO-decorated Cu clusters form on Cu(111) within ~100 ns, 450–550 K.
- Bonati 2023 PNAS 120, e2313023120 doi:10.1073/pnas.2313023120 — Fe(111) steps dynamic at operando T for N2 cleavage.
- Perego 2024 ACS Catal 14, 14652 doi:10.1021/acscatal.4c01920 — NH3 cracking on Fe at 700 K via TS ensemble.
- Erlebach 2022 npj Comput Mater 8, 174 doi:10.1038/s41524-022-00865-w — zeolite SchNet, >20,000 new hypothetical frameworks.
- Erlebach 2024 Nat Commun 15, 4215 doi:10.1038/s41467-024-48609-2 — water-loaded acidic zeolites, Δ-learning to hybrid DFT.
- Bocus 2023 Nat Commun 14, 1008 doi:10.1038/s41467-023-36666-y — PIMD proton hopping H-CHA, NQE matter to ~473 K, >0.6 μs.
- Kolsbjerg 2018 PRB 97, 195424 doi:10.1103/PhysRevB.97.195424 — NN-accelerated EA, Pt13/MgO.
- Bisbo & Hammer 2020 PRL 124, 086102 doi:10.1103/PhysRevLett.124.086102 — GOFEE ~100x faster structure search.
- Ulissi 2017 Nat Commun 8, 14621 doi:10.1038/ncomms14621 — GP surrogate syngas on Rh(111).
- Schaaf 2023 npj Comput Mater 9, 180 doi:10.1038/s41524-023-01124-2 — CO2→MeOH In2O3 barriers within 0.05 eV; path with 40% lower barrier.
- Zhang 2026 JPCC 130, 10885 doi:10.1021/acs.jpcc.6c03235 — GemNet fine-tuned, 603 Ir single-atom sites on NiFeOOH, best η 0.35 V.
- Wang 2025 JCTC 21, 7628 doi:10.1021/acs.jctc.5c00784 — constant-potential MACE (electron number input), Ni–N–C CO2RR.
- Reviews: Omranpour 2025 ACS Catal 15, 1616 doi:10.1021/acscatal.4c06717; Loveday 2026 ACS Catal 16, 4113 doi:10.1021/acscatal.5c08945; Wu 2026 JCTC 22, 1970 doi:10.1021/acs.jctc.5c02077; Elsner 2025 Chem Phys Rev 6, 031310 doi:10.1063/5.0268292.

## Electrocatalysis/interfaces
- Natarajan & Behler 2016 PCCP 18, 28704 doi:10.1039/C6CP05711J — HDNNP water/Cu(111),(100),(110).
- Mikkelsen 2021 JCP 155, 224701 doi:10.1063/5.0077580 — water/Pt(111) semi-ordered, 0.15 ML primary layer.
- Calegari Andrade 2020 Chem Sci 11, 2335 doi:10.1039/C9SC05116C — proton transfer water–TiO2 DPMD.
- Raman & Selloni 2023 JPCL 14, 7787 doi:10.1021/acs.jpclett.3c02001 — IrO2(110)/water ~80% dissociation.
- Yang 2023 Chem Sci 14, 3913 doi:10.1039/d2sc06696c — PaiNN+metaD ORR Au(100)/water, 0.3 eV barrier; 5 ns in ~7 days on 1 GPU vs >7 y AIMD.
- Chen 2026 JACS Au 6, 868 doi:10.1021/jacsau.5c01198 — constant-potential NNP MD, cation effects CO2RR Au–water.
- Ko 2021 Nat Commun 12, 398 doi:10.1038/s41467-020-20427-2 — 4G-HDNNP charge equilibration.
- Zhu & Cheng 2025 PRL 135, 018003 doi:10.1103/48ct-3jxm — hybrid MLP reproduces bell-shaped Helmholtz capacitance Pt(111).
- Bergmann 2025 PRL 135, 146201 doi:10.1103/lm64-m3bn — response-augmented MLIP: work function + Born charges, Cu(100) OH site switching.
- Falletta 2025 Nat Commun 16, 4031 doi:10.1038/s41467-025-59304-1 — learn polarization/Born charges.
- Zhou 2025 JPCC 129, 6414 doi:10.1021/acs.jpcc.4c08188 — potential as explicit input.

## Theory
- Nørskov 2004 JPCB 108, 17886 doi:10.1021/jp047349j — CHE. Pt(111): ΔG_OH 0.80, ΔG_O 1.58 eV; ORR U_L 0.78 V, η 0.45 V.
- Nørskov 2005 J Electrochem Soc 152, J23 doi:10.1149/1.1856988 — ΔG_H = ΔE_H + 0.24 eV. Pt ΔE_H −0.33 (¼ ML) → ΔG −0.09; Au(111) +0.45; Cu +0.19; Ni −0.27 eV. log10 i0 Pt −3.1, Cu −5.37.
- Man 2011 ChemCatChem 3, 1159 doi:10.1002/cctc.201000397 — ΔE_OOH = ΔE_OH + 3.20 eV; min η ≈ 0.37 V; ideal ΔG_OH 1.23, ΔG_O 2.46, ΔG_OOH 3.69.
- Viswanathan 2015 JPCL 6, 4224 doi:10.1021/acs.jpclett.5b02178 — ΔG_O = 2ΔG_OH + 0.28.
- Feibelman 2001 JPCB 105, 4018 doi:10.1021/jp002302t — CO/Pt(111) puzzle: GGA prefers fcc by 0.13–0.24 eV; exp atop.
- Gajdoš & Hafner 2005 Surf Sci 590, 117 doi:10.1016/j.susc.2005.04.047 — CO/Cu(111) exp E_ads −0.43 to −0.52 eV; PW91 top −0.73 fcc −0.84; RPBE top −0.42 fcc −0.46.
- Vollmer 2001 Catal Lett 77, 97 doi:10.1023/A:1012755616064 — CO Cu(111) ~0.49 eV.
- Abild-Pedersen 2007 PRL 99, 016105 doi:10.1103/PhysRevLett.99.016105 — scaling relations (OH vs O slope 1/2).
- Hammer & Nørskov 1995 Nature 376, 238 doi:10.1038/376238a0 — d-band.
- Medford 2015 J Catal 328, 36 doi:10.1016/j.jcat.2014.12.033 — Sabatier → predictive theory.

## Worked example B (OER on Pt(111) values): steps 0.80, 0.78, 2.42, 0.92 → U_L 2.42, η 1.19 V.
## Worked example A (volcano top, hypothetical): ΔG_OH 1.32 → steps 1.32,1.60,1.60,0.40 → η 0.37 V.
## Pitfalls: functional inheritance (OC20 RPBE vs OC22 PBE+U vs OC25 RPBE+D3); no potential input in standard MLIPs; sampling/extrapolation under operando restructuring.
