# Running trained MLIPs inside MD engines — verified deployment notes

Research date: **2026-12-20**. Every command, flag, file extension and input line below was copied from an
official doc page, an official repository README/doc source, or (where stated) read directly from the
released package source code. I did not install or run any of the software.

**Confidence legend** (given per item):
- **High**: copied verbatim from official docs or the released source, and consistent across sources.
- **Medium**: documented, but the docs are older than the code, disagree with each other, or describe a branch that is not yet a release.
- **Low / unverified**: inferred, or not stated in any doc I could reach. Each of these is labelled explicitly.

Snippets marked **[verbatim]** are copied from the cited page. Snippets marked **[assembled]** I put together
from documented signatures or options. They are not copied from a page, and they are labelled where they appear.

---

## 0. Version snapshot (what the docs below describe)

| Software | Version checked | Source of version |
|---|---|---|
| LAMMPS | feature release **13 Nov 2026** (docs.lammps.org); stable docs **30 Sep 2026**; `develop` = "13 Nov 2026 Development" | docs.lammps.org page titles; `src/version.h` on `develop` |
| mace-torch | **0.3.17** (PyPI, 2026-10-27); MACE docs site builds as "mace 0.3.13" | PyPI JSON; `mace/__version__.py`; mace-docs title |
| nequip / nequip-allegro | **0.19.2** (2026-11-16) / **0.8.3** (2026-05-29) | PyPI JSON |
| pair_nequip_allegro | README on `main`: requires LAMMPS ≥ **patch_10Sep2025** | README |
| deepmd-kit | **3.2.1** (2026-12-09). Docs read at git tag `v3.2.1` | PyPI JSON; GitHub tag |
| python-ace (pacemaker) | **0.4.0** (2026-10-31) | PyPI JSON |
| sevenn | **0.13.0** (docs title "SevenNet 0.13.0") | PyPI JSON; readthedocs title |
| openmmml (OpenMM-ML) | **1.9** (2026-12-08) | PyPI JSON (sdist inspected) |
| OpenMM | **8.6.1** (PyPI 2026-09-24; conda-forge 8.6.1) | PyPI / anaconda API |
| openmm-torch | PyPI `openmmtorch` **1.5**; conda-forge `openmm-torch` **1.5.1** | PyPI / anaconda API |
| GROMACS | **2026.4** manual (conda-forge latest 2026.3) | manual.gromacs.org title |
| i-PI | PyPI `ipi` **3.3.1** (2026-10-17). The old PyPI name `i-pi` stops at 2.4.1 | PyPI JSON |
| CP2K | released **2026.2**; trunk manual built 2026-12-20 | manual.cp2k.org; conda-forge |
| ASE | **3.30.0** (2026-11-27); docs now at docs.ase-lib.org | PyPI; docs |
| TorchSim (`torch-sim-atomistic`) | **0.8.0** (2026-12-16) | PyPI |
| JAX-MD | **0.2.29** (2026-06-10) | PyPI |

---

## 0b. Cross-cutting concept: the four ways an MLIP gets into LAMMPS

1. **A pair style in the official LAMMPS source**: `pair_style pace` (ML-PACE), `pair_style quip` (ML-QUIP), and `pair_style mliap` (ML-IAP).
2. **An external pair style patched into the LAMMPS source tree**: `pair_nequip_allegro` (`patch_lammps.sh`), SevenNet `e3gnn` (`sevenn patch_lammps`), MTP `pair_style mlip` (`install.sh`), and DeePMD-kit "built-in mode" (`include(.../builtin.cmake)`).
3. **A runtime plugin** loaded with the LAMMPS `plugin` command: DeePMD-kit plugin mode (`plugin load libdeepmd_lmp.so`), or ML-PACE built as a plugin.
4. **ML-IAP "unified" with KOKKOS + Python**: `pair_style mliap unified <file>.pt 0`. LAMMPS calls a Python object, a subclass of `lammps.mliap.mliap_unified_abc.MLIAPUnified`, which must implement `compute_forces`, `compute_descriptors` and `compute_gradients`. MACE, NequIP/Allegro and SevenNet all now ship exporters for this route.

**Ghost atoms and message passing (MP).** In LAMMPS spatial decomposition each rank owns *local* atoms and keeps copies of *ghost* atoms within the communication cutoff.
- A strictly local model (ACE, DeePMD se_e2_a, Allegro, GAP, MTP) needs only one cutoff of ghosts.
- An MP model with *L* layers would need ghosts out to *L × r_cut* if the ghosts were treated as independent graph nodes.
- The KOKKOS ML-IAP coupling offers `forward_exchange` / `reverse_exchange`. These copy per-layer node features from owned atoms to their ghost images and sum gradients back again. One cutoff's worth of ghosts is then enough at every layer.
- This is defined in `src/KOKKOS/mliap_unified_couple_kokkos.pyx` (verified: `def forward_exchange(self, copy_from, copy_to, vec_len)` and `def reverse_exchange(...)`). It supports both float32 and float64 buffers.
- **The non-KOKKOS ML-IAP coupling has no `forward_exchange`.** The MACE 0.3.17 wrapper raises an error for models with more than one interaction layer unless LAMMPS was built with KOKKOS. Its error text reads: *"rebuild LAMMPS with -D PKG_KOKKOS=yes and run it with '-k on -sf kk', or export a single-layer model."*
- NVIDIA's technical blog (Smith, Bettencourt, Pellegrini, Glines, Kucukbenli, 20 Oct 2025) describes this mechanism. It states that ML-IAP-Kokkos needs **LAMMPS patch_10Sep2025 or later**, and that all data passed between the interface and LAMMPS is fp64. This is a blog post, not a peer-reviewed paper.

LAMMPS rules that apply to all ML-IAP use (from `pair_mliap.rst` and `pair_mliap.cpp`, develop):
- `pair_style mliap` requires **`newton pair on`**. The source errors with "Pair style mliap requires newton pair on".
- The ML-IAP package requires the ML-SNAP package.
- `mliappy`/`unified` require the PYTHON package and `cythonize`, and Python ≥ 3.9.
- The ML-IAP KOKKOS styles require `KOKKOS_PREC=double` (the default). For that reason `kokkos-packages.cmake` does *not* enable ML-IAP; add `-D PKG_ML-IAP=on` yourself.
- The traditional `make` build cannot build ML-IAP with Python (changed 10Sep2025); use CMake.

KOKKOS defaults on GPUs (`package.rst`): `neigh = full, newton = off, comm = device, ...`. The ML-IAP routes therefore have to override these with `-pk kokkos newton on neigh half`.

---

## 1. LAMMPS + MACE

### 1a. ML-IAP "unified" route (current; recommended for GPUs)

**(a) Export.** The `mace_create_lammps_model` console script is defined in `setup.cfg` as `mace.cli.create_lammps_model:main`. The docs call it as `python mace/cli/create_lammps_model.py`; the two are the same code. The `argparse` options in 0.3.17 source are:
- `model_path` (positional)
- `--head` (default None; prompts interactively if the model has several heads)
- `--dtype` (default `float64`; `float32` allowed, with a printed warning about loss of precision)
- `--format` (default **`libtorch`**; `mliap` selects the new route)

With `--format mliap` the script converts the model to cuEquivariance (`run_e3nn_to_cueq`), wraps it in `LAMMPS_MLIAP_MACE`, and calls `torch.save` to write **`<model>-mliap_lammps.pt`**.

[verbatim, mace-docs `guide/lammps_mliap`]
```bash
python mace/cli/create_lammps_model.py your_trained_model.model --format=mliap
# -> your_trained_model.model-mliap_lammps.pt
```
Equivalent [assembled from setup.cfg entry point + argparse]:
```bash
mace_create_lammps_model my.model --format=mliap --dtype=float32 --head=Default
```
The docs warn that the conversion must be run *on a GPU, ideally the same architecture as used for inference*.

Python dependencies [verbatim]: `pip install cuequivariance-torch`, `pip install cuequivariance`, `pip install cuequivariance-ops-torch-cu12` (or cu11), plus a `cupy-cuda12x` matching your CUDA. The docs also recommend `torch<=2.5.0` "to avoid new model loading warnings". That advice is probably stale given torch 2.10 deprecations; the export script sets `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1` itself.

**(b) LAMMPS build** [verbatim, mace-docs]:
```bash
cp ../cmake/presets/kokkos-cuda.cmake ./
# Edit kokkos-cuda.cmake to set the correct architecture
cmake -C kokkos-cuda.cmake \
  -D CMAKE_BUILD_TYPE=Release \
  -D CMAKE_INSTALL_PREFIX=$(pwd) \
  -D BUILD_MPI=ON \
  -D PKG_ML-IAP=ON \
  -D PKG_ML-SNAP=ON \
  -D MLIAP_ENABLE_PYTHON=ON \
  -D PKG_PYTHON=ON \
  -D BUILD_SHARED_LIBS=ON \
  ../cmake
make -j 8
make install-python
```
The MACE docs still say "The ML-IAP interface requires the `develop` branch of LAMMPS". That is stale: the NVIDIA blog gives patch_10Sep2025 or later. The LAMMPS docs list the KOKKOS presets `kokkos-cuda.cmake`, `kokkos-cuda-nowrapper.cmake`, `kokkos-hip.cmake`, `kokkos-sycl-*.cmake`, `kokkos-openmp.cmake` and `kokkos-serial.cmake`.

**(c) Input** [verbatim, mace-docs]:
```lammps
units         metal
atom_style    atomic
newton        on
read_data     structure.data
pair_style    mliap unified model-mliap_lammps.pt 0
pair_coeff    * * C H O N
timestep      0.0001
fix           1 all nvt temp 300 300 100
run           1000
```
- The trailing `0` is `ghostneigh_flag`: 0 means no neighbours of ghost atoms. MACE relies on the KOKKOS ghost exchange instead.
- The `pair_coeff` element list maps LAMMPS types 1..N to elements, and must be a subset of the model's elements.
- Units: **metal** (Å, eV, ps). Note that the doc's example `timestep 0.0001` is 0.1 fs.

