# The stylized model of "The rise of AI pricing", without MATLAB and from public computing costs

An improvement of the reproducibility of Adams, Fang, Liu and Wang, "The rise of AI pricing: Trends, driving forces, and
implications for firm performance", Journal of Monetary Economics 157 (2026), 103875. Not the authors' code.
See [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md) for what was done, how it was checked and what it does not do.
The project lead ruled that the study's score stays at 4 of 7, because the headline needs private job postings.

The model lines of Figure 5 are computed here in Python. The one series that drives the model, the yearly cost of AI
computing, is built from public graphics card prices and the consumer price index. The job postings behind the paper's
headline are private and are not part of this.

## Run

From this folder (`improved/`):

    pip install -r requirements.txt
    python3 code/fetch_inputs.py              # downloads the inputs, writes inputs/SOURCES.tsv
    python3 code/computing_cost.py            # out/computing_cost.csv
    python3 code/run_model.py --cost ours     # out/fig5_*_ours.csv and out/fig5_ours.png (not kept here: it also draws the data lines of the authors)
    python3 code/run_model.py --cost authors  # the same with the authors' own cost series

To repeat the comparison with the published figure (reading the images needs the two PDFs, which are not here, and the scripts
stop with one line saying where to get them; the values read off them are in out/fig5_read_off.csv, so `check_against_paper.py`
runs without them):

    python3 code/read_figure5.py --wp <working paper PDF> --jme <article PDF>
    python3 code/check_against_paper.py       # out/checks.txt and out/checks.tsv

To repeat the tests (GNU Octave with the io package is needed for the first):

    python3 test/make_octave_copy.py
    (cd test/work && octave-cli authors_octave.m)
    python3 test/run_tests.py                 # test/RESULT.txt
    python3 test/whole_line.py --wp <working paper PDF> --jme <article PDF>   # test/WHOLE-LINE.txt

## Scripts

| File | What it does |
|---|---|
| code/fetch_inputs.py | downloads every input and checks its sha256 |
| code/computing_cost.py | cards and price index to dollars per GFLOPS by year. Switches: `--table` (archived or present copy), `--titan` (which TITAN cards count) |
| code/model.py | the model, function by function, with the line numbers of the authors' script |
| code/run_model.py | the four panels of Figure 5 |
| code/read_figure5.py | reads the solid lines off the published images |
| code/check_against_paper.py | every comparison with the paper |
| test/ | the authors' script in Octave against the Python values, the formulas against a numerical solution, and the whole published line against ours |

## Inputs

| Input | Source | Access |
|---|---|---|
| Moments_for_Model.xlsx, ai_pricing_model.m | the authors' repository, github.com/jonathanjadams/rise-of-ai-pricing-theory, commit 29f74d1 | public, no licence stated, so not copied here |
| Graphics cards | Epoch AI, "Data on machine learning hardware", archived copy of 24 November 2024 and present copy | public, CC BY 4.0 |
| Consumer price index | Bureau of Labor Statistics, series CUUR0000SA0 | public |
| inputs/targets.tsv | Table F1 of the working paper, typed by us | printed values |

The scripts that need a file left out of this repository stop with one line that says what is missing and where to get it.
