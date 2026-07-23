# When Caution Kills: Computational Tests of Kinetic Latching Theory (KLT-D)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21515405.svg)](https://doi.org/10.5281/zenodo.21515405)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0004--1485--8638-green.svg)](https://orcid.org/0009-0004-1485-8638)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-blue.svg)](https://creativecommons.org/licenses/by/4.0/)

Official repository for the research paper: **"When Caution Kills: Computational Tests of Kinetic Latching Theory (KLT-D)"** by **Pulkit Verma**.

---

## 📌 Abstract

We present a reproducible computational laboratory for **Kinetic Latching Theory — Destination Formulation (KLT-D)**, which reframes navigation under multiplicative risk as maximizing first-passage probability to a goal before ruin or exhaustion, rather than maximizing expected progress. 

Two layers of evidence are reported:
1. **Closed-form-backed diffusion experiments:** The Latch–Ruin–Exhaustion (LRE) theorem holds cleanly (Monte Carlo arrival matches analytic first-passage formula with max error 0.0134 over 36 parameter pairs; arrival is exponential in drift-over-variance; floor distance buys survival; critical volatility $\Sigma^* \approx 0.447$ renders goal unreachable).
2. **Blind seven-archetype tournament:** Pitted under a commensurate exhaustion clock. Highest arrival is achieved by `RecklessInnovator` (53.82%); `GreedyGambler` is destroyed by ruin (43.71%); and `Variance-Penalized Latch` (VPL) does not dominate (0.87% arrival, rank 5 of 7). Experiment E6 explains why: VPL suppresses autocorrelated RS noise, but cannot filter memoryless Luck—an irreducible moral-luck floor.

---

## 📂 Repository Contents

| File / Folder | Purpose |
|--------------|---------|
| `paper.tex` | Main LaTeX source code (compilable) |
| `references.bib` | BibTeX bibliography database |
| `paper.pdf` | Compiled PDF research paper |
| `figures/` | All 7 high-resolution generated figures (`.png`) |
| `KLT-D_Research_Paper.docx` | Word export version |
| `paper.md` | Markdown version |
| `generate_paper_docx.py` | Script to generate Word doc from CSVs |
| `inject_numbers.py` | Script to inject simulation numbers |
| `CITATION.cff` | Citation File Format metadata |
| `CITATION.bib` | BibTeX citation file |
| `Makefile` | Build automation for LaTeX |

---

## 🛠️ Compiling the Paper locally

Requires a LaTeX distribution (MiKTeX, TeX Live, or [Tectonic](https://tectonic-typesetting.github.io/)).

```bash
pdflatex paper.tex
bibtex paper
pdflatex paper.tex
pdflatex paper.tex
```

Or using `Makefile`:
```bash
make
```

---

## 📜 Citation

If you use this work or codebase, please cite it using:

### BibTeX
```bibtex
@misc{verma2026klt_d,
  author       = {Pulkit Verma},
  title        = {When Caution Kills: Computational Tests of Kinetic Latching Theory (KLT-D)},
  month        = jul,
  year         = 2026,
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.21515405},
  url          = {https://doi.org/10.5281/zenodo.21515405}
}
```

### Zenodo Record & ORCID
* **Zenodo DOI:** [10.5281/zenodo.21515405](https://doi.org/10.5281/zenodo.21515405)
* **Author ORCID:** [0009-0004-1485-8638](https://orcid.org/0009-0004-1485-8638)