Run [verbatim]:
```bash
lmp -k on g 1 -sf kk -pk kokkos newton on neigh half -in your_input.in
mpirun -np 2 lmp -k on g 2 -sf kk -pk kokkos newton on neigh half -in input.in
```

**(d) Parallel.** The docs say: "For multi-GPU simulations, the standard Kokkos domain decomposition is used." The interface "supports both cuEquivariance acceleration and multi-GPU inference, and atomic virials".
- Ghost features are exchanged per layer through `forward_exchange` (see §0b).
- The plugin "currently only works with Kokkos on GPU acceleration". `MACE_ALLOW_CPU=true` and `MACE_FORCE_CPU=true` exist in code and docs, but are not recommended.
- The docs mark the interface as **beta**.

**(e) Gotchas.**
- The wrapper's cutoff is `rcutfac = 0.5*r_max` (ML-IAP convention: half the cutoff). Element mapping comes from `model.atomic_numbers`.
- One head per exported file. The docs say "Multiple model heads are not currently supported"; the code exports the head chosen with `--head`.
- Precision: the docs say "ML-IAP now supports both single (fp32) and double (fp64) precision"; this is set by `--dtype` at export. Data exchanged with LAMMPS is converted to double for write-back (`.double()` in `_update_lammps_data`).
- Debug environment variables: `MACE_TIME`, `MACE_PROFILE`, `MACE_PROFILE_START/END`.

**(f) Sources.**
- https://mace-docs.readthedocs.io/en/latest/guide/lammps_mliap.html (doc build "mace 0.3.13")
- `mace/cli/create_lammps_model.py` and `mace/calculators/lammps_mliap_mace.py` in the mace-torch **0.3.17** wheel
- https://docs.lammps.org/pair_mliap.html (13 Nov 2026)

**Confidence: High** for commands and inputs. **Medium** for the LAMMPS version requirement (docs say "develop"; the blog says ≥ patch_10Sep2025).

### 1b. Legacy TorchScript route: `pair_style mace` (ACEsuit LAMMPS fork)

[verbatim, mace-docs `guide/lammps`]
```bash
python <mace_repo_dir>/mace/cli/create_lammps_model.py my_mace.model   # -> my_mace.model-lammps.pt
git clone --branch=mace --depth=1 https://github.com/ACEsuit/lammps
# cmake flags (GPU): -D PKG_KOKKOS=ON -D Kokkos_ENABLE_CUDA=ON -D Kokkos_ARCH_AMPERE100=ON -D PKG_ML-MACE=ON -D BUILD_SHARED_LIBS=ON
#   -D CMAKE_PREFIX_PATH=<libtorch>   (docs use libtorch 2.2.0+cu121 for GPU, 1.13.0+cpu for CPU)
```
```lammps
units         metal
atom_style    atomic
atom_modify   map yes
newton        on
pair_style mace no_domain_decomposition
pair_coeff * * my_mace.model-lammps.pt C H N O
```
- GPU run: `lmp -k on g 1 -sf kk -in in.lammps`.
- The docs say: "At present, only single-GPU evaluation is recommended." With `no_domain_decomposition`, "LAMMPS builds a periodic graph rather than treating ghost atoms as independent nodes".
- On CPU, the docs recommend one MPI process plus threading for small systems.
- **Status:** mace-torch 0.3.17 marks this route for removal. The deprecation table entry `lammps.torchscript_wrapper` (DROP) reads: "the LAMMPS_MACE TorchScript wrapper and the -lammps.pt artifact … the MLIAP bundle is the one supported artifact". `cli.create_lammps_model.format` (MERGE) reads: "v1 exports the MLIAP bundle only; the default TorchScript format is dropped".
- **Recommendation:** use ML-IAP. The MACE docs themselves say ML-IAP "offers better performance than the original MACE interface in LAMMPS".
- Note that the default `--format` is still `libtorch` in 0.3.17, so the deprecated path is the default.

**Confidence: High.** The deprecation is verified in the released 0.3.17 wheel.

---

## 2. LAMMPS + NequIP / Allegro (nequip ≥ 0.7 framework)

### 2a. `pair_nequip_allegro` (patched pair styles `nequip` and `allegro`)

**(a) Compile the model** [verbatim, nequip docs `guide/getting-started/workflow` and `integrations/lammps/pair_styles`]:
```bash
# AOTInductor (recommended; needs PyTorch >= 2.6)
nequip-compile \
  path/to/ckpt_file/or/package_file \
  path/to/compiled_model.nequip.pt2 \
  --device [cpu|cuda] \
  --mode aotinductor \
  --target [pair_nequip|pair_allegro]

# TorchScript (deprecated; PyTorch < 2.10 only)
nequip-compile \
  path/to/ckpt_file/or/package_file \
  path/to/compiled_model.nequip.pth \
  --device [cpu|cuda] \
  --mode torchscript
```
- Extensions: `.nequip.pth` (TorchScript) and `.nequip.pt2` (AOTI). Package files are `.nequip.zip`, made by `nequip-package build ckpt out.nequip.zip`.
- Pretrained models can be compiled directly with `nequip.net:group/model:version`.
- AOTI "is **required**" to be compiled "on the same type of system and device where the compiled model will be used". It needs gcc ≥ 8 (≥ 11 preferred) for C++17, and nvcc.
- GPU kernel modifiers:
  - NequIP: `--modifiers enable_OpenEquivariance`.
  - Allegro: the Allegro docs give `--modifiers enable_CuEquivarianceContracter` or `enable_TritonContracter`. The nequip workflow page writes `enable_CuEquivariance` for Allegro; the two pages **disagree**, so trust the Allegro docs.
  - The Allegro docs warn that AOTI plus cuEquivariance is not supported for `float64` models.
- `--tf32` / `--no-tf32` (default no TF32).
- On CPU, `nequip-compile` emits scalar code by default; set `--inductor-configs cpp.simdlen=512` to vectorise.

**(b) Build LAMMPS** [verbatim, pair_nequip_allegro README]:
```bash
git clone --depth=1 https://github.com/lammps/lammps
git clone --depth=1 https://github.com/mir-group/pair_nequip_allegro
cd pair_nequip_allegro && ./patch_lammps.sh /path/to/lammps/
# then in lammps/build:
cmake ../cmake -DNEQUIP_AOT_COMPILE=ON \
  -DCMAKE_PREFIX_PATH=`python -c 'import torch;print(torch.utils.cmake_prefix_path)'` \
  [-DPKG_KOKKOS=ON -DKokkos_ENABLE_CUDA=ON] [-DMKL_INCLUDE_DIR=/tmp]
make -j$(nproc)
```
- This is a **source patch, not a runtime `plugin load`**.
- It requires LAMMPS **≥ 10 September 2025**, with KOKKOS "compiled in the default double-double precision mode".
- With KOKKOS, libtorch must use the CXX11 ABI. Check with `python -c "import torch; print(torch._C._GLIBCXX_USE_CXX11_ABI)"`.
- OpenMP (works for both styles) and KOKKOS (Allegro only) are mutually exclusive.

**(c) Input** [verbatim, README]:
```lammps
pair_style	allegro          # or: pair_style nequip
pair_coeff	* * my-compiled-model.nequip.pth/pt2 <type name for LAMMPS type 1> <type name for LAMMPS type 2> ...
```
- The names must match the model's `type_names` from training. There must be one name per *LAMMPS* type.
- Units: the README FAQ says to make sure "units are consistent between your training data and your LAMMPS simulation". There is no automatic conversion, so use `metal` for eV/Å models.

**(d) Parallel** (verified in `pair_nequip_allegro.cpp`):
- `pair_nequip` errors with *"pair_nequip only works with a single MPI rank"*. It also **requires `newton pair off`**.
- `pair_allegro` supports MPI and multi-GPU, and **requires `newton pair on`** and atom IDs. It assigns one GPU per rank by node-local rank; more ranks than GPUs is an error.
- The KOKKOS run from the README [verbatim]: `mpirun -np 8 lmp -sf kk -k on g 4 -pk kokkos newton on neigh half -in in.script` (2 nodes × 4 GPUs).
- Neither style supports per-atom virial (`vflag_atom` error).
- The non-KOKKOS path requests a full neighbour list including ghosts.

**(e) Gotchas.** Mis-mapped types cause "immediately or bizarrely unstable" runs (README FAQ). The error `PytorchStreamReader failed locating file constants.pkl` means a TorchScript/AOTI mix-up.

### 2b. NequIP / Allegro via ML-IAP (beta)

[verbatim, nequip docs `integrations/lammps/mliap`]
```bash
pip install cython==3.0.11 cupy-cuda12x
cmake -B build-mliap -D CMAKE_BUILD_TYPE=Release \
  -D CMAKE_CXX_COMPILER=$(pwd)/lib/kokkos/bin/nvcc_wrapper \
  -D PKG_KOKKOS=ON -D Kokkos_ENABLE_CUDA=ON -D BUILD_MPI=ON \
  -D PKG_ML-IAP=ON -D PKG_ML-SNAP=ON -D MLIAP_ENABLE_PYTHON=ON \
  -D PKG_PYTHON=ON -D BUILD_SHARED_LIBS=ON cmake
nequip-prepare-lmp-mliap ckpt_file_or_package_file output.nequip.lmp.pt --modifiers modifier_to_apply
```
```lammps
units         metal
boundary      p p p
atom_style    atomic
atom_modify   map yes
newton        on
pair_style    mliap unified output.nequip.lmp.pt 0
pair_coeff    * * H O
```
- Run: `srun -n 1 lmp -in in.lammps -k on g 1 -sf kk -pk kokkos newton on neigh half`.
- The output extension **must** be `.nequip.lmp.pt`.
- The summary table on the docs page gives "Multirank" for ML-IAP, against "pair_nequip: Single rank only / pair_allegro: Multirank". **ML-IAP is therefore the documented way to run the message-passing NequIP model on more than one rank.**
- The `torch.compile` cache can be made persistent with `TORCHINDUCTOR_FX_GRAPH_CACHE=1`, `TORCHINDUCTOR_AUTOGRAD_CACHE=1` and `TORCHINDUCTOR_CACHE_DIR=...`.

