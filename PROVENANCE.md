# Provenance

Where every number in the paper comes from, and how to check it.

## Data sources
Downloaded by `get_data.py` and cached in `data/raw/`. The analysis runs from these cached files, not from live servers.

- FAOSTAT Suite of Food Security Indicators (FIES outcomes and food security predictors)
- World Bank World Development Indicators (WDI) and Worldwide Governance Indicators (WGI)
- Our World in Data (ERA5 temperature series, UCDP conflict death rate)
- UNDP Human Development Report 2025 (HDI)

## Where the details are
- `results/tables/data_report.md`: for each variable, its source, series code, family, coverage and share missing, then the downloads that failed (if any) and the download dates.
- `results/tables/variables.csv`: source, code, family and the paper it comes from, for each column.
- `data/raw/download_log.csv`: the date and time of each download (UTC).

## Stated assumption
Our World in Data lists UCDP conflict deaths only for countries and years where deaths occurred. Country-years that are absent are set to 0 in `get_data.py`. The counts are written in `data_report.md`.

## Seeds
Seed 60033 (the course seed) for every random step in `run_model.py`.

## Earlier runs
`results/model_run1_without_faostat/` and `results/model_run2_with_faostat/` are earlier runs of the same pipeline, kept for transparency. The paper reports the final run in `results/model/`.
