# Who is held back in online learning? NCA across 77 countries

Code and result tables for the manuscript "Who is held back in online learning? Minimum levels of teacher support and digital readiness among university students in 77 countries, with Indonesia as a focal case".

## Data
The analysis uses the public first-wave file of the COVID-19 Global Student Survey (Aristovnik et al., 2021, *Data in Brief* 39, 107659, doi:10.1016/j.dib.2021.107659), available on Mendeley Data under CC BY 4.0: https://data.mendeley.com/datasets/88y3nffs82. The data file is **not** redistributed here. Download `final dataset 1st wave.csv` (semicolon-separated), put it in a folder `data/` next to `code/`, or set the environment variable `GSS_DATA` to its path.

## How to run
```
pip install -r requirements.txt
cd code
sh run_all.sh
```
Scripts run in order and write Excel tables and figures into the working folder:

| Script | Content |
|---|---|
| `load.py`, `nca.py` | Data loading, item mapping; CE-FDH ceiling with accuracy (greedy peeling), bottleneck levels, permutation test |
| `00_scores.py` | Construct scores (item means, 0-100) |
| `01_nca_pooled_and_country.py` | Pooled NCA (Table II), bottleneck levels (Table S4), country effect sizes on subsamples of 100 (Table S5, Figure 1) |
| `02_heldback_and_regression.py` | Held-back shares and logistic regression (Table III), country correlations, fixed-effects regression (Table S2) |
| `03_sensitivity_accuracy_target.py` | Ceiling accuracy 99.5/99/98% and outcome targets 70/75/80 (Table S1) |
| `04_reliability_groups_equal_n.py` | Cronbach's alpha (Table I), sample description, Indonesia NCA, readiness groups on subsamples of 300 (Table S3) |
| `05_confidence_intervals_diagnostics.py` | Country-cluster bootstrap CIs, chi-square, Fisher test, VIF |
| `06_figures.py` | Figures 1 and 2 |

All random seeds are fixed. `results/` holds the output tables of the version used in the manuscript.

## Licence
Code: MIT. Result tables: CC BY 4.0.