**Sources:**
- https://nequip.readthedocs.io/en/latest/integrations/lammps/index.html (and `pair_styles.html`, `mliap.html`)
- https://github.com/mir-group/pair_nequip_allegro (README on main)
- Allegro docs `guide/cuequivariance`, `guide/triton`
- nequip 0.19.2 / nequip-allegro 0.8.3

**Confidence: High.** Medium for the CuEquivariance modifier name, because the docs disagree.

---

## 3. LAMMPS + DeePMD-kit (v3.2.1 docs at tag `v3.2.1`)

**(a) Freeze / compress.** DeePMD-kit v3.2.1 lists **seven backends**: TensorFlow, TensorFlow 2, PyTorch-TorchScript, PyTorch-Exportable, JAX, Paddle, and the NumPy "DP" reference backend. [verbatim, `doc/freeze/freeze.md` and `doc/freeze/compress.md`]:
```bash
dp freeze -o model.pb                                  # TensorFlow  -> .pb
dp --pt freeze -o model.pth                            # PyTorch-TorchScript -> .pth
dp --pt freeze -o model_branch1.pth --task CHOSEN_BRANCH   # multi-task head
dp --pt-expt freeze -c model.ckpt.pt -o model          # PyTorch-Exportable -> .pte / .pt2
dp --jax freeze -c model.ckpt.jax -o model.hlo         # JAX -> .hlo | .savedmodel | .jax
dp --tf2 freeze -c model.ckpt -o model.savedmodeltf    # TensorFlow 2
dp compress -i graph.pb -o graph-compress.pb           # TF
dp --pt compress -i model.pth -o model-compress.pth    # PyTorch
dp --jax compress -i frozen_model.jax -o compressed_model.jax
```
- Backend is detected at inference from the file extension.
- **JAX: only `.savedmodel` supports C++ (hence LAMMPS) inference.** It needs the TensorFlow C++ interface, and it is device-specific: a model generated on GPU will not run on CPU.
- The docs state that PyTorch-TorchScript "will be deprecat[ed] … and replace[d] with PyTorch-Exportable".
- `dp convert-backend` converts between backends.

**(b) Build.**
- Easy route: `pip install deepmd-kit[gpu,cu12,lmp,ipi]` (or conda `deepmd-kit lammps`) provides `lmp` and `dp_ipi`.
- Built-in mode: `echo "include(${deepmd_source_dir}/source/lmp/builtin.cmake)" >> ../cmake/CMakeLists.txt`, then `cmake -D LAMMPS_INSTALL_RPATH=ON -D BUILD_SHARED_LIBS=yes -D CMAKE_INSTALL_PREFIX=${deepmd_root} -DCMAKE_PREFIX_PATH=${deepmd_root} ../cmake`.
- KOKKOS styles `deepmd/kk` and `dpa4spin/kk`: add `-D PKG_KOKKOS=ON`. They need a CUDA execution space.
- Plugin mode [verbatim]: `plugin load libdeepmd_lmp.so`, or set `LAMMPS_PLUGIN_PATH=$deepmd_root/lib/deepmd_lmp` (LAMMPS ≥ patch_24Mar2022).
- The docs' examples use LAMMPS `stable_22Jul2025_update2`.

**(c) Input** [verbatim, `doc/third-party/lammps-command.md` and `examples/water/lmp/in.lammps`]:
```lammps
units           metal
neighbor        2.0 bin
neigh_modify    every 10 delay 0 check no
pair_style	deepmd frozen_model.pb
pair_coeff  * *	O H
...
pair_style deepmd graph_0.pb graph_1.pb graph_2.pb out_file md.out out_freq 10 atomic relative 1.0
pair_style deepmd graph_0.pb graph_1.pth out_file md.out out_freq 100
```
- **Model deviation for active learning.** The first model drives MD. Deviation across all models is written every `out_freq` steps (default 100) to `out_file` (default `model_devi.out`).
- The header columns, verified in `source/lmp/model_deviation.cpp`, are `step max_devi_v min_devi_v avg_devi_v max_devi_f min_devi_f avg_devi_f`, plus `atm_devi_f(N)` when `atomic` is set.
- `relative l` / `relative_v l` give the relative deviation |D|/(|f|+l).
- "Every element selected by `pair_coeff` must have the same index in every model's type map."
- `NULL` in `pair_coeff` skips a type (for use with `pair_style hybrid`).
- Offline equivalent: `dp model-devi -m graph.000.pb graph.001.pb ... -s ./data -o model_devi.out`. The docs cite DP-GEN as the concurrent-learning platform, and say the max force deviation ε_F,max "was found to be the best error indicator".

**(d) Parallel.**
- "Each MPI rank can only use at most one GPU card."
- Standard LAMMPS domain decomposition applies.
- For message-passing DPA-2 and DPA-3 (PyTorch), the customised C++ OP library must be compiled against the runtime MPI. CUDA-aware MPI is recommended, "otherwise the communication between GPU cards falls back to the slower CPU implementation".
- **JAX backend + DPA-2: "2 or more MPI ranks are not supported"**, and `atom_modify map yes` is required.
- Graph-route `.pt2` DPA-2 archives do a per-layer MPI ghost exchange (`border_op`) and require every rank to own or ghost at least one atom.
- The master-branch docs (newer than 3.2.1) add: leave pair `newton` at its default. Overriding it "can give incorrect forces across MPI domains".

**(e) Units and precision.**
- `deepmd` supports `metal`, `real` and `si`; LAMMPS converts automatically; `lj` is unsupported. Internal units are Å, eV, eV/Å.
- "Usually, the MD programs (such as LAMMPS) only use `float64` in their interfaces". The reduced total energy is always float64. Recommended combinations are `DP_INTERFACE_PREC=high` with either all-float64 or all-float32 network precision.
- The example's `neigh_modify every 10 delay 0 check no` rebuilds unconditionally every 10 steps. That is safe only if no atom moves more than half the 2 Å skin in 10 steps (see §13).

**(f) Sources:** https://docs.deepmodeling.com/projects/deepmd/en/latest/third-party/lammps-command.html. Content was read at git tag `v3.2.1`.

**Confidence: High** for commands. **Medium** for the newest backends (PyTorch-Exportable, TF2, DPA4/`dpa4spin`): they are in the v3.2.1-tag docs, but I could not check them against a v3.2.1 changelog.

---

## 4. LAMMPS + ACE via ML-PACE

**(a) Export** [verbatim, pacemaker docs `quickstart.md` / `utilities.md`]:
```bash
pace_yaml2yace output_potential.yaml        # B-basis .yaml -> C-tilde .yace
pace_activeset -d fitting_data_info.pckl.gzip output_potential.yaml       # -> output_potential.asi (linear)
pace_activeset -d fitting_data_info.pckl.gzip output_potential.yaml -f    # -> .asi.nonlinear (full)
```
**(b) Build:**
- `-D PKG_ML-PACE=on`. The CMake build downloads `ICAMS/lammps-user-pace` automatically.
- `PACELIB_URL` and `PACELIB_SHA256` can be overridden; SHA-256 replaced MD5 in 30Mar2026.
- **Traditional make is no longer supported** (10Sep2025).
- ML-PACE can also be built as a plugin (`examples/PACKAGES/pace/plugin`).
- For GPU, add KOKKOS for `pace/kk`.

**(c) Input** [verbatim, `pair_pace.rst`]:
```lammps
pair_style pace                       # default algorithm: recursive
pair_style pace product chunksize 2048
pair_coeff * * Cu-PBE-core-rep.ace Cu
pair_coeff * * Cu.yaml Cu

pair_style  pace/extrapolation
pair_coeff  * * Cu.yaml Cu.asi Cu
fix pace_gamma all pair 10 pace/extrapolation gamma 1
compute max_pace_gamma all reduce max f_pace_gamma
variable dump_skip equal "c_max_pace_gamma < 5"
dump pace_dump all custom 20 extrapolative_structures.dump id type x y z f_pace_gamma
dump_modify pace_dump skip v_dump_skip
variable max_pace_gamma equal c_max_pace_gamma
fix extreme_extrapolation all halt 10 v_max_pace_gamma > 25
```
Pacemaker recommends `pair_style pace product` for the KOKKOS/GPU variant.

**(d) Parallel / KOKKOS.**
- Accelerator variants are `pace/kk`, `pace/omp` and `pace/extrapolation/kk`.
- `chunksize` (default 4096) applies only to KOKKOS on GPU, to bound memory.
- New in 2Sep2026: the `neigh auto|shared|global` keyword picks the Kokkos scratch-memory level, with automatic fallback from level 0.
- New in 2Sep2026: `pace/kk` with `product` on a CPU KOKKOS backend runs threaded. With `recursive` it falls back to a single-threaded evaluator.
- `pace/extrapolation/kk` on GPU always uses the product B-basis, and supports only linear ASI.
- ACE is strictly local, so normal MPI domain decomposition applies.

**(e) Gotchas** (from `pair_pace.cpp`):
- Errors if units are not `metal` ("ACE potentials require 'metal' units").
- Requires atom IDs and `newton pair on`.
- Cutoffs come from the potential file, not from `pair_coeff`.
- Extrapolation needs the `.yaml` B-basis plus `.asi`, not `.yace`.
- Core repulsion (ZBL) fraction is available via `fix pair 1 pace corerep 1`.

**(f) Sources:**
- https://docs.lammps.org/pair_pace.html (13 Nov 2026)
- pacemaker docs (python-ace master; PyPI 0.4.0)

**Confidence: High.** The `neigh` keyword and threaded `pace/kk` arrived in 2Sep2026, so they need LAMMPS ≥ 2Sep2026.

---

## 5. LAMMPS + SevenNet

