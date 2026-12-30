# Improvement report: The rise of AI pricing

| | |
|---|---|
| Study | The rise of AI pricing: Trends, driving forces, and implications for firm performance |
| Authors | Jonathan J. Adams, Min Fang, Zheng Liu and Yajie Wang, 2026 |
| Version used | Journal of Monetary Economics 157 (January 2026), 103875, https://doi.org/10.1016/j.jmoneco.2025.103875; for the Online Appendix, FRBSF Working Paper 2024-33, revised May 2025, https://doi.org/10.24148/wp2024-33 |
| Census score before | 3 of 6: data private. The authors published the yearly series behind the headline, not the job postings or the code that makes it |
| Census score after | 3 of 6, no change, by the ruling of the project lead of 22 December 2026 (section 1). Marks "our translation", "our code" and "inputs taken as printed" |
| Date | 21 December 2026; second check 22 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 5.29 dollars at API list prices: 3.24 for the code and its checks and 2.05 for the second check |

## 1. Summary
The score does not move. The project lead ruled on 22 December 2026 that it stays at 3 of 6, because the headline decides it:
the rise of the share of AI pricing jobs rests on private job postings, and this work cannot reproduce it. The ruling does not
use the secondary result below. Had the study been scored on Figure 5, this work would have reproduced it, and that would have
put it at 5 of 6.

What can now be run: the authors' script for the paper's model needs MATLAB, a paid program, and the series that drives the
model came as typed numbers with no code. This work adds a Python translation of the script and code that builds that series,
the yearly cost of AI computing, from public data. The model's 2023 adoption rate comes out at 3.94 percent against 3.92
percent read off the published Figure 5b.

## 2. What the authors published
- **GitHub**, https://github.com/jonathanjadams/rise-of-ai-pricing-theory, last changed 2 February 2026: one MATLAB script
  that draws Figure 5, one workbook with the yearly and by-size series, and a readme. No licence is stated.
  Unchanged, the script stops in GNU Octave 10.3 at its line 63, a MATLAB function for reading spreadsheets.
- Searched on 21 December 2026 with nothing more found: GitHub, OSF, Harvard Dataverse, Zenodo, DataCite, Mendeley Data
  (its search does not filter by title) and the pages of the four authors.
- Not seen: the article's supplementary material. The publisher's site refuses scripts.
- The paper says of the job postings: "The authors do not have permission to share data" (article, PDF page 24).

## 3. What was improved
- **The model in Python** (`code/model.py`, `code/run_model.py`). A function by function translation of the script, with
  its line numbers. It draws the four panels of Figure 5. Two parts of the script that no figure uses are not translated:
  an elasticity (lines 88 to 91) and two slopes (lines 124 to 134).
- **The computing cost from public data** (`code/computing_cost.py`). The Online Appendix (working paper, PDF pages 102
  and 103) describes the steps and the authors published no code for them. The code takes Epoch AI's table of graphics
  cards and the consumer price index and gives dollars per unit of speed by year.
- **A reader of the published figure** (`code/read_figure5.py`). Figure 5 prints no values, so the solid lines were read
  off the images to have something to compare with.

## 4. How it was checked
The agent that wrote the code ran the checks. A second agent of the same model then ran everything again in a fresh
folder, with the same numbers, read the translation line by line and corrected what is listed at the end of this section.
The files are `out/checks.txt`, `test/RESULT.txt` and `test/WHOLE-LINE.txt`.

| Check | Result |
|---|---|
| Computing cost against Table F1 (working paper, PDF page 102) | 13 of 13 computed years equal at the printed digits: 9 years with cards and 4 interpolated between them. The 14th, 2023, is taken as printed |
| Computing cost against the authors' workbook | largest gap 0.02 percent, in an interpolated year; 0.0002 percent in the years with cards |
| Python model against the authors' own script, run in GNU Octave with its import and plot lines replaced | every series equal to nine digits |
| Figure 5a, trend in 2010 | 0.490 against 0.488 read off |
| Figure 5b, adoption rate in 2023 | 0.0394 against 0.0392 read off |
| Figure 5c, AI share of pricing labor in 2023 | 0.0214 against 0.0213 read off |
| Figure 5d, AI share of the largest firms | 0.0347 against 0.0346 read off |
| The other 53 yearly or by-size points of the article's figure, none set apart | 48 within 4 percent or one pixel, 2 outside, 3 cannot be read |
| The published lines between those points, wherever they can be seen (article, 1,669 image columns) | all within 4 percent or one pixel |
| Input formulas against a numerical solution of the firm's problem | equal |

