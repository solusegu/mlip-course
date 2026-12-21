# MLIP models in use for batteries and liquid electrolytes: an evidence table

*Research notes for the MLIP course. Compiled 2026-12-20.*

## How "widely used" was judged

- **Evidence** means one or more of the following, each with a citation: published applications in the area (counting how many independent groups), inclusion in area-specific benchmarks, dedicated datasets or fine-tunes, use in large screening studies, or mentions in reviews.
- **Strength labels** used in the tables:
  - **Strong**: many applications from several independent groups over several years.
  - **Moderate**: several papers, including at least one independent group or benchmark.
  - **Emerging**: mostly 2025–2026 work. The evidence is benchmarks, developer showcases or 1–3 application papers.
  - **Thin**: one study, or only indirect evidence.
- **Citation counts** below come from Crossref and count citations from all fields. They show general adoption only and do not measure use in batteries or electrolytes.
- **Verification**: every reference was checked against Crossref (DOI) or the arXiv API (title, first author, journal, volume, pages and year). Reading the abstract or methods was needed to confirm which architecture a paper used. Where that step relied on a secondary source, it is flagged in the text.
- **Reference IDs**: codes such as [U2] or [A7] point to the reference list at the end.

---

## A. Batteries: cathodes, anodes, solid electrolytes, SEI and screening

### A1. Universal and pretrained models

