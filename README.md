# Improvement of "The rise of AI pricing: Trends, driving forces, and implications for firm performance" (Adams, Fang, Liu and Wang)

Journal of Monetary Economics 157 (January 2026), 103875. Working paper: FRBSF Working Paper 2024-33, revised May 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The project lead
ruled that the study's score stays at 4 of 7: the headline, the rise of AI pricing jobs, decides the score, and it needs private
job postings. What the improvement adds is Python code that draws the model lines of the paper's Figure 5 without MATLAB, and
builds the yearly cost of AI computing that drives them from public data. The model's 2023 adoption rate comes out at 0.0394
against 0.0392 read off the published figure. The repository holds none of the authors' materials: the scripts fetch them.
Everything is in `improved/`.

## Where to get the original materials

- **The paper**: article, https://doi.org/10.1016/j.jmoneco.2025.103875. Working paper (with the Online Appendix),
  https://doi.org/10.24148/wp2024-33. Only the two scripts that read figures off the PDFs need them.
- **The authors' files**: https://github.com/jonathanjadams/rise-of-ai-pricing-theory (one MATLAB script and one workbook, commit
  29f74d1, no licence stated). `improved/code/fetch_inputs.py` downloads them.
- **Epoch AI, "Data on machine learning hardware"** (public, CC BY 4.0): https://epoch.ai/data/ml_hardware.csv, and the archived copy of
  24 November 2024. `fetch_inputs.py` downloads both.
- **Consumer price index** (Bureau of Labor Statistics, series CUUR0000SA0, public): `fetch_inputs.py` downloads it from the
  BLS public API.
- **Job postings**: Lightcast licenses them and the authors may not share them. They are not part of this work.

## Running

Python 3.11 with the packages in `improved/requirements.txt`. GNU Octave 10.3 with the io package for one test. From `improved/`:

    python3 code/fetch_inputs.py
    python3 code/computing_cost.py
    python3 code/run_model.py --cost ours
    python3 code/run_model.py --cost authors
    python3 code/check_against_paper.py

The tests and the other commands are in `improved/README.md`. Everything runs in seconds.