What fell short, and what the checks cannot show:
- The rule was set before the figure was read, and it covered every point. Five points of the article's figure do not
  meet it. In all five the dashed data line lies on the solid line: 2012 and 2014 in panel (b), 2014 in panel (c), and two
  sizes in the flat part of panel (d). After this first reading, points that the data line touches were set apart: 15 of
  the 53, of which 10 are within the tolerance. The other 38 are all within it.
- In the working paper's copy of the figure one readable point of 38 is outside the tolerance, at the corner where the
  line of panel (d) leaves zero.
- For panel (d) the heights were read at the model's own sales values, so the check covers the heights and not the
  horizontal position.
- The 2017 value of Table F1 is not an independent check. It decided which cards count (section 6).
- Figure 5 is a weak test of the cost series. The two other ways to count cards give an adoption rate 3 percent above and
  3 percent below the published line, which also pass at 4 percent. Table F1 is the test that tells them apart.
- No value compared with the figure comes from a file of the authors: their files do not hold the model's results. The
  years and the dashed data lines do come from their workbook.

Corrected in the second check: the flag for hidden points had also marked the free ends of lines, among them the main
point of panel (b) (`code/read_figure5.py`), and the list of cards used held one card of 2008 that enters no average
(`code/computing_cost.py`). A test was added for each. No model value moved.

A difference between the paper and the script. The paper gives a condition for a firm to adopt AI pricing (condition 17,
article, PDF page 19). It implies a smallest market size that adopts. Three versions of that size exist:

| Version | Size, relative to the script's |
|---|---|
| The script's formula (its line 37), which drew Figure 5 | 1 |
| The closed form printed in the Online Appendix, E.1.3 (working paper, PDF page 98) | 6.1 |
| Condition 17 solved exactly at the printed fixed cost of 0.085, confirmed by numerical solution | 7.2 |

The script and the exact solution differ in one place, the power on the fixed cost: one in the script, 0.2 in the exact
solution. They agree if the fixed cost is 0.0000044, and with that value Figure 5 is unchanged. With the exact solution at
0.085 the adoption rate of 2023 would be 0.0002 percent, and no market size of panel (d) would adopt. The script's formula
is the default here, because it made the published figure. We do not know which version the authors intend, and they
have not been asked.

## 5. What it does not do
- It does not reproduce the headline, the rise of the share of AI pricing jobs among pricing jobs from 0.12 percent in
  2010 to 1.34 percent in early 2024. That needs the private job postings. The project lead ruled that the headline decides the
  score, so the score stays at 3 of 6.
- It does not reproduce the regressions on firm growth, markups and stock returns.
- The dashed data lines of panels (b), (c) and (d) are the authors' published numbers, not computed here.
- It does not judge the model or its parameter values.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that move the result:
- **Which cards count as "GeForce".** Cards named GeForce or GTX, and the TITAN Xp, without the Titan V. The appendix
  does not say how TITAN cards are treated. The printed 2017 value (0.100) decided it: only this choice gives it. With it,
  2017 equals the value in the authors' workbook to 3 parts in 10 million. No other year depends on it. The other two
  choices give a 2023 adoption rate of 4.03 and 3.80 percent, against 3.94, and 3.92 read off the figure.
- **The 2023 computing cost.** The one GeForce card of 2023 in the public table has no price, in any copy looked at. The
  printed 0.017 is used. Without it, a trend fitted on 2010 to 2022 gives an adoption rate of 3.61 percent, which is
  outside 4 percent of the published line.

## 7. How to get the data
Nothing here needs a request. `code/fetch_inputs.py` downloads the authors' workbook and script from their repository,
Epoch AI's table (CC BY 4.0; Epoch AI, "Data on machine learning hardware", epoch.ai) and the consumer price index
(Bureau of Labor Statistics, series CUUR0000SA0). The repository holds none of these files. The job postings belong to
Lightcast, which licenses them.

## 8. How to run it
Python 3.11 with the packages in `requirements.txt`. GNU Octave 10.3 with the io package for one test.
From the folder `improved/`:

    python3 code/fetch_inputs.py
    python3 code/computing_cost.py
    python3 code/run_model.py --cost ours

The other commands are in `README.md` of that folder. Everything runs in seconds.

## 9. Files
All in the folder `improved/`.
- `code/`: the six scripts.
- `inputs/`: `targets.tsv`, the printed values of Table F1, and `SOURCES.tsv`, the address and sha256 of each input. The
  downloads land here.
- `out/`: the computing cost, the model series, Figure 5, the values read off the published figure, the checks and the
  choices.
- `test/`: the tests and their results.
- The authors' files carry no licence, so the scripts fetch them and the repository does not hold them. The same holds for
  the two PDFs of the paper.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