| Model | Type | Used for | Why it fits | Limitation | Evidence of use | Key papers |
|---|---|---|---|---|---|---|
| **CHGNet** | Universal (MPtrj, ~1.5 M structures, includes magnetic moments) | Cathode phase transformations where transition-metal valence matters (LixMnO2 MD, LixFePO4 phase diagram, Mn-rich DRX → δ phase after fine-tuning). Li diffusion in garnets. High-throughput NEB screening of Li conductors after fine-tuning | Trained on magnetic moments, which act as a proxy for TM oxidation state and charge ordering. This is rare among universal MLIPs and important for intercalation cathodes. Covers MP chemistry (Li/Na/TM oxides, sulfides, halides). Easy to fine-tune | Systematic PES softening, so migration barriers and phonons come out too low (Deng 2025). Benchmarks find that CHGNet and M3GNet underestimate barriers (Bheemaguli 2026). Mid-to-low ranking in recent SSE benchmarks (Du 2025, Aghoghovbia 2026). Inherits MP's mixed GGA/GGA+U data | **Strong.** The original paper demonstrates three battery cases. Independent fine-tuned uses exist for DRX cathodes [A1] and NEB screening [A2]. CHGNet appears in every 2025–26 uMLIP battery benchmark [R6–R9]. ~1150 Crossref citations | [U2] Deng 2023; [A1] Zhong 2025; [A2] Lian 2025 |
| **M3GNet** | Universal (MP relaxations) | Large-scale stability and diffusivity screening of solid electrolytes. The Microsoft/PNNL pipeline screened 32 M candidates down to 18 and synthesised NaxLi3−xYCl6. Also used for PES-descriptor ranking of Li conductors | First widely available universal MLIP. Fast, packaged in MatGL. Good enough for coarse stability and diffusion filtering | Softest PES among early universal MLIPs, so barriers are underestimated [R5, R8]. Lowest accuracy in recent SSE benchmarks [R6, R7]. Results need confirmation by DFT or AIMD (Maevskiy used AIMD: 8 of the 10 top-ranked candidates were superionic) | **Strong (historical).** A screening campaign at 32 M-candidate scale with experimental validation [A3]. Descriptor screening [A4]. Included in all benchmarks. ~1150 Crossref citations | [U1] Chen & Ong 2022; [A3] Chen C 2024; [A4] Maevskiy 2025 |
| **MACE-MP-0 / MPA-0 / OMAT** (MACE foundation family, used as is or fine-tuned) | Universal; widely fine-tuned | Out-of-the-box MD for ionic conductivity of 21 Li SSEs (similar agreement with experiment as DFT-AIMD, >350× faster). Migration barriers: MP-0 had the lowest overall MAE on 574 NEB paths. Interstitial Li diffusion in LiF, an SEI component: MPA-0 gives Ea 0.22 eV against 0.24 eV from DeePMD. Fine-tuned for reactive SEI formation on Li metal in EC/DMC. The original paper demonstrates lithiated-graphite OCV, Jahn–Teller distortion in LiNiO2 and an electrode–electrolyte interface | Equivariant message passing gives smooth, stable MD across 89 elements. Straightforward fine-tuning, including multihead fine-tuning that guards against forgetting. Runs in LAMMPS and ASE. Large user community | MP-0 is trained on near-equilibrium MPtrj, so it softens the PES [R5]. No explicit charge or magnetic state. Short-range cutoff, so no long-range electrostatics. Slower than M3GNet or Orb | **Strong and growing.** Independent battery benchmarks and applications in 2024–26 [R8, R11, A5, A6]. ~570 Crossref citations to the JCP version, an undercount because most citations go to arXiv:2401.00096 | [U3] Batatia 2025; [R11] Kabakibo 2026; [A5] Alghamdi 2026; [A6] Adekoya-Olowofela 2026 |
| **SevenNet** (SevenNet-0, -OMat, -MF) | Universal | MD validation of conductivity rankings. NEB initial-image generation: SevenNet and MACE-MP-0 images beat interpolation in >71 % of paths. Good/bad conductor classification (>82 % accuracy at a 500 meV threshold, with Orb-v3 and MACE-OMAT) | NequIP-based equivariant model. Spatial-decomposition parallel MD in LAMMPS for large cells | Middle of the pack on Li-diffusion accuracy [R6]. For liquids, see Table B | **Moderate.** Benchmarks [R6–R9] plus use inside screening workflows [A4]. ~300 Crossref citations | [U4] Park 2024; [R8] Bheemaguli 2026; [A4] Maevskiy 2025 |
| **MatterSim** | Universal (active-learned, 0–5000 K, ≤1000 GPa) | Li-ion diffusion, energies, forces and elastic moduli of SSEs. Best in nearly all metrics in a six-model SSE benchmark. Used there to study S/Cl disorder and Na/Li arrangements in argyrodites | Training data deliberately include high-T, off-equilibrium configurations, which superionic MD needs | Strong showing comes mainly from one benchmark. Other benchmarks rank OMat24-trained models higher for barriers and diffusivity [R7, R9]. Few independent application papers found | **Emerging/Moderate** (benchmark-driven) | [U5] Yang 2024; [R6] Du 2025 |
| **OMat24-trained models**: Orb-v3, eqV2/eSEN-OMat, GRACE-OMAT, MACE-OMAT, SevenNet-OMat (UMA's OMat task uses the same data) | Universal | Zero-shot migration barriers and diffusivities for cathodes and SSEs. Fine-tuning bases | OMat24 samples rattled, high-T and AIMD structures far from equilibrium. Guo 2026 found that high-T non-equilibrium training data is the main driver of kinetic accuracy. Orb-v3 has the best static barriers (MAE ≈ 75–111 meV) [R7]. GRACE-OMAT reproduces diffusivities best [R7]. eqV2-OMat has the lowest force errors and diffusion coefficients closest to AIMD [R9]. Orb-v3 is very fast | Rankings change with the property (barrier vs. diffusivity vs. force) [R7–R9]. OMat24 DFT settings differ from MP, so energies need care before they are combined with MP hulls. Orb-v3 has non-conservative variants, which should not be used for production NVE/NVT MD. Few application papers yet. All tested models fail on third-order force constants [R9] | **Emerging.** Several independent benchmarks in 2025–26; adoption in applications is still limited | [U7] Barroso-Luque 2024; [U6] Rhodes 2025 (Orb-v3); [R7] Guo 2026; [R9] Aghoghovbia 2026 |
| **DPA-2 / DPA-SSE** (Deep Potential large atomic models) | Pretrained (multi-task), then fine-tuned and distilled | Sulfide SSE conductivity. DPA-SSE covers 15 elements, LGPS-like and argyrodite phases, and reproduces experimental conductivities. Fine-tuned models are distilled to fast DeePMD potentials for production MD | The pretrain → fine-tune → distil workflow fits the DeePMD-kit/LAMMPS ecosystem that battery groups already use | Few independent applications. Mostly from the developer community (DP Technology / AISI) | **Emerging** | [U10] Zhang D 2024; [U11] Wang R 2025 |

### A2. System-specific architectures (trained per system)

| Model | Type | Used for | Why it fits | Limitation | Evidence of use | Key papers |
|---|---|---|---|---|---|---|
| **MTP** (Moment Tensor Potential) | Trained per system | Room-temperature Li-ion conductivity of SSEs (Li3YCl6, Li7P3S11, LLTO), closing the gap between high-T AIMD extrapolation and experiment. Grain-boundary diffusion in Li6PS5Cl. Inorganic SEI phases. DRX cathodes (best force accuracy of five MLIPs) | Linear model, so very fast in LAMMPS. Built-in D-optimality active learning (extrapolation grade) automates training-set construction. Data-efficient. Good accuracy-to-cost ratio in a cross-architecture benchmark that included Li [R14] | Cost and number of parameters rise quickly with the number of species, which hurts multi-TM cathodes. No magnetism or charge. Retraining needed per chemistry | **Strong for SSEs.** Applications from several independent groups (Ong; Grabowski/Stuttgart; Sai Gautam; SEI work in Mater. Horiz.) | [A7] Qi 2021; [A8] Ou 2024; [A9] Li W-Q 2025 (+[R13] Choyal 2024) |
| **DeePMD / Deep Potential** (DP-GEN active learning) | Trained per system | SSE diffusion and phase transitions: the LGPS family, LGPS/LLZO/NASICON, LLZO tetragonal → cubic. Li-metal anode dynamics (self-healing, >100 k atoms). Early SEI on Li metal in LiTFSI/DMC and LiPF6 electrolytes. Reference model for SEI-component diffusion (LiF) | Mature open-source stack (DeePMD-kit, LAMMPS, GPU, model compression). DP-GEN concurrent learning. Very large user base | Descriptor-based models are less data-efficient than equivariant ones: the LiF reference needed >40 000 active-learning configurations against ~300 for a fine-tuned MACE [A5]. Short-range by default; DPLR exists but battery uses are rare | **Strong.** Many groups; the most common choice in published SSE and Li-metal MLMD. ~2300 Crossref citations each for DeePMD and DeePMD-kit | [A10] Huang 2021; [A11] Marcolongo 2020; [A12] You 2024; [A13] Jiao 2022 |
| **HDNNP / Behler–Parrinello ANN** (incl. aenet; 4G-HDNNP) | Trained per system | Amorphous LixSi anodes: phase diagram from ANN plus genetic algorithm. Li diffusion in amorphous Li3PO4. LixMn2O4 spinel cathode, including NN prediction of Mn oxidation and spin states and charge ordering. DRX cathodes (aenet had the best energies of five MLIPs) | Established and fast, with open codes (aenet, n2p2, RuNNer). The HDNN extension predicts oxidation and spin states for TM cathodes. 4G adds global charge equilibration for charge transfer | Symmetry-function descriptors scale poorly with the number of species. Needs hand-tuning. Fewer new battery applications since ~2022. No 4G-HDNNP battery application was found | **Moderate (historically Strong, 2017–2021, several groups)** | [A15] Artrith 2018; [A16] Li W 2017; [A17] Eckhoff 2020 PRB; [A18] Eckhoff 2020 JCP |
| **GAP** (Gaussian Approximation Potential) | Trained per system | Li and Na intercalation in disordered and amorphous carbon anodes, using GAP-generated a-C structures and GAP for Li in carbon nanostructures | Data-efficient kernel regression with predictive variance. Benefits from the existing well-validated carbon GAP | Slower MD than NN or MTP. Scales poorly to many elements. Few recent battery applications | **Moderate for carbon anodes** (mainly the Csányi/Deringer network) | [A19] Fujikake 2018; [A20] Deringer 2018; [A21] Huang J-X 2019 |
| **NequIP / Allegro** | Trained per system | SSE glasses and crystals (LiPS, Li4P2O7 in the NequIP paper; Li3PO4 at ~10^8 atoms in the Allegro paper). W-doped Na3SbS4 phase transformation and Na conduction (Allegro). Reactive Li\|Li6PS5Cl\|Li interface and SEI formation with active learning | Equivariance gives high data efficiency (hundreds to a few thousand structures). Allegro is strictly local, which allows million-atom LAMMPS runs, useful for interfaces | Short-range. NequIP costs more per atom than MTP or DP. Training cost | **Moderate, growing** (several groups) | [A22] Batzner 2022; [A23] Musaelian 2023; [A24] Klarbring & Walsh 2024; [A25] Ding 2025 |

**Notes for Area A**
- **Long-range electrostatics.** For bulk Li transport in Li7P3S11, leaving out long-range electrostatics did not cause problems. Field-dependent defect formation energies, however, needed a hybrid ML + electrostatics model [A27]. In other words, short-range models are usually adequate for bulk conductivity, but long-range terms matter for interfaces, space charge and defects under fields.
- **Another architecture seen in SSE work.** PaiNN was used for 40 ns LGPS MD showing a Li-sublattice transition near 400 K [A26]. The architecture is inferred from the preprint's acknowledgements and was not checked in the methods section.
- **Considered but thin evidence for batteries:**
  - PET-MAD: one Li3PS4 ionic-transport showcase in its own paper; agrees with bespoke and fine-tuned PET models but is not compared with experiment [U15].
  - DPA-3: no battery application found [U16].
  - UMA (OMat task): benchmark-level only, via the OMat24 family.
  - ACE: no battery-specific application found in this search.
  - AIMNet2, SO3LR and MACE-OFF: none supports Li, so not applicable.
- **Reviews to cite for the area:** Dutra et al., Nat. Rev. Mater. 2025 [R2] (SSEs: modelling and ML). Benchmark set: [R5–R10]. Gurwell et al. 2026 validate universal MLIPs against 7Li NMR [R12]; the models tested there were not checked.

---

## B. Liquid electrolytes: carbonate/organic, ionic liquids, molten salts, aqueous electrolytes and water

### B1. Universal and pretrained models

| Model | Type | Used for | Why it fits | Limitation | Evidence of use | Key papers |
|---|---|---|---|---|---|---|
| **OMol25-trained models** (UMA-OMol, eSEN-OMol, MACE-OMol-0) | Universal (molecular) | Solvation structure and density of Na-ion electrolytes (NaPF6, NaOTf and NaTFSI in DME, DEGDME, TEGDME, PC and DMC; plus Li and K cases), validated against measured density and X-ray structure factors. Molecular redox potentials for electrochemical-stability screening | OMol25 provides >100 M ωB97M-V/def2-TZVPD calculations covering 83 elements, explicit solvation, variable charge and spin, and tens of millions of electrolyte configurations. UMA-OMol reached density R² = 0.98 against experiment, compared with 0.34–0.45 for OMat-trained models | Density systematically ~8.5 % too high (~10 % for 0.5 M LiPF6 or NaPF6 in DME), attributed to dispersion overbinding of the functional and the lack of explicit long-range terms. Redox: good for proton-coupled electron transfer but worse for pure electron transfer with reactive ions that are rare in the data | **Emerging** (one peer-reviewed benchmark plus a 2026 preprint with experimental validation; the dataset is designed for electrolytes) | [U9] Levine 2025; [U8] Wood 2025; [E2] Kumar 2026; [E3] Chen Y 2026 |
| **SevenNet-0** (inorganic-trained) | Universal, fine-tuned | LiPF6 and LiFSI in 20 carbonate, ether and ester solvents: solvation, density, transport. Fine-tuned on DMC only | Zero-shot coverage of every element in the electrolyte. The analysis indicates generalisation rather than memorisation. Cheap fine-tuning (stress MAE 2.78 → 0.57 kbar) | Density errors: −3 to +7 % for cyclic solvents and +9 to +15 % for linear ones. After fine-tuning on DMC, linear solvents agree with experiment but others remain off. SevenNet-OMat underestimated Na-electrolyte densities and gave unstable runs [E2] | **Emerging** (one dedicated study plus one comparative study) | [E1] Ju 2025; [E2] Kumar 2026 |
| **MACE-MP-0 / MPA-0 / OMAT** (as is or fine-tuned) | Universal, fine-tuned | Paper showcases: water, solvent mixtures, aqueous interfaces, molten salts, RTILs, electrode–electrolyte interface. Molten LiF viscosity and melting point out of the box. A 21 m LiTFSI water-in-salt electrolyte, comparing foundation, fine-tuned and from-scratch models. Reference point for ionic-liquid MLFFs | Covers every element in common salts and solvents. Stable MD. A good start for fine-tuning: fine-tuning beat training from scratch for data efficiency and for hard-to-sample short Li⁺–Li⁺ distances [E4] | Trained only on inorganic crystals, so zero-shot liquid structure and density are not reliable. Pretrained MPA-0 and OMAT-0 gave IL configurations different from a trained MACE [E15]. Depending on the functional, an empirical dispersion correction can make results worse [E4]. Short-range | **Moderate** (showcases plus several independent 2024–26 studies) | [U3] Batatia 2025; [E4] Brugnoli 2026; [E5] Devereux 2024 |
| **MACE-OFF / MACELES-OFF** | Universal (organic, SPICE data) | Neat organic solvents and water: density, heat of vaporisation, RDFs. MACELES-OFF adds latent-Ewald electrostatics, which improves bulk liquids and dipoles | Molecular hybrid-DFT data. Transferable across organic liquids | Elements limited to H, C, N, O, F, P, S, Cl, Br, I: **no Li, Na or K**, so it cannot model salt-containing battery electrolytes. MACE-OFF is short-range | **Thin for electrolytes** (solvent-only evidence) | [U12] Kovács 2025; [E30] Kim D 2025 |
| **BAMBOO** | Pretrained on a single class of systems (liquid electrolytes; ByteDance) | Density, viscosity and ionic conductivity across many Li-salt/solvent combinations for electrolyte design | Physics-inspired equivariant transformer. Ensemble knowledge distillation reduces MD noise. A "density alignment" step fits to experiment, giving an average density error of 0.01 g cm⁻³ | Density alignment uses experimental data, so density is not predicted purely ab initio. Limited to the species it was trained on (>15 chemical species). Applications come mostly from the developers | **Emerging/Moderate** (high-profile; ~100 Crossref citations, but few independent applications found) | [E6] Gong 2025 |

### B2. System-specific architectures (trained per system)

| Model | Type | Used for | Why it fits | Limitation | Evidence of use | Key papers |
|---|---|---|---|---|---|---|
| **DeePMD / Deep Potential** (incl. DPLR) | Trained per system | Water phase diagram (SCAN). Salt solutions (NaCl, KCl, NaBr): salt is not equivalent to pressure. Ion-specific anomalous water diffusion (NaCl vs CsI). Water-in-salt (LiTFSI) redox levels and reductive stability. Molten LiF and FLiBe thermophysical and transport properties. Early SEI chemistry in LiTFSI/DMC. DPLR adds Wannier-centroid long-range electrostatics | Scalable and mature with active learning (DP-GEN). Can be trained to SCAN or hybrid-DFT data. Large community in water and molten-salt work | Short-range in its standard form. DPLR needs Wannier centres and its examples are water and NaCl crystal; electrolyte applications of DPLR are rare. For the same reference theory, MACE gave better NaCl-water diffusion [E25] and better ionic-liquid density and diffusion [E15] | **Strong for water, aqueous electrolytes and molten salts. Moderate for organic carbonate electrolytes** | [E21] Zhang L 2021; [E22] Zhang C 2022; [E23] Avula 2023; [E24] Wang F 2023; [E11] Rodriguez 2021 |
| **HDNNP / committee NNP (C-NNP)**, incl. charge-aware variants (QRNN) | Trained per system | Water: van der Waals interactions set the density maximum; ab initio thermodynamics and melting of H2O and D2O. Aqueous NaOH proton transfer. NaCl ion pairing at MP2 and RPA level. Automated workflow for aqueous systems. LiPF6 in carbonates (density, viscosity, diffusivity) with a charge-recursive NN | Long history in water. Committee disagreement drives active learning. Can be trained on correlated-wavefunction (MP2, RPA) data. Charge-aware versions handle ions | Symmetry-function descriptors scale poorly with the number of species. Organic-electrolyte evidence is a single industrial study (QRNN). No 4G-HDNNP application to liquid electrolytes was found | **Strong for water and aqueous systems. Thin for organic electrolytes** | [E16] Morawietz 2016; [E17] Cheng 2019; [E18] Schran 2021; [E19] O'Neill 2024; [E7] Dajnowicz 2022 |
| **MACE** (bespoke or fine-tuned) | Trained per system | Molten chlorides with 11 cations (SuperSalt; density, thermal expansion, heat capacity, Bayesian composition optimisation). Ionic liquids PYR14BF4 and LiTFSI/PYR14TFSI. Anomalous water diffusion in NaCl and CsI solutions. Water-in-salt LiTFSI. Reactive SEI on Li metal in EC/DMC | High data efficiency. Smooth and stable MD. Can start from a foundation model and be fine-tuned | Short-range (no dielectric or long-range physics without add-ons such as LES). Slower than DP or MTP | **Moderate and growing fast** (2024–26; several groups) | [E10] Shen 2025; [E15] Park 2025; [E25] Ciacchi 2026; [E4] Brugnoli 2026 |
| **GAP** | Trained per system | Molten NaCl: 1000 training configurations, MAE 1.5 meV/atom, structure factor and diffusion agree with experiment. EC/EMC binary solvent, addressing the gap between intra- and intermolecular energy scales | Data-efficient. Kernel variance available for active learning. Allows an explicit intra/inter treatment | Slower than NN models. Molecular liquids are hard to keep stable as liquids (see the intra/inter discussion in [E8]) | **Moderate/Thin** (a handful of papers) | [E9] Tovey 2020; [E8] Magdău 2023 |
| **NequIP / Allegro** | Trained per system | Ionic liquids: models transferable across mixture compositions from ~200 DFT frames, checked against a newly synthesised IL | Equivariant, so data-efficient. Allegro scales well | Short-range. One main study | **Thin/Moderate** | [E14] Goodwin 2024 |
| **Long-range-aware add-ons**: LES (CACE-LR, MACELES), MTP with electrostatics | Trained per system / augmentation | LES benchmarks cover ionic liquids, electrolyte solutions and electrolyte/solid interfaces. MTP with fixed or environment-dependent charges plus active learning for EC, EMC and LiPF6 solutions | Learns latent charges from energies and forces only, recovering dipoles and Born effective charges. Can be added to MACE, NequIP, CACE or CHGNet | New (2025). Applications so far come mostly from the developers. The MTP electrolyte work is a preprint | **Emerging/Thin** | [E28] Cheng 2025; [E29] King 2025; [E30] Kim D 2025; [E31] Chalykh 2025 |

**Notes for Area B**
- **Considered and excluded (no evidence, or not applicable):**
  - AIMNet2 [U13]: 14 elements (H, B, C, N, O, F, Si, P, S, Cl, As, Se, Br, I), no Li/Na; no electrolyte application found.
  - SO3LR [U14]: trained on 8 elements (H, C, N, O, F, P, S, Cl); the only solvent simulation is pure water, and the authors list ions as future work.
  - PET-MAD [U15]: water PIMD showcase only.
  - DPA-2/DPA-3: an "Electrolyte" dataset is listed in DPA-2 pretraining (OpenLAM report, not peer-reviewed), but no application papers were found.
  - CHGNet, M3GNet and 4G-HDNNP: no liquid-electrolyte applications found.
  - Orb-OMat: poor Na-electrolyte densities (R² ≈ 0.45) and some unstable runs [E2].
- **Other ionic-liquid model:** NeuralIL, a JAX-based NN force field [E13]. It is one study, so evidence is thin.
- **Size of the molten-salt literature:** SuperSalt counts "38 separate papers since 2021 fitting MLIPs to chloride salts" [E10]. The architectures used in those papers were not tallied here. An MTP FLiBe study (Attarian 2022) is cited there but was not checked.
- **Reviews to cite for the area:**
  - Yao et al., Chem. Rev. 2022 [R1] (liquid electrolytes: classical, AIMD and MLMD)
  - Omranpour et al., JCP 2024 [R3] (water and aqueous systems with MLPs)
  - Banchode et al., JPCM 2026 [E32] (MLPs for solvation)

---

## Crossref citation counts (all fields, 2026-12-20)

These are general-adoption signals, not counts of battery or electrolyte use.

| Paper | Crossref cited-by |
|---|---|
| Behler & Parrinello 2007 (HDNNP) | 4932 |
| Bartók 2010 (GAP) | 3084 |
| Zhang L 2018 PRL (DeePMD) / Wang H 2018 CPC (DeePMD-kit) | 2307 / 2230 |
| Batzner 2022 (NequIP) | 2100 |
| Shapeev 2016 (MTP) | 1550 |
| Deng 2023 (CHGNet) / Chen & Ong 2022 (M3GNet) | 1151 / 1150 |
| Drautz 2019 (ACE) | 1016 |
| Musaelian 2023 (Allegro) | 790 |
| Batatia 2025 JCP (MACE-MP-0; arXiv citations not counted) | 573 |
| Ko 2021 (4G-HDNNP) | 525 |
| Kovács 2025 (MACE-OFF) | 313 |
| Park 2024 (SevenNet) | 297 |
| Zhang L 2022 (DPLR) | 249 |
| Zhang D 2024 (DPA-2) | 190 |
| Anstine 2025 (AIMNet2) | 172 |
| Qi 2021 (MTP for Li conductors) | 113 |
| Gong 2025 (BAMBOO) | 104 |

---

## Weak or unverifiable points

1. **Rankings of universal MLIPs disagree between benchmarks.**
   - MatterSim is best in Du 2025 [R6].
   - Orb-v3 has the best barriers and GRACE-OMAT the best diffusivity in Guo 2026 [R7].
   - eqV2-OMat is best in Aghoghovbia 2026 [R9].
   - MACE-MP-0 has the lowest overall barrier MAE in Bheemaguli 2026 [R8].

   No single "best universal MLIP for batteries" claim is supported.
2. **Bheemaguli 2026 figures** (>82 % classification, >71 % better NEB images, the model list) come from the abstract and a search summary, not from reading the full text.
3. **Architectures confirmed only indirectly:**
   - Wang F 2023: DeePMD, inferred from how Brugnoli 2026 cites it.
   - Rodriguez 2021: "deep learning potentials", taken as DeePMD from a search snippet.
   - Lam 2021: NN potential; architecture not confirmed, so not used in the tables.
   - Winter 2023: PaiNN, inferred from acknowledgements.
   - Ding 2025: Allegro is from earlier notes; the abstract says only "deep equivariant NN potentials".
4. **Preprints that are not peer-reviewed:** Kumar 2026 (UMA-OMol electrolytes), Kabakibo 2026, Adekoya-Olowofela 2026, Shah 2026, Ding 2025, Ciacchi 2026, Park 2025, Chalykh 2025, Devereux 2024.
5. **Fragapane & Deringer 2026 (LiPS-25)** is verified bibliographically. Which models it tests, and the claim that OMat24-pretrained models fine-tune best, were not confirmed, so neither is used.
6. **"Widely used" for BAMBOO, DPA-SSE, LES and OMol25-trained models** rests on high-profile papers and a few studies, not on broad independent adoption.

---

## References

Status: **VERIFIED** means title, first author, journal, volume, pages/article number and year match Crossref (DOI) or arXiv (ID). Where Crossref's online year differs from the volume year, both are given.

### Reviews, benchmarks and datasets
- [R1] Yao, N. et al. Applying classical, ab initio, and machine-learning molecular dynamics simulations to the liquid electrolyte for rechargeable batteries. *Chem. Rev.* **122**, 10970–11021 (2022). doi:10.1021/acs.chemrev.1c00904. **VERIFIED**
- [R2] Dutra, A. C. C. et al. Understanding solid-state battery electrolytes using atomistic modelling and machine learning. *Nat. Rev. Mater.* **10**, 566–583 (2025). doi:10.1038/s41578-025-00817-y. **VERIFIED**
- [R3] Omranpour, A. et al. Perspective: Atomistic simulations of water and aqueous systems with machine learning potentials. *J. Chem. Phys.* **160**, 170901 (2024). doi:10.1063/5.0201241. **VERIFIED**
- [R4] Riebesell, J. et al. A framework to evaluate machine learning crystal stability predictions (Matbench Discovery). *Nat. Mach. Intell.* **7**, 836–847 (2025). doi:10.1038/s42256-025-01055-1. **VERIFIED**
- [R5] Deng, B. et al. Systematic softening in universal machine learning interatomic potentials. *npj Comput. Mater.* **11**, 9 (2025). doi:10.1038/s41524-024-01500-6. **VERIFIED**
- [R6] Du, H. et al. Assessment and application of universal machine learning interatomic potentials in solid-state electrolyte research. *ACS Mater. Lett.* **7**, 3403–3412 (2025). doi:10.1021/acsmaterialslett.5c00336. Preprint: arXiv:2502.09970, titled "Universal Machine Learning Interatomic Potentials are Ready for Solid Ion Conductors". **VERIFIED**
- [R7] Guo, X. et al. Benchmarking universal machine learning interatomic potentials for alkali-ion battery kinetics. *ACS Mater. Lett.* **8**, 1891–1899 (2026). doi:10.1021/acsmaterialslett.6c00134. Preprint: arXiv:2601.10938. **VERIFIED**
- [R8] Bheemaguli, A. K. et al. Evaluation of foundational machine learned interatomic potentials for migration barrier predictions. *Digital Discovery* **5**, 1809–1819 (2026). doi:10.1039/D5DD00534E. Preprint: arXiv:2512.03642. **VERIFIED** (bibliographic; full text not read)
- [R9] Aghoghovbia, … et al. Probing machine learning interatomic potentials on ion transport properties. *Adv. Intell. Discov.* e70143 (2026). doi:10.1002/aidi.70143. Crossref gives no volume. **VERIFIED**
- [R10] Fragapane, N. L. & Deringer, V. L. Li–P–S electrolyte materials as a benchmark for machine-learned interatomic potentials. *J. Chem. Theory Comput.* **22**, 3646–3659 (2026). doi:10.1021/acs.jctc.5c02006. Preprint: arXiv:2511.16569. **VERIFIED**
- [R11] Kabakibo, D. S. et al. A comparative study of molecular dynamics approaches for simulating ionic conductivity in solid lithium electrolytes. arXiv:2603.28012 (2026). **VERIFIED** (arXiv; preprint)
- [R12] Gurwell, C. A. et al. Experimental validation of universal machine learning interatomic potentials for lithium-ion dynamics in solid electrolytes via 7Li NMR. *J. Mater. Chem. A* **14**, 50300–50317 (2026). doi:10.1039/D6TA03615E. **VERIFIED** (bibliographic only)
- [R13] Choyal, V. et al. Constructing and evaluating machine-learned interatomic potentials for Li-based disordered rocksalts. *J. Chem. Theory Comput.* **20**, 4844–4856 (2024). doi:10.1021/acs.jctc.4c00039. **VERIFIED**
- [R14] Zuo, Y. et al. Performance and cost assessment of machine learning interatomic potentials. *J. Phys. Chem. A* **124**, 731–745 (2020). doi:10.1021/acs.jpca.9b08723. **VERIFIED**

### Universal and pretrained models
- [U1] Chen, C. & Ong, S. P. A universal graph deep learning interatomic potential for the periodic table. *Nat. Comput. Sci.* **2**, 718–728 (2022). doi:10.1038/s43588-022-00349-3. **VERIFIED**
- [U2] Deng, B. et al. CHGNet as a pretrained universal neural network potential for charge-informed atomistic modelling. *Nat. Mach. Intell.* **5**, 1031–1041 (2023). doi:10.1038/s42256-023-00716-3. **VERIFIED**
- [U3] Batatia, I. et al. A foundation model for atomistic materials chemistry. *J. Chem. Phys.* **163**, 184110 (2025). doi:10.1063/5.0297006. Preprint: arXiv:2401.00096. **VERIFIED**
- [U4] Park, Y. et al. Scalable parallel algorithm for graph neural network interatomic potentials in molecular dynamics simulations (SevenNet). *J. Chem. Theory Comput.* **20**, 4857–4868 (2024). doi:10.1021/acs.jctc.4c00190. **VERIFIED**
- [U5] Yang, H. et al. MatterSim: a deep learning atomistic model across elements, temperatures and pressures. arXiv:2405.04967 (2024). **VERIFIED** (arXiv)
- [U6] Neumann, M. et al. Orb: a fast, scalable neural network potential. arXiv:2410.22570 (2024). Rhodes, B. et al. Orb-v3: atomistic simulation at scale. arXiv:2504.06231 (2025). **VERIFIED** (arXiv)
- [U7] Barroso-Luque, L. et al. Open Materials 2024 (OMat24) inorganic materials dataset and models. arXiv:2410.12771 (2024). **VERIFIED** (arXiv)
- [U8] Wood, B. M. et al. UMA: a family of universal models for atoms. arXiv:2506.23971 (2025). **VERIFIED** (arXiv)
- [U9] Levine, D. S. et al. The Open Molecules 2025 (OMol25) dataset, evaluations, and models. arXiv:2505.08762 (2025). **VERIFIED** (arXiv)
- [U10] Zhang, D. et al. DPA-2: a large atomic model as a multi-task learner. *npj Comput. Mater.* **10**, 293 (2024). doi:10.1038/s41524-024-01493-2. **VERIFIED**
- [U11] Wang, R. et al. A pre-trained deep potential model for sulfide solid electrolytes with broad coverage and high accuracy. *npj Comput. Mater.* **11**, 266 (2025). doi:10.1038/s41524-025-01764-6. **VERIFIED**
- [U12] Kovács, D. P. et al. MACE-OFF: short-range transferable machine learning force fields for organic molecules. *J. Am. Chem. Soc.* **147**, 17598–17611 (2025). doi:10.1021/jacs.4c07099. **VERIFIED**
- [U13] Anstine, D. M. et al. AIMNet2: a neural network potential to meet your neutral, charged, organic, and elemental-organic needs. *Chem. Sci.* **16**, 10228–10244 (2025). doi:10.1039/D4SC08572H. **VERIFIED**
- [U14] Kabylda, A. et al. Molecular simulations with a pretrained neural network and universal pairwise force fields (SO3LR). *J. Am. Chem. Soc.* **147**, 33723–33734 (2025). doi:10.1021/jacs.5c09558. **VERIFIED**
- [U15] Mazitov, A. et al. PET-MAD as a lightweight universal interatomic potential for advanced materials modeling. *Nat. Commun.* **16**, 10653 (2025). doi:10.1038/s41467-025-65662-7. **VERIFIED**
- [U16] Zhang, D. et al. A graph neural network for the era of large atomistic models (DPA-3). arXiv:2506.01686 (2025). **VERIFIED** (arXiv)
- [U17] Bochkarev, A. et al. Graph atomic cluster expansion for semilocal interactions beyond equivariant message passing (GRACE). *Phys. Rev. X* **14**, 021036 (2024). doi:10.1103/PhysRevX.14.021036. **VERIFIED**
- [U18] Hajibabaei, A. & Kim, K. S. Universal machine learning interatomic potentials: surveying solid electrolytes. *J. Phys. Chem. Lett.* **12**, 8115–8120 (2021). doi:10.1021/acs.jpclett.1c01605. **VERIFIED** (an early SGPR-based "universal" potential for Li SSEs; historical)

### Battery applications
- [A1] Zhong, P. et al. Modeling phase transformations in Mn-rich disordered rocksalt cathodes with machine-learning interatomic potentials. *Phys. Rev. Mater.* **9**, 105404 (2025). doi:10.1103/mk2d-tjyj. **VERIFIED**
- [A2] Lian, J. et al. High-throughput NEB for Li-ion conductor discovery via fine-tuned CHGNet potential. *J. Mater. Chem. A* **13**, 34918–34926 (2025). doi:10.1039/D5TA05355B. **VERIFIED**
- [A3] Chen, C. et al. Accelerating computational materials discovery with machine learning and cloud high-performance computing: from large-scale screening to experimental validation. *J. Am. Chem. Soc.* **146**, 20009–20018 (2024). doi:10.1021/jacs.4c03849. **VERIFIED** (M3GNet's role is from the Microsoft/PNNL description and arXiv:2401.04070)
- [A4] Maevskiy, A. et al. Predicting ionic conductivity in solids from the machine-learned potential energy landscape. *Phys. Rev. Research* **7**, 023167 (2025). doi:10.1103/physrevresearch.7.023167. **VERIFIED** (M3GNet descriptors and SevenNet MD confirmed in arXiv:2411.06804)
- [A5] Alghamdi, N. et al. Comparing fine-tuning strategies for machine learning force fields in lithium-ion diffusion. *J. Phys.: Energy* **8**, 025013 (2026). doi:10.1088/2515-7655/ae6c5a. Preprint: arXiv:2510.05020, titled "…MACE … Li-ion diffusion in LiF for batteries". **VERIFIED**
- [A6] Adekoya-Olowofela, A. et al. Machine-learned molecular dynamics reveals temperature-dependent solid electrolyte interphase chemistry on lithium metal. arXiv:2612.09268 (2026). **VERIFIED** (arXiv; preprint)
- [A7] Qi, J. et al. Bridging the gap between simulated and experimental ionic conductivities in lithium superionic conductors. *Mater. Today Phys.* **21**, 100463 (2021). doi:10.1016/j.mtphys.2021.100463. **VERIFIED**
- [A8] Ou, Y. et al. Atomistic modeling of bulk and grain boundary diffusion in solid electrolyte Li6PS5Cl using machine-learning interatomic potentials. *Phys. Rev. Mater.* **8**, 115407 (2024). doi:10.1103/PhysRevMaterials.8.115407. **VERIFIED**
- [A9] Li, W.-Q. et al. Enabling accurate modelling of materials for a solid electrolyte interphase in lithium-ion batteries using effective machine learning interatomic potentials. *Mater. Horiz.* **12**, 10770–10781 (2025). doi:10.1039/D5MH01343G. **VERIFIED** (MTP confirmed in the abstract)
- [A10] Huang, J. et al. Deep potential generation scheme and simulation protocol for the Li10GeP2S12-type superionic conductors. *J. Chem. Phys.* **154**, 094703 (2021). doi:10.1063/5.0041849. **VERIFIED**
- [A11] Marcolongo, A. et al. Simulating diffusion properties of solid-state electrolytes via a neural network potential: performance and training scheme. *ChemSystemsChem* **2**, e1900031 (2020; online 2019). doi:10.1002/syst.201900031. **VERIFIED**
- [A12] You, Y. et al. Principal component analysis enables the design of deep learning potential precisely capturing LLZO phase transitions. *npj Comput. Mater.* **10**, 57 (2024). doi:10.1038/s41524-024-01240-7. **VERIFIED**
- [A13] Jiao, J. et al. Self-healing mechanism of lithium in lithium metal. *Adv. Sci.* **9**, 2105574 (2022). doi:10.1002/advs.202105574. **VERIFIED**
- [A14] Shah, S. M. et al. Solvation restructuring accelerates early SEI nucleation in lithium metal batteries. arXiv:2602.05141 (2026). **VERIFIED** (arXiv; preprint)
- [A15] Artrith, N. et al. Constructing first-principles phase diagrams of amorphous LixSi using machine-learning-assisted sampling with an evolutionary algorithm. *J. Chem. Phys.* **148**, 241711 (2018). doi:10.1063/1.5017661. **VERIFIED**
- [A16] Li, W. et al. Study of Li atom diffusion in amorphous Li3PO4 with neural network potential. *J. Chem. Phys.* **147**, 214106 (2017). doi:10.1063/1.4997242. **VERIFIED**
- [A17] Eckhoff, M. et al. Closing the gap between theory and experiment for lithium manganese oxide spinels using a high-dimensional neural network potential. *Phys. Rev. B* **102**, 174102 (2020). doi:10.1103/PhysRevB.102.174102. **VERIFIED**
- [A18] Eckhoff, M. et al. Predicting oxidation and spin states by high-dimensional neural networks: applications to lithium manganese oxide spinels. *J. Chem. Phys.* **153**, 164107 (2020). doi:10.1063/5.0021452. **VERIFIED**
- [A19] Fujikake, S. et al. Gaussian approximation potential modeling of lithium intercalation in carbon nanostructures. *J. Chem. Phys.* **148**, 241714 (2018). doi:10.1063/1.5016317. **VERIFIED**
- [A20] Deringer, V. L. et al. Towards an atomistic understanding of disordered carbon electrode materials. *Chem. Commun.* **54**, 5988–5991 (2018). doi:10.1039/C8CC01388H. **VERIFIED**
- [A21] Huang, J.-X. et al. First-principles study of alkali-metal intercalation in disordered carbon anode materials. *J. Mater. Chem. A* **7**, 19070–19080 (2019). doi:10.1039/C9TA05453G. **VERIFIED**
- [A22] Batzner, S. et al. E(3)-equivariant graph neural networks for data-efficient and accurate interatomic potentials (NequIP). *Nat. Commun.* **13**, 2453 (2022). doi:10.1038/s41467-022-29939-5. **VERIFIED**
- [A23] Musaelian, A. et al. Learning local equivariant representations for large-scale atomistic dynamics (Allegro). *Nat. Commun.* **14**, 579 (2023). doi:10.1038/s41467-023-36329-y. **VERIFIED**
- [A24] Klarbring, J. & Walsh, A. Na vacancy-driven phase transformation and fast ion conduction in W-doped Na3SbS4 from machine learning force fields. *Chem. Mater.* **36**, 9406–9413 (2024). doi:10.1021/acs.chemmater.4c00936. **VERIFIED**
- [A25] Ding, J. et al. Coupled reaction and diffusion governing interface evolution in solid-state batteries. arXiv:2506.10944 (2025). **VERIFIED** (arXiv; preprint)
- [A26] Winter, G. & Gómez-Bombarelli, R. Simulations with machine learning potentials identify the ion conduction mechanism mediating non-Arrhenius behavior in LGPS. *J. Phys. Energy* **5**, 024004 (2023). doi:10.1088/2515-7655/acbbef. **VERIFIED**
- [A27] Staacke, C. G. et al. On the role of long-range electrostatics in machine-learned interatomic potentials for complex battery materials. *ACS Appl. Energy Mater.* **4**, 12562–12569 (2021). doi:10.1021/acsaem.1c02363. **VERIFIED**

### Electrolyte applications and long-range methods
- [E1] Ju, S. et al. Application of pretrained universal machine-learning interatomic potential for physicochemical simulation of liquid electrolytes in Li-ion batteries. *Digital Discovery* **4**, 1544–1559 (2025). doi:10.1039/D5DD00025D. Preprint: arXiv:2501.05211. **VERIFIED**
- [E2] Kumar, N. et al. Prediction and experimental verification of electrolyte solvation structure from an OMol25-trained interatomic potential. arXiv:2603.20183 (2026). **VERIFIED** (arXiv; preprint)
- [E3] Chen, Y. et al. Benchmarking foundation potentials against quantum chemistry methods for predicting molecular redox potentials. *Precis. Chem.* **4**, 612–621 (2026). doi:10.1021/prechem.5c00258. Preprint: arXiv:2510.24063. **VERIFIED**
- [E4] Brugnoli, L. et al. Overcoming sampling limitations using machine-learned interatomic potentials: the case of water-in-salt electrolytes. *J. Chem. Theory Comput.* **22**, 9927–9939 (2026). doi:10.1021/acs.jctc.6c00579. Preprint: arXiv:2603.22099. **VERIFIED**
- [E5] Devereux, H. L. et al. Performance of the MACE-MP-0 potential for calculating viscosity in LiF molten salt. arXiv:2410.23679 (2024). **VERIFIED** (arXiv; no journal version found)
- [E6] Gong, S. et al. A predictive machine learning force-field framework for liquid electrolyte development (BAMBOO). *Nat. Mach. Intell.* **7**, 543–552 (2025). doi:10.1038/s42256-025-01009-7. Preprint: arXiv:2404.07181. **VERIFIED**
- [E7] Dajnowicz, S. et al. High-dimensional neural network potential for liquid electrolyte simulations. *J. Phys. Chem. B* **126**, 6271–6280 (2022). doi:10.1021/acs.jpcb.2c03746. **VERIFIED**
- [E8] Magdău, I.-B. et al. Machine learning force fields for molecular liquids: ethylene carbonate/ethyl methyl carbonate binary solvent. *npj Comput. Mater.* **9**, 146 (2023). doi:10.1038/s41524-023-01100-w. **VERIFIED** (GAP confirmed by the data record, doi:10.5281/zenodo.8043753)
- [E9] Tovey, S. et al. DFT accurate interatomic potential for molten NaCl from machine learning. *J. Phys. Chem. C* **124**, 25760–25768 (2020). doi:10.1021/acs.jpcc.0c08870. **VERIFIED**
- [E10] Shen, C. et al. SuperSalt: equivariant neural network force fields for multicomponent molten salts system. *Nat. Commun.* **16**, 7280 (2025). doi:10.1038/s41467-025-62450-1. **VERIFIED** (MACE confirmed in the methods of arXiv:2412.19353)
- [E11] Rodriguez, A. et al. Thermodynamic and transport properties of LiF and FLiBe molten salts with deep learning potentials. *ACS Appl. Mater. Interfaces* **13**, 55367–55379 (2021). doi:10.1021/acsami.1c17942. **VERIFIED** (that it is DeePMD is from a secondary source)
- [E12] Lam, S. T. et al. Modeling LiF and FLiBe molten salts with robust neural network interatomic potential. *ACS Appl. Mater. Interfaces* **13**, 24582–24592 (2021). doi:10.1021/acsami.1c00604. **VERIFIED** (bibliographic; architecture not checked; not used in the tables)
- [E13] Montes-Campos, H. et al. A differentiable neural-network force field for ionic liquids. *J. Chem. Inf. Model.* **62**, 88–101 (2022; online 2021). doi:10.1021/acs.jcim.1c01380. **VERIFIED**
- [E14] Goodwin, Z. A. H. et al. Transferability and accuracy of ionic liquid simulations with equivariant machine learning interatomic potentials. *J. Phys. Chem. Lett.* **15**, 7539–7547 (2024). doi:10.1021/acs.jpclett.4c01942. **VERIFIED** (NequIP and Allegro confirmed in arXiv:2403.01980)
- [E15] Park, A. et al. Ionic liquid molecular dynamics simulation with machine learning force fields: DPMD and MACE. arXiv:2503.18249 (2025). **VERIFIED** (arXiv; no journal version found)
- [E16] Morawietz, T. et al. How van der Waals interactions determine the unique properties of water. *Proc. Natl Acad. Sci. USA* **113**, 8368–8373 (2016). doi:10.1073/pnas.1602375113. **VERIFIED**
- [E17] Cheng, B. et al. Ab initio thermodynamics of liquid and solid water. *Proc. Natl Acad. Sci. USA* **116**, 1110–1115 (2019). doi:10.1073/pnas.1815117116. **VERIFIED**
- [E18] Schran, C. et al. Machine learning potentials for complex aqueous systems made simple. *Proc. Natl Acad. Sci. USA* **118**, e2110077118 (2021). doi:10.1073/pnas.2110077118. **VERIFIED**
- [E19] O'Neill, N. et al. To pair or not to pair? Machine-learned explicitly-correlated electronic structure for NaCl in water. *J. Phys. Chem. Lett.* **15**, 6081–6091 (2024). doi:10.1021/acs.jpclett.4c01030. **VERIFIED** (C-NNP confirmed in arXiv:2311.01527)
- [E20] Hellström, M. & Behler, J. Concentration-dependent proton transfer mechanisms in aqueous NaOH solutions: from acceptor-driven to donor-driven and back. *J. Phys. Chem. Lett.* **7**, 3302–3306 (2016). doi:10.1021/acs.jpclett.6b01448. **VERIFIED**
- [E21] Zhang, L. et al. Phase diagram of a deep potential water model. *Phys. Rev. Lett.* **126**, 236001 (2021). doi:10.1103/PhysRevLett.126.236001. **VERIFIED**
- [E22] Zhang, C. et al. Dissolving salt is not equivalent to applying a pressure on water. *Nat. Commun.* **13**, 822 (2022). doi:10.1038/s41467-022-28538-8. **VERIFIED**
- [E23] Avula, N. V. S. et al. Understanding the anomalous diffusion of water in aqueous electrolytes using machine learned potentials. *J. Phys. Chem. Lett.* **14**, 9500–9507 (2023). doi:10.1021/acs.jpclett.3c02112. **VERIFIED**
- [E24] Wang, F. et al. Switching of redox levels leads to high reductive stability in water-in-salt electrolytes. *J. Am. Chem. Soc.* **145**, 4056–4064 (2023). doi:10.1021/jacs.2c11793. **VERIFIED**
- [E25] Ciacchi, M. et al. Ion-specific anomalous water diffusion in aqueous electrolytes: a machine-learned many-body force field study with MACE. arXiv:2604.13659 (2026). **VERIFIED** (arXiv; preprint)
- [E26] Zhang, L. et al. A deep potential model with long-range electrostatic interactions (DPLR). *J. Chem. Phys.* **156**, 124107 (2022). doi:10.1063/5.0083669. **VERIFIED**
- [E27] Ko, T. W. et al. A fourth-generation high-dimensional neural network potential with accurate electrostatics including non-local charge transfer. *Nat. Commun.* **12**, 398 (2021). doi:10.1038/s41467-020-20427-2. **VERIFIED**
- [E28] Cheng, B. Latent Ewald summation for machine learning of long-range interactions. *npj Comput. Mater.* **11**, 80 (2025). doi:10.1038/s41524-025-01577-7. **VERIFIED**
- [E29] King, D. S. et al. Machine learning of charges and long-range interactions from energies and forces. *Nat. Commun.* **16**, 8763 (2025). doi:10.1038/s41467-025-63852-x. **VERIFIED**
- [E30] Kim, D. et al. A universal augmentation framework for long-range electrostatics in machine learning interatomic potentials (MACELES-OFF). *J. Chem. Theory Comput.* **21**, 12709–12724 (2025). doi:10.1021/acs.jctc.5c01400. Preprint: arXiv:2507.14302. **VERIFIED**
- [E31] Chalykh, O. et al. Active learning and explicit electrostatics enable accurate modeling of electrolytes. arXiv:2510.03479 (2025). **VERIFIED** (arXiv; preprint)
- [E32] Banchode, R. et al. Machine-learned potentials for solvation modeling. *J. Phys.: Condens. Matter* **38**, 013002 (2026; online 2025). doi:10.1088/1361-648X/ae2177. **VERIFIED**
- [E33] Zhang, L. et al. Deep potential molecular dynamics: a scalable model with the accuracy of quantum mechanics. *Phys. Rev. Lett.* **120**, 143001 (2018). doi:10.1103/PhysRevLett.120.143001. **VERIFIED**

### Method papers (citation-count table only)
- Behler, J. & Parrinello, M. *Phys. Rev. Lett.* **98**, 146401 (2007). doi:10.1103/PhysRevLett.98.146401. **VERIFIED**
- Bartók, A. P. et al. *Phys. Rev. Lett.* **104**, 136403 (2010). doi:10.1103/PhysRevLett.104.136403. **VERIFIED**
- Shapeev, A. V. *Multiscale Model. Simul.* **14**, 1153–1173 (2016). doi:10.1137/15M1054183. **VERIFIED**
- Drautz, R. *Phys. Rev. B* **99**, 014104 (2019). doi:10.1103/PhysRevB.99.014104. **VERIFIED**
- Wang, H. et al. DeePMD-kit. *Comput. Phys. Commun.* **228**, 178–184 (2018). doi:10.1016/j.cpc.2018.03.016. **VERIFIED**