### 5a. TorchScript `e3gnn` / `e3gnn/parallel` (patched)

[verbatim, sevennet.readthedocs.io `user_guide/lammps_torch` + `cli`]
```bash
git clone https://github.com/lammps/lammps.git lammps_sevenn --branch stable_2Aug2023_update3 --depth=1
sevenn patch_lammps ./lammps_sevenn {--enable_flash} {--enable_oeq} {--d3}
cd lammps_sevenn && mkdir build && cd build
cmake ../cmake -DCMAKE_PREFIX_PATH=`python -c 'import torch;print(torch.utils.cmake_prefix_path)'`
make -j4

sevenn get_model {pretrained_name or checkpoint_path} [--get_parallel] [--modal {task}] [--enable_flash|--enable_oeq]
#  -> deployed_serial.pt   |  directory of deployed_parallel_*.pt (one per message-passing layer)
```
```lammps
units       metal
atom_style  atomic
pair_style  e3gnn
pair_coeff  * * {path to serial model} {space separated chemical species}

pair_style e3gnn/parallel
pair_coeff * * 4 ./deployed_parallel Hf O     # 4 = number of message-passing layers = number of *.pt files
```
- **Parallel:** `e3gnn/parallel` is the multi-GPU style. It expects one GPU per MPI process. CUDA-aware OpenMPI is "optional but recommended"; without it GPUs communicate via the CPU.
- "MPI ghost exchange runs between the captured forward and backward calculations." This is the per-layer decomposition of Park et al. (JCTC 2024).
- CUDA-graph replay is on by default on one CUDA rank; `disable_cuda_graph` turns it off.
- The GPU-D3 pair style (`pair_style hybrid/overlay e3gnn d3 9000 1600 damp_bj pbe`) is **not supported multi-GPU**.
- **The TorchScript route is pinned to LAMMPS `stable_2Aug2023_update3`.**

### 5b. SevenNet via ML-IAP

[verbatim, `user_guide/lammps_mliap`]
```bash
pip install sevenn[mliap12]       # or [mliap13] for CUDA 13
git checkout stable_22Jul2025_update4    # SevenNet's validated LAMMPS version for ML-IAP
# cmake flags identical to NequIP ML-IAP block above (KOKKOS+CUDA, ML-IAP, ML-SNAP, PYTHON, MLIAP_ENABLE_PYTHON, BUILD_SHARED_LIBS)
sevenn get_model {pretrained_name or checkpoint_path} --use_mliap [--modal {task_name}] [--enable_cueq|--enable_flash|--enable_oeq]
#  -> deployed_serial_mliap.pt
```
```lammps
units           metal
atom_style      atomic
atom_modify     map yes
newton          on
pair_style      mliap unified {your_potential_file_path.pt} 0
pair_coeff      * * {space separated chemical species}
```
Run: `lmp -in lammps.in -k on g 1 -sf kk -pk kokkos newton on neigh half`.
- **Caution [verbatim]:** "Parallel execution of LAMMPS/ML-IAP using CUDA-aware MPI is supported, but not yet sufficiently tested. For multi-rank LAMMPS runs, use the TorchScript `e3gnn/parallel` workflow."
- Single-rank ML-IAP enables "ghost folding" (periodic ghosts mapped to owners) and CUDA-graph replay by default.
- Runtime environment overrides: `SEVENN_MLIAP_CUDA_GRAPH`, `SEVENN_MLIAP_GHOST_FOLDING`, `SEVENN_MLIAP_FUSED`, `SEVENN_MLIAP_RADIAL_TABLE`.

**Sources:** https://sevennet.readthedocs.io/en/latest/user_guide/lammps_torch.html, `.../lammps_mliap.html` and `.../cli.html` (SevenNet 0.13.0). **Confidence: High.**

---

## 6. LAMMPS + GAP (QUIP) and MTP (MLIP) — brief

**GAP via `pair_style quip`** [verbatim, `pair_quip.rst`]:
```lammps
pair_style      quip
pair_coeff      * * gap_example.xml "Potential xml_label=GAP_2014_5_8_60_17_10_38_466" 14
```
- Arguments: XML potential file, QUIP init string, then **atomic numbers** (not symbols) for each LAMMPS type.
- Build: `-D PKG_ML-QUIP=on -D DOWNLOAD_QUIP=on`, plus `QUIP_LIBRARY` and `USE_INTERNAL_LINALG`. The automatic download fetches the non-commercial GAP version.
- No traditional make since 10Sep2025.
- Source checks: `metal` units required (hard error), `newton pair on` required, no 64-bit atom IDs, full neighbour list.
- Recommended for molecular systems: `special_bonds lj/coul 1.0 1.0 1.0`.

**MTP via the MLIP interface** (external, GitLab; installed with `./install.sh <path-to-lammps> <target>` after `make libinterface` in MLIP):
- MLIP-2 [verbatim, mlip-2-tutorials `in.nb_md` / `mlip.ini`]:
  ```lammps
  units metal
  pair_style mlip mlip.ini
  pair_coeff * *
  ```
  `mlip.ini` contains `mtp-filename curr.mtp`, `calculate-efs TRUE`, `select TRUE`, `select:threshold 2.1`, `select:threshold-break 10.0`, `select:save-selected preselected.cfg` and `select:load-state state.als`. This is on-the-fly extrapolation-grade selection for active learning.
- MLIP-3 [verbatim, `interface-lammps-mlip-3/example/in.my`]:
  ```lammps
  pair_style       mlip load_from=pot.almtp extrapolation_control=true extrapolation_control:threshold_break=10 extrapolation_control:threshold_save=2 extrapolation_control:save_extrapolative_to=out/preselected.cfg
  pair_coeff       * *
  ```
- Both interfaces require `newton pair on`.
- The MLIP-3 example runs with `mpirun -n 3`.
- The MLIP-2 source refuses some settings in parallel ("MLIP settings are incompatible with parallel LAMMPS mode" when internal `mode == 1`). Which settings trigger that is not documented. **Unverified.**
- Both interfaces target "LAMMPS-2022 or later" and are built with the traditional `make` targets (`serial`, `mpi`, `g++_mpich`, `intel_cpu_intelmpi`). These may be affected by LAMMPS' removal of `make` support for several packages. **Unverified** whether they still build against LAMMPS 2026.

**Sources:**
- https://docs.lammps.org/pair_quip.html
- https://gitlab.com/ashapeev/interface-lammps-mlip-2
- https://gitlab.com/ivannovikov/interface-lammps-mlip-3
- https://gitlab.com/ashapeev/mlip-2-tutorials

**Confidence: High (GAP); Medium (MTP)**, because it builds with the legacy make system.

---

## 7. OpenMM: openmm-ml and openmm-torch

**Important 2025–26 change (verified in source):** OpenMM-ML **1.9** no longer imports `openmmtorch` at all.
- Its model wrappers build an **`openmm.PythonForce`**, which is part of core OpenMM. PythonForce first appears in the versioned API docs at **8.5.0** (it is absent from the 8.4.0 docs).
- `install_requires` is `openmm >= 8.6.1`.
- The DeePMD wrapper uses the separate OpenMMDeepmdPlugin force.
- Some docstrings (MACE, TorchMD-Net, ANI) still say "TorchForce". That wording is stale.

**MLPotential names in openmmml 1.9** (entry points in the released sdist `setup.py`; identical on `main`):
- `aimnet`, `aimnet2`, `aimnet2-2025`, `aimnet2-nse`, `aimnet2-pd`, `aimnet2-rxn`
- `ani1ccx`, `ani2x`
- `ase`
- `fennix`, `fennix-bio1-small`, `fennix-bio1-medium`, `fennix-bio1-small-finetune-ions`, `fennix-bio1-medium-finetune-ions`
- `mace`, `mace-off23-small`, `mace-off23-medium`, `mace-off23-large`, `mace-off24-medium`, `mace-mpa-0-medium`, `mace-omat-0-small`, `mace-omat-0-medium`, `mace-omol-0-extra-large`, `mace-les-off-small`, `mace-polar-1-small`, `mace-polar-1-medium`, `mace-polar-1-large`
- `nequip` (also covers Allegro)
- `orb-v3-conservative-inf-omat`, `orb-v3-conservative-omol`
- `deepmd`
- `torchmdnet`, `aceff-1.0`, `aceff-1.1`, `aceff-2.0`, `aceff-2-omol`

Embeddings: `mechanical` (default), `emle`, `emle-1.0`.

**Usage** [verbatim, README / user guide]:
```python
from openmmml import MLPotential
potential = MLPotential('ani2x')
system = potential.createSystem(topology)

potential = MLPotential('mace', modelPath='MACE.model')

forcefield = ForceField('amber14-all.xml', 'amber14/tip3pfb.xml')
mm_system = forcefield.createSystem(topology)
chains = list(topology.chains())
ml_atoms = [atom.index for atom in chains[1].atoms()]
potential = MLPotential('ani2x')
ml_system = potential.createMixedSystem(topology, mm_system, ml_atoms)
```
- The `createMixedSystem` signature in 1.9 is `(topology, system, atoms, removeConstraints=True, forceGroup=0, interpolate=False, embedding='mechanical', returnInfo=False, **args)`.
- With `interpolate=True`, the global parameter `lambda_interpolate` interpolates: 0 = pure MM, 1 = ML/MM.

Per-model arguments [verbatim, user guide]:
- **MACE:** `precision='single'|'double'`, `returnEnergyType='interaction_energy'|'energy'`, `device`, and `charge` / `multiplicity` (MACE-OMOL-0 only).
- **NequIP:** `MLPotential('nequip', modelPath='example_model.ckpt', lengthScale=0.1, energyScale=4.184)`. `lengthScale` converts the model's length unit to nm; `energyScale` converts its energy unit to kJ/mol. `atomTypes` is needed if the model was trained with custom types. The NequIP docs note that the OpenMM path uses `.ckpt` checkpoint files; `.nequip.zip` package support is "a work in progress".
- **DeePMD:** `MLPotential('deepmd', model='model.pb', coordinatesCoefficient=10.0, forceCoefficient=964.8792534459, energyCoefficient=96.48792534459)`, plus `lambdaName` / `lambdaValue` for alchemistry. It requires `conda install -c conda-forge ye-ding::openmm_deepmd_plugin`.

