# Machine-learned interatomic potentials: a four-week course

A 20-day online course on machine-learned interatomic potentials (MLIPs), from the potential-energy surface to simulations of batteries, catalysts and drugs.

**[Open the course →](https://solusegu.github.io/mlip-course/)**

- [Start with Day 1](https://solusegu.github.io/mlip-course/day-01.html)
- [Download the slides](https://solusegu.github.io/mlip-course/MLIP-course.pptx) (PowerPoint)
- [Read it all on one page](https://solusegu.github.io/mlip-course/all.html), for printing or searching

## What it covers

| Part | Topic |
|---|---|
| [Week 1](https://solusegu.github.io/mlip-course/week-1.html) | Foundations: what an MLIP learns and how it sees atoms |
| [Week 2](https://solusegu.github.io/mlip-course/week-2.html) | Building potentials you can trust |
| [Week 3](https://solusegu.github.io/mlip-course/week-3.html) | Simulation methods: from trajectories to properties |
| [Week 4](https://solusegu.github.io/mlip-course/week-4.html) | Applications: batteries, electrolytes, catalysis, pharmaceuticals and more |
| Field guides | [Learning schemes](https://solusegu.github.io/mlip-course/learning-schemes.html) and [reaction conditions](https://solusegu.github.io/mlip-course/reaction-conditions.html) |
| [Bonus](https://solusegu.github.io/mlip-course/bonus.html) (optional) | Constant-potential DFT and electronic structure |

Each day has an explanation with figures, a reading list, a lab, worked problems and a self-check, and takes about 3 to 5 hours.

## Who it is for

Graduate students and researchers who know basic DFT and molecular dynamics, and some Python. No machine-learning background is assumed.

## What the labs need

Python 3.11+, PyTorch, `ase`, `mace-torch`, `nequip`, `fairchem-core` and `phonopy`. A GPU helps from week 2. Google Colab may be enough for the shorter labs; Days 16–18 need more GPU time. [Appendix C](https://solusegu.github.io/mlip-course/appendices.html#appx-c) lists the software by task.

## In this repository

| Folder | What is in it |
|---|---|
| [`notebooks/`](notebooks) | Ready-made Google Colab notebooks for the labs |
| [`labs/`](labs) | Python code used in the labs, including nine physics checks that work with any MLIP and need no DFT |
| [`compute/`](compute) | Scripts and results behind the computed figures and tables |
| [`research/`](research) | Notes and evidence behind the "Models in use and why" tables |
| [`build/`](build), [`modules/`](modules), [`deck/`](deck) | Sources of the website and the slides |
| [`docs/`](docs) | The published website and slides |

To edit or rebuild the course, see [BUILD-NOTES.md](BUILD-NOTES.md).

## Questions and corrections

Found a mistake or have a question? [Open an issue](https://github.com/solusegu/mlip-course/issues).

