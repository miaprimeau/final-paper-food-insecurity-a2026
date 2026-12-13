# Which determinants predict national food insecurity? An elastic net analysis of 157 countries, 2015–2023

Individual final paper, MATH60033A (HEC Montréal), Mia Primeau.

## Reproduce everything

From this folder, with Python 3.12 (the version this was tested with):

```bash
pip install -r requirements.txt
python run_model.py      # uses the cached data already in data/ (a few minutes)
python get_data.py       # optional: re-downloads the sources and rebuilds data/processed/panel.csv
```

Read `results/tables/data_report.md` (what was downloaded, what failed, coverage) and then
`results/model/summary.md` (every result the paper reports).

Offline checks, no internet needed:

```bash
python get_data.py --selftest    # the parsing code on small made-up inputs
python run_model.py --selftest   # the whole model pipeline on a made-up panel, with leakage checks
```

## What is where

| Path | Content |
|---|---|
| `get_data.py` | Downloads FAOSTAT (FIES and food security indicators), World Bank WDI and WGI, Our World in Data temperature, UNDP HDI. Writes the panel, the data report and `variables.csv` (source, code, family and article for each column). |
| `run_model.py` | Elastic net with expanding-window cross-validation by year, benchmarks (training mean, persistence, OLS, lasso, ridge), country-bootstrap intervals, stability selection, robustness runs. Every modelling choice is a constant at the top of the file. |
| `data/raw/` | Cached downloads (the analysis runs from these, not from live servers). |
| `data/processed/panel.csv` | One row per country-year, 2015-2023. |
| `results/tables/` | Data report and variable list. |
| `results/model/` | `summary.md`, then one folder per run: `main`, `severe`, `gap2020`, `log_outcome`. |
| `results/model_run1_without_faostat/`, `results/model_run2_with_faostat/` | Earlier runs of the same pipeline, kept for transparency (run 1 without the FAOSTAT predictors, run 2 with them). The paper reports the final run in `results/model/`. |

## Seeds and provenance

Seed 60033 for every random step. Download dates and sources are recorded in
`results/tables/data_report.md` and `results/tables/variables.csv`. See `PROVENANCE.md` for the sources and the one stated assumption.