**Units:** OpenMM uses nm, kJ/mol, kJ/mol/nm. The MACE wrapper hard-codes `energyScale = 96.4853` (eV→kJ/mol) and `lengthScale = 10.0` (nm→Å).

**Parallel / performance:**
- PythonForce runs a Python callback with NumPy positions on the host every step. The OpenMM docs say: "Compared to other types of forces, computing a force with Python code is slow and has high overhead."
- OpenMM-ML has no domain decomposition; one Context runs on one device. The OpenMM docs say nothing about multi-GPU ML inference. **Unverified.**

**openmm-torch:**
- PyPI `openmmtorch` 1.5 (Linux/macOS wheels) contains **only `TorchForce`** (verified in the wheel).
- The GitHub `master` README now says "`TorchForce` is deprecated, since it relies on TorchScript … `PythonTorchForce` is the recommended one". `PythonTorchForce(compute)` takes `compute(state, positions)` and returns `(energy [kJ/mol], forces [kJ/mol/nm])` as tensors, keeping data on the GPU.
- **Whether conda-forge 1.5.1 ships PythonTorchForce: unverified.**

Classic TorchForce [verbatim, openmm-torch v1.5.1 README]:
```python
import torch
class ForceModule(torch.nn.Module):
    def forward(self, positions):          # positions in nm, (nparticles, 3)
        return torch.sum(positions**2)     # energy in kJ/mol
module = torch.jit.script(ForceModule())
module.save('model.pt')

from openmmtorch import TorchForce
torch_force = TorchForce('model.pt')
system.addForce(torch_force)
# options: setUsesPeriodicBoundaryConditions(True) -> forward(positions, boxvectors)
#          setOutputsForces(True) -> model returns (energy, forces[kJ/mol/nm])
#          TorchForce('model.pt', {'useCUDAGraphs': 'true'}); setProperty("CUDAGraphWarmupSteps", "12")
```

**Sources:**
- https://openmm.github.io/openmm-ml/dev/userguide.html (built "1.9dev")
- openmmml-1.9 sdist on PyPI
- https://docs.openmm.org/latest/api-python/generated/openmm.openmm.PythonForce.html
- https://github.com/openmm/openmm-torch (README at master and at tag v1.5.1)

**Confidence: High** for names, arguments and units. Medium for openmm-torch's packaging status.

---

## 8. GROMACS NNPot interface

- **Introduced in GROMACS 2025.0.** The 2025 release highlights list "Basic support for running simulations with Neural Network Potential (NNP) models trained in PyTorch".
- **Extended in 2026.** New inputs: atom pairs within a cutoff plus periodic shift vectors ("enables the use of model architectures such as SchNet or MACE"); MM positions and charges for electrostatic embedding such as EMLE; link atoms for covalent ML/MM bonds; and both CUDA and ROCm/HIP builds of LibTorch.
- The manual read is 2026.4.

**Model format:** TorchScript only. [verbatim, reference manual]: "Currently, only models trained in PyTorch, exported using its TorchScript functionality, are supported." The model returns the energy, and optionally forces as a second tensor. Otherwise GROMACS takes the gradient with respect to the **first** input.

**Build:**
- GROMACS needs LibTorch **≥ 2.0** with the **CXX11 ABI**. "it is also not possible to use the Libtorch version that ships with a conda installation of Pytorch".
- The interface is auto-enabled if LibTorch is found via `CMAKE_PREFIX_PATH` or `Torch_DIR`. It can be forced with `-DGMX_NNPOT=TORCH` or disabled with `-DGMX_NNPOT=OFF`.
- Custom ops: `TORCH_EXTENSION_PATH` (looks for `libtorch_extension.so`).

**Export example** [verbatim, manual — TorchANI ANI-2x wrapper]:
```python
class GmxNNPotModelWrapper(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = ANI2x(periodic_table_index=True)
        self.length_conversion = 10.0   # nm --> Å
        self.energy_conversion = 2625.5 # Hartree --> kJ/mol
    def forward(self, positions, atomic_numbers,
                box: Optional[torch.Tensor]=None, pbc: Optional[torch.Tensor]=None):
        atomic_numbers = atomic_numbers.unsqueeze(0)
        positions = positions.unsqueeze(0) * self.length_conversion
        if box is not None:
            box *= self.length_conversion
        result = self.model((atomic_numbers, positions), box, pbc)
        energy = result.energies[0] * self.energy_conversion
        return energy
model = GmxNNPotModelWrapper()
torch.jit.script(model).save('ani2x.pt')
```
**.mdp** [verbatim]:
```
nnpot-active          = true
nnpot-modelfile       = ani2x.pt
nnpot-input-group     = System
nnpot-model-input1    = atom-positions
nnpot-model-input2    = atom-numbers
nnpot-model-input3    = box
nnpot-model-input4    = pbc
```
Further options (2026 mdp reference):
- `nnpot-embedding = mechanical | electrostatic-model`
- `nnpot-model-input[1-9]` takes values from: `atom-positions`, `atom-numbers`, `atom-pairs`, `pair-shifts`, `atom-positions-mm`, `atom-charges-mm`, `nnp-charge`, `box`, `pbc`
- `pair-cutoff` [nm] (must be > 0 if `atom-pairs` is used)
- `nnpot-link-type` (default H) and `nnpot-link-distance` (default 0.1 nm)
- Device: environment variable `GMX_NN_DEVICE=cpu|gpu` (`cuda` is deprecated and treated as `gpu`). "If multiple GPUs are available, the active device will be inherited from mdrun."
- In 2025.0 only `nnpot-model-input[1-4]` existed, with no link atoms. The 2025.0 manual says NNP/MM regions that cut covalent bonds were "discouraged".

**Units:** GROMACS nm, kJ/mol. The wrapper must convert, as in the example.

**Limitations** (verified in source, `src/gromacs/applied_forces/nnpot/` on branch `release-2026`; not stated in the manual):
- Inference and gradient are run **only on the main rank** ("for now: only do inference on main rank").
- Under domain decomposition, NNP positions are gathered to all ranks with `sumReduce`.
- DD is **not supported** with `atom-pairs`/`pair-shifts` inputs ("NNPot with pair list input does not support domain decomposition") or with `electrostatic-model` embedding.
- Positions, box and charges are **cast to `torch::kFloat32`** before being passed to the model. A float64-only TorchScript model needs an explicit `.double()` inside `forward`. This is my inference from the code; it is not documented.
- The manual warns: "Take care that the LibTorch version linked to GROMACS matches the one that was used to train/export the model."

**Papers:**
- Müllender, Hess, Lindahl, *JCTC* 22(17), 9134–9144 (2026), doi:10.1021/acs.jctc.6c00808 (arXiv:2604.21441) — the interface paper.
- Pennati et al., arXiv:2604.07276 (2026) — a research DeePMD backend with its own decomposition layer for multi-GPU. Strong-scaling efficiency is 66% at 16 GPUs. Whether that backend is merged into GROMACS is **unverified**.

**Sources:**
- https://manual.gromacs.org/current/reference-manual/special/nnpot.html
- https://manual.gromacs.org/current/user-guide/mdp-options.html
- https://manual.gromacs.org/current/install-guide/index.html
- https://manual.gromacs.org/2025.0/release-notes/2025/major/features.html

**Confidence: High** for options. Medium-high for the parallel and precision limits, which are read from source and not documented.

---

## 9. i-PI (path-integral MD driver)

**Architecture.** i-PI is the server: it propagates the nuclei, including PIMD beads and thermostats. Clients compute energy, forces and virial and talk to it over sockets: `unix`, `inet`, or `shm` for same-node shared memory. In-process (`ffdirect`) and MPI (`ffmpi`) transports also exist. Several clients can serve different beads in parallel, and a single client can batch structures with `<batch_size>`. All of these features exist in the 3.3.1 wheel (`batch_size`, `"shm"`, `InputFFDirect`, `InputFFMPI` all present).

