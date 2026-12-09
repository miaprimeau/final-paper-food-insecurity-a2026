# What predicts national food insecurity? An elastic net on a global FIES panel

Individual final paper, MATH60033A (HEC Montréal), Mia Primeau.

## Reproduce everything

From this folder, with Python 3.10 or newer:

```bash
pip install -r requirements.txt
python get_data.py       # downloads once, caches in data/raw/, builds data/processed/panel.csv
python run_model.py      # all models, benchmarks, robustness runs and figures (under a minute)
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
| `_superseded/` | An earlier version of the pipeline, kept for the record; not used. |

## Seeds and provenance

Seed 60033 for every random step. Download dates and sources are recorded in
`results/tables/data_report.md` and `results/tables/variables.csv`.