**Input** [verbatim, i-PI docs tutorial]:
```xml
<simulation verbosity='high'>
   <total_steps> 5000 </total_steps>
   <ffsocket mode="inet" name="driver">
     <address> localhost </address>
     <port> 31415 </port>
   </ffsocket>
   <system>
     <initialize nbeads='4'>
       <file mode='pdb'> our_ref.pdb </file>
       <velocities mode='thermal' units='kelvin'> 25 </velocities>
     </initialize>
     <forces> <force forcefield='driver'> </force> </forces>
     <motion mode='dynamics'>
       <dynamics mode='nvt'>
         <thermostat mode='pile_g'> <tau units='femtosecond'> 25 </tau> </thermostat>
         <timestep units='femtosecond'> 1 </timestep>
       </dynamics>
     </motion>
     <ensemble> <temperature units='kelvin'> 25 </temperature> </ensemble>
   </system>
</simulation>
```
(The tutorial shows `<ensemble>` inside `<system>` in its recap. The block above follows the doc's final layout.)

**Built-in Python driver.** `i-pi-py_driver` (alias `i-pi-driver-py`), e.g. [verbatim] `i-pi-py_driver -m harmonic -o 1.0 -u -a driver`.
- Driver names registered in `ipi/pes` in the **3.3.1** wheel: `ase`, `mace`, `metatomic`, `pet`, `so3lr`, `xtb`, `psiflow`, `rascal`, `elphmod`, `driverdipole`, plus toy potentials (`harmonic`, `DW`, `MorseHarmonic`, `Spherical_LJ`, `gas`, `dummy`, ...). `-m custom -P mypes.py` loads your own.
- `-o` is a comma-separated list parsed into positional and `key=value` arguments (`read_args_kwargs`).
- The `MACE_driver` constructor takes `template, model, device="cpu", mace_kwargs=None`. An **[assembled]** call is `i-pi-py_driver -u -a driver -m mace -o template=init.xyz,model=my.model,device=cuda`. This is not copied from a page.
- The `metatomic` driver also has `skin=2.0`, `uncertainty_threshold`, and non-conservative options.

**ASE as client** [verbatim, ASE socketio docs]: `client = SocketClient(unixsocket=unixsocket)`, then `client.run(atoms)` or `for i, _ in enumerate(client.irun(atoms, use_stress=False))`.
- Any ASE calculator attached to `atoms` (MACE, NequIP, SevenNet, …) is used.
- The UNIX socket path becomes `/tmp/ipi_<name>`, which matches i-PI's default `-S /tmp/ipi_` prefix. The default INET port is 31415.

**DeePMD client** [verbatim]: `i-pi input.xml &` then `dp_ipi water.json`, with JSON keys `use_unix`, `port`, `host`, `graph_file`, `coord_file`, `atom_type`.

**LAMMPS as client** [verbatim, `fix_ipi.rst`]: `fix 1 all ipi my.server.com 12345` or `fix 1 all ipi mysocket 666 unix reset` (MISC package). It converts to i-PI atomic units and errors with `units lj`. This route lets any LAMMPS-supported MLIP serve i-PI.

**Units:** i-PI uses atomic units internally; the XML takes `units='...'` attributes.

**Sources:**
- https://docs.ipi-code.org/getting-started.html, `distributed.html`, `tutorials.html`
- ipi 3.3.1 wheel
- https://docs.ase-lib.org/ase/calculators/socketio/socketio.html
- DeePMD `doc/third-party/ipi.md`
- https://docs.lammps.org/fix_ipi.html

**Confidence: High.** The MACE `-o` string is assembled from the constructor signature, so it is unverified as a documented example.

---

## 10. CP2K

All MLIP inputs live under `&FORCE_EVAL / &MM / &FORCEFIELD / &NONBONDED`. Keywords below are from the trunk manual (built 2026-12-20) and docs source `docs/methods/machine_learning/*.md`.

| Model | Section (trunk) | Keywords | Library | First CP2K manual with the section (checked by URL) |
|---|---|---|---|---|
| NequIP + Allegro | `&NEQUIP` with `MODEL_TYPE NEQUIP\|ALLEGRO` | `ATOMS`, `MODEL_TYPE`, `POT_FILE_NAME` (alias `MODEL_FILE_NAME`), `UNIT_ENERGY` (default eV), `UNIT_FORCES` (default eV/Angstrom), `UNIT_LENGTH` (default angstrom) | LibTorch 2.4–2.7 (`--with-libtorch`) | `&NEQUIP` and a separate `&ALLEGRO` exist in 2024.1–2026.1; the single unified `&NEQUIP` is in 2026.2 |
| DeePMD-kit | `&DEEPMD` | `ATOMS`, `ATOMS_DEEPMD_TYPE`, `POT_FILE_NAME` (default `graph.pb`) | libdeepmd_c (`--with-deepmd`) | 2024.2 (404 in 2024.1) |
| ACE | `&ACE` | `ATOMS`, `POT_FILE_NAME` (default `test.yaml`) | lammps-user-pace (`--with-ace`) | 2025.2 (404 in 2025.1) |
| MACE | `&MACE` | `ATOMS`, `POT_FILE_NAME` | LibTorch | **trunk only** (404 in the 2026.2 manual) |

[verbatim, CP2K docs]
```text
&FORCEFIELD
  &NONBONDED
    &NEQUIP
      MODEL_TYPE  NEQUIP # possible choices are NEQUIP or ALLEGRO
      ATOMS H O
      POT_FILE_NAME NequIP/waterscan-neq0.16.nequip.pth
      UNIT_ENERGY eV
      UNIT_FORCES eV*angstrom^-1
      UNIT_LENGTH angstrom
    &END NEQUIP
  &END NONBONDED
&END FORCEFIELD
```
```none
&DEEPMD
  ATOMS W
  ATOMS_DEEPMD_TYPE 0
  POT_FILE_NAME DeePMD/W.pb
&END DEEPMD
```
```none
&ACE
  ATOMS O H
  POT_FILE_NAME ./sample.yaml
&END ACE
```
```shell
python create_cp2k_model.py my_mace.model --dtype float64     # cp2k/tools/mace/; -> my_mace.model-cp2k.pth
```
- NequIP/Allegro compatibility is "compatible with models trained and compiled with NequIP version >= 0.7.0" and "consistent with the LAMMPS `pair_nequip_allegro` (v0.7.0)". The example uses a TorchScript `.nequip.pth`. AOTI `.pt2` support is not mentioned, so it is unverified.
- To get stress, the manual says `StressForceOutput` must be in the nequip training YAML.
- The CP2K docs say they verified that the NequIP/Allegro implementation "numerically reproduces the results of the LAMMPS `pair_nequip_allegro` plugin". The data is at doi:10.5281/zenodo.18848354.
- **Parallel limitation [verbatim, MACE page]:** "As with NequIP, the interface evaluates the full system on every MPI rank and divides the energy, forces, and virial by the number of ranks." There is no domain decomposition for these models.
- The toolchain's auto-installed libtorch (`--with-libtorch=install`) is warned against for GPU; supply your own matching libtorch.
- DeePMD and ACE: "GPU support is enabled when CUDA environment exists".

**Sources:**
- https://manual.cp2k.org/trunk/methods/machine_learning/{nequip,deepmd,ace,mace}.html
- https://manual.cp2k.org/trunk/CP2K_INPUT/FORCE_EVAL/MM/FORCEFIELD/NONBONDED/{NEQUIP,DEEPMD,ACE,MACE}.html
- versioned manual URLs `manual.cp2k.org/cp2k-<ver>-branch/...`

**Confidence: High** for keywords. Medium for the "first version" column: it is inferred from whether versioned manual URLs return 200 or 404, and I did not check against changelogs.

---

## 11. ASE as an MD engine — brief

- **Calculator interface.** Any MLIP that ships an ASE `Calculator` is set with `atoms.calc = ...`: MACE `MACECalculator`/`mace_mp`, NequIP `NequIPCalculator.from_compiled_model(...)`, SevenNet, pyace, DeePMD `DP`, and others.
- **Units:** eV, Å, and ASE time units, so write `timestep = 1.0 * ase.units.fs`.
- **Integrators in ASE 3.30.0** (`ase/md/*.py` in the wheel; docs.ase-lib.org):
  - NVE: `VelocityVerlet`.
  - NVT: `Langevin`, `LangevinBAOAB` (NVT/NPT/NPH), `Bussi`, `NoseHooverChainNVT`, `Andersen`, `NVTBerendsen`.
  - NPT: `IsotropicMTKNPT`, `MTKNPT`, `MaskedMTKNPT`, `LangevinBAOAB` with `externalstress`, `NPTBerendsen`, `Inhomogeneous_NPTBerendsen`, `MelchionnaNPT`.
- **Deprecations:**
  - `ase.md.npt.NPT` is now a deprecated alias: "NPT thermostat has been moved/renamed to ase.md.melchionna.MelchionnaNPT … (or a newer NPT thermostat!)".
  - `Langevin(fixcm=True)` is deprecated since 3.28.0 because it "does not strictly sample the correct NVT distributions". Use `fixcm=False` plus `FixCom`.
- **Doc recommendations:**
  - Recommended NVT methods: Langevin, Nosé–Hoover chain, Bussi.
  - Not recommended: Andersen and Berendsen.
  - Time step: "5 femtoseconds is a good choice for most metallic systems"; use "1 or 0.5 fs" with H or strong bonds.
  - The doc notes that lack of energy conservation is most visible in Velocity Verlet.

[verbatim, ASE docs]
```python
>>> from ase.md.langevin import Langevin
>>> atoms.calc = EMT()
>>> atoms.set_constraint(FixCom())
>>> dyn = Langevin(atoms, timestep=5.0 * units.fs, temperature_K=300,
...                friction=0.01 / units.fs, fixcm=False)
>>> dyn.run(10)
```
Constructor signatures (3.30.0):
- `Bussi(atoms, timestep, temperature_K, taut, rng=None)`
- `NoseHooverChainNVT(atoms, timestep, temperature_K, tdamp, tchain=3, tloop=1)`
- `IsotropicMTKNPT` / `MTKNPT(atoms, timestep, temperature_K, pressure_au, tdamp, pdamp, tchain, pchain, tloop, ploop)`
- `LangevinBAOAB(atoms, timestep, *, temperature_K, externalstress, hydrostatic, T_tau, P_tau, P_mass, P_mass_factor, disable_cell_langevin, rng)`

ASE MD is single-process Python with one structure per step. TorchSim (§12) addresses that limit.

**Sources:** https://docs.ase-lib.org/ase/md.html and the ase-3.30.0 wheel. **Confidence: High.**

---

## 12. TorchSim and JAX-MD

**TorchSim** (`pip install torch-sim-atomistic`, v0.8.0, MIT).
- **What it is:** a batched, GPU-native MD and relaxation engine written in PyTorch. Its main feature is running *many systems at once* with automatic batching and GPU memory management. The README claims "up to 100x speedup compared to ASE" (this is a throughput metric).
- **Maintainers:** it was created at Radical AI (copyright "2025 Radical AI"). The repository is now github.com/TorchSim/torch-sim. PyPI lists "TorchSim Maintainers, Abhijeet Gangan, Janosh Riebesell, Orion Cohen".
- **Models:** wrappers in the 0.8.0 wheel (`torch_sim/models/`) cover `mace`, `fairchem`, `sevennet`, `mattersim`, `metatomic`, `nequip_framework`, `nequix`, plus classical LJ, Morse, soft-sphere, dispersion and electrostatics. The README lists "MACE, Fairchem, SevenNet, MatterSim, metatomic, and Nequix". NequIP and SevenNet also document TorchSim integrations on their own sites.
- **Integrators:**
  - NVE: velocity Verlet.
  - NVT: velocity rescaling (Bussi), Langevin BAOAB, Nosé–Hoover, BXDE.
  - NPT: Langevin isotropic/anisotropic, Nosé–Hoover (iso/aniso/triclinic), C-rescale (iso/triclinic).
  - Also FIRE and gradient-descent relaxation, and swap MC.
- **Units:** "kwargs annotated with a unit … are converted from metal units"; `timestep` is in **ps**.

[verbatim, README]
```py
mace = mace_mp(model="small", return_raw_model=True)
mace_model = MaceModel(model=mace, device=device)
final_state = ts.integrate(system=many_cu_atoms, model=mace_model, n_steps=50,
    timestep=0.002, temperature=1000, integrator=ts.Integrator.nvt_langevin, trajectory=...)
```
Paper: Cohen et al., *AI for Science* 1, 025003 (2025).

**JAX-MD** (`pip install jax-md`, 0.2.29).
- **What it is:** a functional, end-to-end differentiable MD library in JAX, running on CPU, GPU and TPU.
- **Maintainers:** Google. The PyPI author is "Google <jax-md-dev@google.com>"; the original authors are S. S. Schoenholz and E. D. Cubuk; the repo is github.com/jax-md/jax-md (formerly google/jax-md).
- The README calls it "a research project that is currently under development. Expect sharp edges".
- **ML models in the 0.2.29 wheel:** `energy.behler_parrinello`, `energy.graph_network`, `energy.nequip_neighbor_list` (a JAX NequIP), plus `jax_md/_nn/mace`, `_nn/uma` and `_nn/gnome`.
- The `main` FEATURES.md (newer than 0.2.29) adds Orb, AceFF, ANI, SO3LR and AIMNet2 ("bio-mlff"), and torch-to-JAX MACE conversion.
- DeePMD-kit's JAX backend can write a lossless `.jax` file "intended for checkpoint round-tripping and JAX-MD".
- **Precision:** float32 by default (JAX). To enable 64-bit, "set the respective JAX flag before importing `jax_md`".

**Sources:**
- https://github.com/TorchSim/torch-sim (README) and the torch-sim-atomistic 0.8.0 wheel
- https://github.com/jax-md/jax-md (README, FEATURES.md) and the jax-md 0.2.29 wheel

**Confidence: High.**

---

## 13. Best practice for checks (what the docs actually say, plus what is my recommendation)

**Documented by the projects:**
1. **Engine vs Python parity.**
   - The MACE ML-IAP docs ask users to "report any issues, especially discrepancies compared to standard MACE calculations". The 0.3.17 wheel ships LAMMPS parity tests (`tests/integrations/lammps/test_ghost_parity.py`, `test_export_golden.py`).
   - CP2K validated its NequIP/Allegro interface against LAMMPS `pair_nequip_allegro`, with data on Zenodo.
   - SevenNet says other LAMMPS versions "should be validated with the ML-IAP test suite before production use".
   - `nequip-compile` checks the compiled model against eager evaluation with tolerances. Defaults: `NEQUIP_FLOAT32_MODEL_TOL` 5e-5, `NEQUIP_FLOAT64_MODEL_TOL` 1e-12, `NEQUIP_TF32_MODEL_TOL` 2e-3.
2. **Type mapping** is the most common failure. Examples: the pair_nequip_allegro FAQ; CP2K DeePMD ("If this is not done unphysical results will be obtained … the energy is significantly wrong"); DeePMD's "same index in every model's type map".
3. **Units:**
   - QUIP and ACE hard-require `metal` units.
   - DeePMD converts automatically for `real`/`si`.
   - NequIP/Allegro and MACE do **no** conversion, so you must match the training units.
   - The OpenMM, GROMACS and CP2K wrappers need explicit scale factors (`lengthScale`/`energyScale`, `UNIT_*`, or in-model conversion).
   - Stress sign and unit conventions differ (NequIP: energy/length³, ASE sign convention, opposite to VASP).
4. **Precision.**
   - MACE: training default is `float64`; `float32` "gives a significant speed-up". OpenMM-ML's docstring paraphrases the MACE docs as "'single' precision is recommended for MD … 'double' precision is recommended for geometry optimization".
   - NequIP: TF32 is off by default at compile, with the caution that reduced precision "can be detrimental for … structure relaxations or static point calculations".
   - DeePMD: FP32 "is enough and thus is recommended" for some applications, but is less precise. LAMMPS interfaces use float64.
   - GROMACS NNPot casts inputs to float32 (source).
5. **Neighbour-list skin and rebuilds (LAMMPS).**
   - Default skin is **2.0 Å** for `metal`/`real` (`neighbor.rst`).
   - Default `neigh_modify` is `every 1 delay 0 check yes`.
   - With `check no`, lists are rebuilt on a fixed schedule regardless of motion. This is used in DeePMD's example; see the caveat in §3.
   - LAMMPS reports "Dangerous builds" in the log. If that number is non-zero, interactions may have been missed.
   - For ML-IAP with `ghostneigh=1`, LAMMPS recommends setting `comm_modify cutoff` to `n_interactions × cutoff + skin`.
   - i-PI's metatomic driver exposes `skin=2.0` itself.
6. **Energy conservation.** ASE docs: lack of energy conservation "is most obvious in Velocity Verlet dynamics". The research literature shows that non-conservative (direct-force) models fail NVE tests, and that low force error does not guarantee stable MD:
   - Bigi, Langer, Ceriotti, arXiv:2412.11569 ("The dark side of the forces")
   - Fu et al., TMLR 2023, arXiv:2210.07237 ("Forces are not Enough")

**My recommended checklist (not from a single doc; label as instructor guidance):**
- (i) Evaluate one fixed structure, including a periodic one with ghost/PBC images, in Python (ASE calculator) and in the engine (`run 0` in LAMMPS; `getState(getEnergy=True, getForces=True)` in OpenMM). Compare E and F after unit conversion. Agreement should be about 1e-6 relative in float64, and about 1e-4 to 1e-5 in float32.
- (ii) Repeat on 1, 2 and 4 MPI ranks or GPUs to catch ghost-exchange bugs (especially for MP models).
- (iii) Run NVE from an equilibrated state at 0.5–1 fs. Monitor `etotal` drift per atom per ns and "Dangerous builds = 0".
- (iv) Halve the timestep and confirm the fluctuations drop by about 4× (Verlet is second-order).
- (v) Use float64 for relaxations, phonons and finite differences. Benchmark float32/TF32 against float64 before using them for production MD.

**Confidence:** items 1–6 are High (quoted). The checklist is pedagogical synthesis; its numeric tolerances are my own suggestions, **not** documented values.

---

## 14. Summary matrix

| Engine | MACE | NequIP | Allegro | DeePMD | ACE | SevenNet | GAP / MTP |
|---|---|---|---|---|---|---|---|
| LAMMPS | ML-IAP unified + KOKKOS (multi-GPU, beta); legacy `pair_style mace` (fork, deprecated, single GPU) | `pair_style nequip` (1 rank, newton off) or ML-IAP (multi-rank) | `pair_style allegro` (MPI + KOKKOS multi-GPU) or ML-IAP | `pair_style deepmd` (MPI; ≤1 GPU/rank; `deepmd/kk`) | `pair_style pace` (+`/kk`,`/omp`, extrapolation) | `e3gnn` / `e3gnn/parallel` (TorchScript, LAMMPS 2Aug2023) or ML-IAP | `quip` / `mlip` |
| OpenMM | `mace*` names (PythonForce) | `nequip` (.ckpt) | `nequip` | `deepmd` (plugin) | via `ase` | via `ase` | via `ase` |
| GROMACS | TorchScript wrapper; 2026 pair inputs "enable … MACE" | TorchScript wrapper | TorchScript wrapper | research backend (arXiv 2604.07276) | — | — | — |
| CP2K | `&MACE` (trunk only) | `&NEQUIP` | `&NEQUIP MODEL_TYPE ALLEGRO` | `&DEEPMD` | `&ACE` | — | — |
| i-PI | `-m mace` driver / ASE client / LAMMPS `fix ipi` | ASE client / LAMMPS | same | `dp_ipi` | ASE / LAMMPS | ASE / LAMMPS | LAMMPS `fix ipi` |
| TorchSim | yes | yes (`nequip_framework`) | yes | — | — | yes | — |

---

## 15. Items I could NOT verify

1. Whether **openmm-torch 1.5.1** (conda-forge) includes `PythonTorchForce`. PyPI 1.5 does not; GitHub master documents it.
2. The exact OpenMM release that introduced `PythonForce`. I inferred 8.5.0 because versioned API docs return 404 for 8.4.0 and 200 for 8.5.0.
3. A dedicated **peer-reviewed paper on MACE-in-LAMMPS / ML-IAP-Kokkos performance**. I found none. The closest sources are the NVIDIA technical blog (20 Oct 2025), arXiv:2610.23371 (KOKKOS ML-IAP for distilled potentials, single-GPU benchmarks), and DistMLIP arXiv:2506.02023.
4. GROMACS NNPot multi-rank behaviour, which comes from the `release-2026` source and is not in the manual. Also whether Pennati et al.'s DeePMD backend is in any GROMACS release.
5. CP2K support for NequIP AOTI `.pt2` files (the docs show only `.nequip.pth`). The "first CP2K version" column in §10 is inferred from manual URLs.
6. Whether the MTP/MLIP make-based interfaces still build against LAMMPS 2026 (LAMMPS removed `make` support for several packages in 2025–26).
7. The i-PI MACE driver command line is assembled from the constructor signature; no doc example was found (the `examples/clients/mace-batched` files were not reachable).
8. MACE docs (built for 0.3.13) state "requires the develop branch of LAMMPS" and "torch<=2.5.0". Both look stale against the 0.3.17 code and LAMMPS ≥ 10Sep2025.
9. DeePMD-kit v3.2.1-tag docs describe PyTorch-Exportable, TF2 and DPA4 features that I did not cross-check against release notes.

---

## 16. References (verification status)

| # | Reference | Identifier | Verified? |
|---|---|---|---|
| 1 | Thompson, A. P. et al. "LAMMPS – a flexible simulation tool for particle-based materials modeling at the atomic, meso, and continuum scales." *Comput. Phys. Commun.* **271**, 108171 (2022) | doi:10.1016/j.cpc.2021.108171 | Crossref ✔ |
| 2 | Zeng, J. et al. "DeePMD-kit v3: A Multiple-Backend Framework for Machine Learning Potentials." *J. Chem. Theory Comput.* **21**, 4375–4385 (2025) | doi:10.1021/acs.jctc.5c00340; arXiv:2502.19161 | Crossref ✔ arXiv ✔ |
| 3 | Zeng, J. et al. "DeePMD-kit v2: A software package for deep potential models." *J. Chem. Phys.* **159**, 054801 (2023) | doi:10.1063/5.0155600 | Crossref ✔ |
| 4 | Musaelian, A. et al. "Learning local equivariant representations for large-scale atomistic dynamics." *Nat. Commun.* **14**, 579 (2023) | doi:10.1038/s41467-023-36329-y | Crossref ✔ |
| 5 | Musaelian, A., Johansson, A., Batzner, S., Kozinsky, B. "Scaling the leading accuracy of deep equivariant models to biomolecular simulations of realistic size." *SC '23*, pp. 1–12 (2023). Crossref metadata lists Kozinsky first; arXiv lists Musaelian first | doi:10.1145/3581784.3627041; arXiv:2304.10061 | Crossref ✔ arXiv ✔ |
| 6 | Tan, C. W. et al. "High-performance training and inference for deep equivariant interatomic potentials." *Digital Discovery* **5**, 1558–1567 (2026) | doi:10.1039/d5dd00423c; arXiv:2504.16068 | Crossref ✔ arXiv ✔ |
| 7 | Kavanagh, S. R. et al. "Fast and Accurate Equivariant Foundation Models for Atomistic Simulation" (NequIP/Allegro foundation potentials, includes LAMMPS scaling to 100M+ atoms per nequip docs) | arXiv:2607.28461 | arXiv ✔ (preprint) |
| 8 | Batzner, S. et al. "E(3)-equivariant graph neural networks…" *Nat. Commun.* **13**, 2453 (2022) | doi:10.1038/s41467-022-29939-5 | Crossref ✔ |
| 9 | Batatia, I. et al. "MACE: Higher Order Equivariant Message Passing…" *NeurIPS* 35 (2022) | arXiv:2206.07697; Crossref doi:10.52202/068431-0830 | arXiv ✔ Crossref ✔ |
| 10 | Smith, J. S. et al. "Enabling Scalable AI-Driven Molecular Dynamics Simulations" (ML-IAP-Kokkos), NVIDIA Technical Blog, 20 Oct 2025 | developer.nvidia.com/blog/enabling-scalable-ai-driven-molecular-dynamics-simulations/ | Fetched ✔ (not peer-reviewed) |
| 11 | Müllender, L., Hess, B., Lindahl, E. "Enabling Biomolecular Simulations with Neural Network Potentials in GROMACS." *J. Chem. Theory Comput.* **22**(17), 9134–9144 (2026) | doi:10.1021/acs.jctc.6c00808; arXiv:2604.21441 | Crossref ✔ arXiv ✔ |
| 12 | Pennati, L. et al. "Making Room for AI: Multi-GPU Molecular Dynamics with Deep Potentials in GROMACS" (2026) | arXiv:2604.07276 | arXiv ✔ (preprint) |
| 13 | Kühne, T. D. et al. "CP2K: An electronic structure and molecular dynamics software package – Quickstep…" *J. Chem. Phys.* **152**, 194103 (2020) | doi:10.1063/5.0007045 | Crossref ✔ |
| 14 | Cohen, O. et al. "TorchSim: an efficient atomistic simulation engine in PyTorch." *AI for Science* **1**, 025003 (2025) | doi:10.1088/3050-287X/ae1799; arXiv:2508.06628 | Crossref ✔ arXiv ✔ |
| 15 | Eastman, P. et al. "OpenMM 8: Molecular Dynamics Simulation with Machine Learning Potentials." *J. Phys. Chem. B* **128**, 109–116 (2024) | doi:10.1021/acs.jpcb.3c06662 | Crossref ✔ |
| 16 | Litman, Y. et al. "i-PI 3.0: A flexible and efficient framework for advanced atomistic simulations." *J. Chem. Phys.* **161**, 062504 (2024) | doi:10.1063/5.0215869 | Crossref ✔ |
| 17 | Lysogorskiy, Y. et al. "Performant implementation of the atomic cluster expansion (PACE)…" *npj Comput. Mater.* **7**, 97 (2021) | doi:10.1038/s41524-021-00559-9 | Crossref ✔ |
| 18 | Lysogorskiy, Y. et al. "Active learning strategies for atomic cluster expansion models." *Phys. Rev. Mater.* **7**, 043801 (2023) | doi:10.1103/PhysRevMaterials.7.043801 | Crossref ✔ |
| 19 | Drautz, R. "Atomic cluster expansion…" *Phys. Rev. B* **99**, 014104 (2019) | doi:10.1103/PhysRevB.99.014104 | Crossref ✔ |
| 20 | Park, Y. et al. "Scalable Parallel Algorithm for Graph Neural Network Interatomic Potentials in Molecular Dynamics Simulations." *J. Chem. Theory Comput.* **20**, 4857–4868 (2024) | doi:10.1021/acs.jctc.4c00190 | Crossref ✔ |
| 21 | Bartók, A. P. et al. "Gaussian Approximation Potentials…" *Phys. Rev. Lett.* **104**, 136403 (2010) | doi:10.1103/PhysRevLett.104.136403 | Crossref ✔ |
| 22 | Novikov, I. S. et al. "The MLIP package: moment tensor potentials with MPI and active learning." *Mach. Learn.: Sci. Technol.* **2** (2021) | doi:10.1088/2632-2153/abc9fe | Crossref search ✔ (direct DOI lookup timed out; title/journal/volume matched via query) |
| 23 | Zhang, Y. et al. "DP-GEN: A concurrent learning platform…" *Comput. Phys. Commun.* **253**, 107206 (2020) | doi:10.1016/j.cpc.2020.107206 | Crossref ✔ |
| 24 | Schoenholz, S. S., Cubuk, E. D. "JAX, M.D.: A Framework for Differentiable Physics." *NeurIPS* 33 (2020) | arXiv:1912.04232 | arXiv ✔ |
| 25 | Bigi, F., Langer, M., Ceriotti, M. "The dark side of the forces: assessing non-conservative force models for atomistic machine learning" | arXiv:2412.11569 | arXiv ✔ |
| 26 | Fu, X. et al. "Forces are not Enough: Benchmark and Critical Evaluation for Machine Learning Force Fields with Molecular Simulations." *TMLR* (2023) | arXiv:2210.07237 | arXiv ✔ |
| 27 | Han, K. et al. "DistMLIP: A Distributed Inference Platform for Machine Learning Interatomic Potentials" (2025) | arXiv:2506.02023 | arXiv ✔ (preprint) |
| 28 | Liu, X. et al. "Foundation-Model Supervision of Distilled Potentials for Million-Atom Molecular Dynamics" (2026; uses KOKKOS ML-IAP) | arXiv:2610.23371 | arXiv ✔ (preprint) |

### Primary documentation URLs used
- LAMMPS: https://docs.lammps.org/pair_mliap.html, pair_pace.html, pair_quip.html, Build_extras.html, package.html, neighbor.html, neigh_modify.html, fix_ipi.html. Sources were read from `lammps/lammps@develop/doc/src/*.rst` (13 Nov 2026).
- MACE: https://mace-docs.readthedocs.io/en/latest/guide/lammps_mliap.html and /guide/lammps.html; mace-torch 0.3.17 wheel.
- NequIP/Allegro: https://nequip.readthedocs.io/en/latest/integrations/lammps/index.html (+ `mliap.html`, `pair_styles.html`, `openmm.html`), `guide/getting-started/workflow.html`, `guide/accelerations/precision.html`; https://nequip.readthedocs.io/projects/allegro/en/latest/guide/cuequivariance.html and triton.html; https://github.com/mir-group/pair_nequip_allegro.
- DeePMD-kit: https://docs.deepmodeling.com/projects/deepmd/en/latest/ (pages read from tag v3.2.1: `third-party/lammps-command.md`, `freeze/freeze.md`, `freeze/compress.md`, `install/install-lammps.md`, `backend.md`, `test/model-deviation.md`, `model/dpa2.md`, `model/precision.md`, `third-party/ipi.md`, `third-party/gromacs.md`).
- ACE: https://pacemaker.readthedocs.io (docs source in ICAMS/python-ace).
- SevenNet: https://sevennet.readthedocs.io/en/latest/user_guide/lammps_torch.html, lammps_mliap.html, cli.html.
- MTP: https://gitlab.com/ashapeev/interface-lammps-mlip-2, https://gitlab.com/ivannovikov/interface-lammps-mlip-3.
- OpenMM: https://openmm.github.io/openmm-ml/dev/userguide.html; https://docs.openmm.org/latest/api-python/generated/openmm.openmm.PythonForce.html; https://github.com/openmm/openmm-torch.
- GROMACS: https://manual.gromacs.org/current/reference-manual/special/nnpot.html; mdp-options.html; install-guide; source at gitlab.com/gromacs/gromacs `release-2026`.
- i-PI: https://docs.ipi-code.org/ (getting-started, distributed, tutorials).
- CP2K: https://manual.cp2k.org/trunk/methods/machine_learning/ and the NONBONDED input reference.
- ASE: https://docs.ase-lib.org/ase/md.html, https://docs.ase-lib.org/ase/calculators/socketio/socketio.html.
- TorchSim: https://github.com/TorchSim/torch-sim. JAX-MD: https://github.com/jax-md/jax-md.
