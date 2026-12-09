# Model results

Written by run_model.py on 2026-12-03 17:12. Seed 60033.

The specification was revised AFTER two earlier scorings of the test years (see settings: 'revisions'). The revisions were motivated by missing data and the literature, not by test scores, but the test years are no longer untouched and the paper must say so. Each run still scores the test years once. Earlier results are kept in results/model_run1_* and results/model_run2_*. Runs: main, severe, gap2020, log_outcome.

Coefficients come from a model whose variables were selected on the same data: they carry no valid standard errors or p-values (chapter 05). Selection frequencies are reported instead. Associations only, no causal claim.

The models use predictors from the SAME year as the outcome, so the test is a 'nowcast' of later years from their own conditions, not a forecast. Persistence uses last year's observed outcome, information the other models do not get.

Limits to state in the paper (added after review): (1) R2 uses the test-sample mean as reference and is dominated by differences BETWEEN countries (about 97% of the outcome variance); the models do not track year-to-year change within a country. (2) FIES values are 3-year averages, so the last training label (2020) and the first test label (2021) share two survey years, which flatters the test scores slightly; gap2020 only partly removes this. (3) Missing predictors in test rows are filled with the training median, and a predictor missing in over half the test rows was dropped. (4) The bootstrap intervals resample test countries and do not include the uncertainty of refitting the models. (5) Stability selection resamples countries at full size, not the half-size subsamples of the original method, so the threshold has no formal error-control meaning; signs of correlated variables (governance, life expectancy, water and sanitation) are not individually interpretable. (6) Headline predictions are not limited to 0-100; the clipped rows are post-hoc.

## Run: main

Outcome `fies_mod_sev`. Training rows 716 (148 countries, years 2015-2020); test rows 429 (151 countries, years 2021-2023). 39 predictors.

Tuning (expanding window by year): alpha = 0.02593, l1_ratio = 0.1 (1 = lasso). One-standard-error alpha = 0.2272. Lasso alpha = 0.07675; ridge alpha = 6.813.

CV mean squared error of the chosen elastic net: expanding window 80.592; grouped by country (5 folds) 108.576. The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 10.38 [9.01, 11.74] | 7.89 [6.88, 8.96] | 0.813 | 420 | 149 |
| elastic_net_1se | 10.61 [9.23, 11.95] | 8.07 [7.03, 9.16] | 0.805 | 420 | 149 |
| lasso | 10.38 [9.06, 11.72] | 7.90 [6.93, 8.98] | 0.813 | 420 | 149 |
| ridge | 10.43 [9.05, 11.83] | 7.93 [6.95, 9.01] | 0.812 | 420 | 149 |
| ols | 12.60 [9.50, 16.71] | 8.31 [7.15, 9.69] | 0.725 | 420 | 149 |
| training_mean | 24.23 [21.69, 26.80] | 19.80 [17.63, 22.05] | -0.017 | 420 | 149 |
| persistence | 2.04 [1.74, 2.32] | 1.37 [1.18, 1.56] | 0.993 | 420 | 149 |

Scored on 420 of 429 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

Post-hoc sensitivity (added after the test years were seen; point estimates only, no intervals):

| sample | elastic_net | elastic_net_1se | lasso | ridge | ols | training_mean | persistence |
|---|---|---|---|---|---|---|---|
| common_clipped_0_100 | 10.38 | 10.61 | 10.37 | 10.43 | 10.55 | 24.23 | 2.04 |
| common_without_worst_row | 10.19 | 10.45 | 10.20 | 10.23 | 12.45 | 24.12 | 2.04 |

Values are RMSE. row removed: AFG 2023.

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | -0.24 | [-0.57, +0.09] | 0.93 |
| elastic_net minus lasso | +0.00 | [-0.12, +0.12] | 0.50 |
| elastic_net minus ridge | -0.05 | [-0.15, +0.05] | 0.81 |
| elastic_net minus ols | -2.23 | [-6.09, +0.05] | 0.94 |
| elastic_net minus training_mean | -13.86 | [-16.14, -11.72] | 1.00 |
| elastic_net minus persistence | +8.34 | [+7.02, +9.66] | 0.00 |

Elastic net keeps 39 of 39 predictors at the chosen alpha.

### Stability selection (200 resamples of training countries)

Refits at the one-standard-error penalty (alpha = 0.2272). When that penalty is weak it selects almost every predictor and says little; the LASSO columns (lasso at its own one-SE penalty) are the more selective view. The CV-minimum penalty is tuned for prediction and lets weak variables in, so its frequencies are shown beside, for comparison only.

Selected in at least 60% of resamples at the one-SE penalty: 39 predictors. A sign that flips between resamples (share positive far from 0 or 1) means the direction is not established even if the variable is selected.

| predictor | family | frequency (one-SE) | share positive when selected | frequency (CV minimum) | coefficient per SD (CV minimum fit) | LASSO frequency (its one-SE) | LASSO share positive |
|---|---|---|---|---|---|---|---|
| cereal_import_dependency | trade | 1.00 | 0.99 | 1.00 | +1.376 | 0.95 | 1.00 |
| inflation | macro | 1.00 | 1.00 | 1.00 | +2.201 | 1.00 | 1.00 |
| sanitation_basic | health/infrastructure | 1.00 | 0.00 | 1.00 | -4.905 | 0.92 | 0.00 |
| wgi_rule_of_law | governance | 1.00 | 0.00 | 0.99 | -6.065 | 0.92 | 0.00 |
| water_basic | health/infrastructure | 1.00 | 0.01 | 0.99 | -2.447 | 0.67 | 0.01 |
| pop_0_14_pct | demographic | 1.00 | 1.00 | 0.99 | +2.708 | 0.64 | 1.00 |
| unemployment | macro | 1.00 | 0.99 | 1.00 | +1.977 | 0.97 | 1.00 |
| electricity_access | health/infrastructure | 1.00 | 0.00 | 1.00 | -5.469 | 0.88 | 0.00 |
| dietary_energy_adequacy | agriculture | 1.00 | 0.00 | 0.99 | -2.651 | 0.99 | 0.00 |
| life_exp_male | social | 0.99 | 0.01 | 0.95 | +0.041 | 0.23 | 0.00 |
| temp_anomaly_c | climate | 0.99 | 0.93 | 1.00 | +0.464 | 0.81 | 0.98 |
| life_exp_female | social | 0.99 | 0.01 | 0.96 | -0.799 | 0.39 | 0.01 |
| food_supply_variability | agriculture | 0.99 | 0.35 | 0.99 | -0.343 | 0.69 | 0.34 |
| food_imports_share_exports | trade | 0.99 | 0.96 | 1.00 | +1.452 | 0.92 | 0.99 |
| protein_supply | agriculture | 0.99 | 0.01 | 0.99 | -1.141 | 0.63 | 0.00 |
| fdi_inflow_pct_gdp | macro | 0.99 | 0.04 | 0.99 | -0.650 | 0.78 | 0.01 |
| urban_pop_pct | demographic | 0.99 | 0.94 | 1.00 | +1.751 | 0.85 | 0.99 |
| water_safely_managed | health/infrastructure | 0.99 | 0.11 | 1.00 | -1.751 | 0.73 | 0.05 |
| caloric_losses | agriculture | 0.98 | 0.93 | 1.00 | +1.538 | 0.89 | 0.95 |
| irrigated_share_arable | agriculture | 0.98 | 0.11 | 0.99 | -0.353 | 0.76 | 0.07 |
| malaria_incidence | health/infrastructure | 0.98 | 0.95 | 1.00 | +0.885 | 0.56 | 0.88 |
| ghg_total_mt | climate | 0.98 | 0.05 | 1.00 | -1.458 | 0.83 | 0.01 |
| gdp_pc_ppp | macro | 0.97 | 0.02 | 1.00 | -1.290 | 0.43 | 0.00 |
| temp_mean_c | climate | 0.97 | 0.95 | 1.00 | +1.272 | 0.78 | 0.96 |
| life_exp_ratio_f_m | social | 0.97 | 0.44 | 0.98 | +0.118 | 0.60 | 0.49 |
| conflict_death_rate | conflict | 0.97 | 0.40 | 0.97 | +0.010 | 0.58 | 0.40 |
| nonstaple_energy_share | agriculture | 0.96 | 0.93 | 0.99 | +2.307 | 0.68 | 0.98 |
| wgi_corruption_control | governance | 0.95 | 0.10 | 0.99 | -0.828 | 0.14 | 0.00 |
| co2_per_capita | climate | 0.95 | 0.08 | 0.99 | -0.588 | 0.68 | 0.03 |
| food_production_index | agriculture | 0.95 | 0.31 | 0.99 | -0.150 | 0.67 | 0.36 |
| sanitation_safely_managed | health/infrastructure | 0.95 | 0.60 | 0.98 | +1.371 | 0.54 | 0.85 |
| wgi_voice_accountability | governance | 0.94 | 0.71 | 0.99 | +1.107 | 0.40 | 0.85 |
| secondary_enrol_female | social | 0.94 | 0.88 | 0.98 | +0.756 | 0.76 | 0.92 |
| wgi_political_stability | governance | 0.94 | 0.54 | 0.98 | +0.456 | 0.26 | 0.60 |
| wgi_regulatory_quality | governance | 0.94 | 0.13 | 0.97 | +0.445 | 0.18 | 0.16 |
| pop_growth | demographic | 0.94 | 0.29 | 1.00 | -1.190 | 0.65 | 0.05 |
| fat_supply | agriculture | 0.93 | 0.29 | 0.98 | -1.019 | 0.18 | 0.16 |
| hdi | macro | 0.92 | 0.12 | 1.00 | +2.285 | 0.07 | 0.50 |
| wgi_gov_effectiveness | governance | 0.86 | 0.27 | 0.99 | +2.399 | 0.10 | 0.76 |

Lasso at its own one-SE penalty (alpha = 0.2272; added after the first runs, because the elastic net chosen by CV kept nearly everything): 26 predictors selected in at least 60% of resamples.

By family (at least one member selected, elastic net one-SE):

| family | predictors | frequency |
|---|---|---|
| agriculture | 8 | 1.00 |
| climate | 4 | 1.00 |
| demographic | 3 | 1.00 |
| governance | 6 | 1.00 |
| health/infrastructure | 6 | 1.00 |
| macro | 5 | 1.00 |
| social | 4 | 1.00 |
| trade | 2 | 1.00 |
| conflict | 1 | 0.97 |

OLS benchmark checks (training rows): Breusch-Pagan LM 141.8, p = 1.35e-13; range of binned mean residuals = 1.11 residual SDs (see ols_residuals.png for curvature).

Predictors not used:

- `staple_energy_share`: exactly 100 minus nonstaple_energy_share, which is in the model
- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; replaced by conflict_death_rate (UCDP), whose blanks are set to 0 by a stated assumption in get_data.py
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 56% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 72% of training rows

## Run: severe

Outcome `fies_severe`. Training rows 667 (142 countries, years 2015-2020); test rows 403 (143 countries, years 2021-2023). 39 predictors.

Tuning (expanding window by year): alpha = 0.005092, l1_ratio = 1.0 (1 = lasso). One-standard-error alpha = 0.005092. Lasso alpha = 0.005092; ridge alpha = 0.03162.

CV mean squared error of the chosen elastic net: expanding window 35.725; grouped by country (5 folds) 56.302. The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 10.04 [5.89, 15.15] | 5.41 [4.48, 6.70] | 0.275 | 392 | 142 |
| elastic_net_1se | 10.04 [5.89, 15.15] | 5.41 [4.48, 6.70] | 0.275 | 392 | 142 |
| lasso | 10.04 [5.89, 15.15] | 5.41 [4.48, 6.70] | 0.275 | 392 | 142 |
| ridge | 11.62 [5.89, 18.24] | 5.54 [4.50, 7.04] | 0.029 | 392 | 142 |
| ols | 12.87 [5.88, 20.65] | 5.62 [4.48, 7.32] | -0.190 | 392 | 142 |
| training_mean | 11.84 [9.16, 14.32] | 8.39 [7.09, 9.81] | -0.008 | 392 | 142 |
| persistence | 1.07 [0.91, 1.24] | 0.69 [0.59, 0.81] | 0.992 | 392 | 142 |

Scored on 392 of 403 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

Post-hoc sensitivity (added after the test years were seen; point estimates only, no intervals):

| sample | elastic_net | elastic_net_1se | lasso | ridge | ols | training_mean | persistence |
|---|---|---|---|---|---|---|---|
| common_clipped_0_100 | 6.98 | 6.98 | 6.98 | 7.06 | 7.12 | 11.84 | 1.07 |
| common_without_worst_row | 6.70 | 6.70 | 6.70 | 6.79 | 6.86 | 11.62 | 1.08 |

Values are RMSE. row removed: CAF 2022.

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | identical predictions (CV chose the same model) | - | - |
| elastic_net minus lasso | identical predictions (CV chose the same model) | - | - |
| elastic_net minus ridge | -1.58 | [-3.25, +0.03] | 0.83 |
| elastic_net minus ols | -2.82 | [-5.73, +0.07] | 0.78 |
| elastic_net minus training_mean | -1.80 | [-6.33, +2.92] | 0.78 |
| elastic_net minus persistence | +8.97 | [+4.86, +14.05] | 0.00 |

Elastic net keeps 35 of 39 predictors at the chosen alpha.

### Stability selection (200 resamples of training countries)

Refits at the one-standard-error penalty (alpha = 0.005092). When that penalty is weak it selects almost every predictor and says little; the LASSO columns (lasso at its own one-SE penalty) are the more selective view. The CV-minimum penalty is tuned for prediction and lets weak variables in, so its frequencies are shown beside, for comparison only.

Selected in at least 60% of resamples at the one-SE penalty: 39 predictors. A sign that flips between resamples (share positive far from 0 or 1) means the direction is not established even if the variable is selected.

| predictor | family | frequency (one-SE) | share positive when selected | frequency (CV minimum) | coefficient per SD (CV minimum fit) | LASSO frequency (its one-SE) | LASSO share positive |
|---|---|---|---|---|---|---|---|
| secondary_enrol_female | social | 1.00 | 0.77 | 1.00 | +0.370 | 1.00 | 0.77 |
| temp_mean_c | climate | 1.00 | 0.34 | 1.00 | -0.264 | 1.00 | 0.34 |
| electricity_access | health/infrastructure | 1.00 | 0.01 | 1.00 | -8.422 | 1.00 | 0.01 |
| sanitation_safely_managed | health/infrastructure | 1.00 | 0.99 | 1.00 | +2.660 | 1.00 | 0.99 |
| inflation | macro | 1.00 | 1.00 | 1.00 | +1.585 | 1.00 | 1.00 |
| life_exp_female | social | 1.00 | 0.00 | 1.00 | -39.720 | 1.00 | 0.00 |
| cereal_import_dependency | trade | 0.99 | 0.96 | 0.99 | +1.030 | 0.99 | 0.96 |
| malaria_incidence | health/infrastructure | 0.99 | 0.61 | 0.99 | +0.554 | 0.99 | 0.61 |
| water_safely_managed | health/infrastructure | 0.99 | 0.11 | 0.99 | -1.931 | 0.99 | 0.11 |
| food_imports_share_exports | trade | 0.99 | 0.95 | 0.99 | +1.291 | 0.99 | 0.95 |
| urban_pop_pct | demographic | 0.99 | 0.55 | 0.99 | +0.000 | 0.99 | 0.55 |
| nonstaple_energy_share | agriculture | 0.99 | 0.96 | 0.99 | +2.566 | 0.99 | 0.96 |
| caloric_losses | agriculture | 0.99 | 0.91 | 0.99 | +1.314 | 0.99 | 0.91 |
| fdi_inflow_pct_gdp | macro | 0.99 | 0.14 | 0.99 | -0.277 | 0.99 | 0.14 |
| unemployment | macro | 0.99 | 1.00 | 0.99 | +1.316 | 0.99 | 1.00 |
| dietary_energy_adequacy | agriculture | 0.98 | 0.21 | 0.98 | -1.131 | 0.98 | 0.21 |
| life_exp_ratio_f_m | social | 0.98 | 0.94 | 0.98 | +9.642 | 0.98 | 0.94 |
| temp_anomaly_c | climate | 0.98 | 0.86 | 0.98 | +0.223 | 0.98 | 0.86 |
| co2_per_capita | climate | 0.98 | 0.22 | 0.98 | -0.638 | 0.98 | 0.22 |
| food_production_index | agriculture | 0.98 | 0.55 | 0.98 | +0.000 | 0.98 | 0.55 |
| pop_0_14_pct | demographic | 0.98 | 0.68 | 0.98 | +0.898 | 0.98 | 0.68 |
| food_supply_variability | agriculture | 0.98 | 0.23 | 0.98 | -0.651 | 0.98 | 0.23 |
| conflict_death_rate | conflict | 0.98 | 0.64 | 0.98 | +0.280 | 0.98 | 0.64 |
| irrigated_share_arable | agriculture | 0.98 | 0.39 | 0.98 | -0.078 | 0.98 | 0.39 |
| protein_supply | agriculture | 0.98 | 0.08 | 0.98 | -0.964 | 0.98 | 0.08 |
| ghg_total_mt | climate | 0.97 | 0.35 | 0.97 | -0.232 | 0.97 | 0.35 |
| wgi_rule_of_law | governance | 0.97 | 0.05 | 0.97 | -5.185 | 0.97 | 0.05 |
| gdp_pc_ppp | macro | 0.97 | 0.70 | 0.97 | +1.964 | 0.97 | 0.70 |
| pop_growth | demographic | 0.97 | 0.21 | 0.97 | -0.471 | 0.97 | 0.21 |
| water_basic | health/infrastructure | 0.96 | 0.51 | 0.96 | +0.282 | 0.96 | 0.51 |
| wgi_corruption_control | governance | 0.95 | 0.46 | 0.95 | +0.000 | 0.95 | 0.46 |
| sanitation_basic | health/infrastructure | 0.95 | 0.50 | 0.95 | +0.180 | 0.95 | 0.50 |
| fat_supply | agriculture | 0.95 | 0.35 | 0.95 | -0.815 | 0.95 | 0.35 |
| hdi | macro | 0.95 | 0.74 | 0.95 | +2.401 | 0.95 | 0.74 |
| wgi_gov_effectiveness | governance | 0.95 | 0.83 | 0.95 | +2.268 | 0.95 | 0.83 |
| wgi_political_stability | governance | 0.94 | 0.70 | 0.94 | +0.683 | 0.94 | 0.70 |
| wgi_regulatory_quality | governance | 0.94 | 0.32 | 0.94 | -0.067 | 0.94 | 0.32 |
| wgi_voice_accountability | governance | 0.94 | 0.42 | 0.94 | -0.000 | 0.94 | 0.42 |
| life_exp_male | social | 0.88 | 1.00 | 0.88 | +38.555 | 0.88 | 1.00 |

Lasso at its own one-SE penalty (alpha = 0.005092; added after the first runs, because the elastic net chosen by CV kept nearly everything): 39 predictors selected in at least 60% of resamples.

By family (at least one member selected, elastic net one-SE):

| family | predictors | frequency |
|---|---|---|
| agriculture | 8 | 1.00 |
| climate | 4 | 1.00 |
| demographic | 3 | 1.00 |
| governance | 6 | 1.00 |
| health/infrastructure | 6 | 1.00 |
| macro | 5 | 1.00 |
| social | 4 | 1.00 |
| trade | 2 | 1.00 |
| conflict | 1 | 0.98 |

OLS benchmark checks (training rows): Breusch-Pagan LM 303.9, p = 9.55e-43; range of binned mean residuals = 1.20 residual SDs (see ols_residuals.png for curvature).

Predictors not used:

- `staple_energy_share`: exactly 100 minus nonstaple_energy_share, which is in the model
- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; replaced by conflict_death_rate (UCDP), whose blanks are set to 0 by a stated assumption in get_data.py
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 57% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 72% of training rows

## Run: gap2020

Outcome `fies_mod_sev`. Training rows 572 (138 countries, years 2015-2019); test rows 429 (151 countries, years 2021-2023). 39 predictors.

Tuning (expanding window by year): alpha = 0.04461, l1_ratio = 0.9 (1 = lasso). One-standard-error alpha = 0.1321. Lasso alpha = 0.07675; ridge alpha = 6.813.

CV mean squared error of the chosen elastic net: expanding window 75.685; grouped by country (5 folds) 106.719. The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 10.76 [9.39, 12.16] | 8.19 [7.20, 9.31] | 0.799 | 420 | 149 |
| elastic_net_1se | 10.67 [9.35, 12.02] | 8.13 [7.13, 9.19] | 0.803 | 420 | 149 |
| lasso | 10.74 [9.38, 12.13] | 8.15 [7.17, 9.27] | 0.800 | 420 | 149 |
| ridge | 10.78 [9.42, 12.22] | 8.22 [7.22, 9.34] | 0.799 | 420 | 149 |
| ols | 12.08 [9.87, 14.70] | 8.57 [7.46, 9.83] | 0.747 | 420 | 149 |
| training_mean | 24.34 [21.72, 26.98] | 19.76 [17.61, 22.05] | -0.027 | 420 | 149 |
| persistence | 2.04 [1.74, 2.32] | 1.37 [1.18, 1.56] | 0.993 | 420 | 149 |

Scored on 420 of 429 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

Post-hoc sensitivity (added after the test years were seen; point estimates only, no intervals):

| sample | elastic_net | elastic_net_1se | lasso | ridge | ols | training_mean | persistence |
|---|---|---|---|---|---|---|---|
| common_clipped_0_100 | 10.76 | 10.67 | 10.73 | 10.78 | 10.98 | 24.34 | 2.04 |
| common_without_worst_row | 10.59 | 10.53 | 10.57 | 10.60 | 11.91 | 24.23 | 2.04 |

Values are RMSE. row removed: AFG 2023.

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | +0.09 | [-0.18, +0.32] | 0.24 |
| elastic_net minus lasso | +0.03 | [-0.06, +0.10] | 0.27 |
| elastic_net minus ridge | -0.02 | [-0.08, +0.04] | 0.73 |
| elastic_net minus ols | -1.31 | [-3.60, -0.03] | 0.98 |
| elastic_net minus training_mean | -13.58 | [-15.87, -11.43] | 1.00 |
| elastic_net minus persistence | +8.72 | [+7.39, +10.12] | 0.00 |

Elastic net keeps 33 of 39 predictors at the chosen alpha.

Predictors not used:

- `staple_energy_share`: exactly 100 minus nonstaple_energy_share, which is in the model
- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; replaced by conflict_death_rate (UCDP), whose blanks are set to 0 by a stated assumption in get_data.py
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 56% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 70% of training rows

## Run: log_outcome

Outcome `fies_mod_sev` modelled as log(1+y), predictions converted back to %. Training rows 716 (148 countries, years 2015-2020); test rows 429 (151 countries, years 2021-2023). 39 predictors.

Tuning (expanding window by year): alpha = 0.00296, l1_ratio = 0.7 (1 = lasso). One-standard-error alpha = 0.01507. Lasso alpha = 0.00172; ridge alpha = 6.813.

CV mean squared error of the chosen elastic net: expanding window 0.148; grouped by country (5 folds) 0.201 (on the log scale). The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 11.73 [10.11, 13.36] | 8.52 [7.47, 9.77] | 0.762 | 420 | 149 |
| elastic_net_1se | 10.89 [9.50, 12.27] | 8.05 [6.99, 9.25] | 0.795 | 420 | 149 |
| lasso | 11.96 [10.24, 13.77] | 8.60 [7.50, 9.87] | 0.752 | 420 | 149 |
| ridge | 12.01 [10.29, 13.72] | 8.65 [7.56, 9.95] | 0.750 | 420 | 149 |
| ols | 21.34 [10.66, 33.62] | 9.60 [7.83, 12.07] | 0.211 | 420 | 149 |
| training_mean | 24.23 [21.69, 26.80] | 19.80 [17.63, 22.05] | -0.017 | 420 | 149 |
| persistence | 2.04 [1.74, 2.32] | 1.37 [1.18, 1.56] | 0.993 | 420 | 149 |

Scored on 420 of 429 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

Post-hoc sensitivity (added after the test years were seen; point estimates only, no intervals):

| sample | elastic_net | elastic_net_1se | lasso | ridge | ols | training_mean | persistence |
|---|---|---|---|---|---|---|---|
| common_clipped_0_100 | 11.32 | 10.81 | 11.40 | 11.51 | 11.77 | 24.23 | 2.04 |
| common_without_worst_row | 11.36 | 10.81 | 11.45 | 11.56 | 11.98 | 24.08 | 2.04 |

Values are RMSE. row removed: CAF 2022.

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | +0.84 | [+0.17, +1.65] | 0.01 |
| elastic_net minus lasso | -0.23 | [-0.55, -0.04] | 0.99 |
| elastic_net minus ridge | -0.28 | [-0.53, -0.05] | 0.99 |
| elastic_net minus ols | -9.61 | [-21.30, -0.26] | 1.00 |
| elastic_net minus training_mean | -12.50 | [-14.57, -10.51] | 1.00 |
| elastic_net minus persistence | +9.69 | [+8.11, +11.23] | 0.00 |

Elastic net keeps 33 of 39 predictors at the chosen alpha.

Predictors not used:

- `staple_energy_share`: exactly 100 minus nonstaple_energy_share, which is in the model
- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; replaced by conflict_death_rate (UCDP), whose blanks are set to 0 by a stated assumption in get_data.py
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 56% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 72% of training rows

## Where the variation lives (chapter 06)

Share of each variable's variance that is within countries over time vs between countries (all rows of the main run, 2015-2023).

| variable | within | between |
|---|---|---|
| ghg_total_mt | 0.00 | 1.00 |
| water_safely_managed | 0.00 | 1.00 |
| temp_mean_c | 0.00 | 1.00 |
| urban_pop_pct | 0.00 | 1.00 |
| hdi | 0.00 | 1.00 |
| gdp_pc_ppp | 0.00 | 1.00 |
| pop_0_14_pct | 0.00 | 1.00 |
| sanitation_basic | 0.01 | 0.99 |
| cereal_import_dependency | 0.01 | 0.99 |
| wgi_rule_of_law | 0.01 | 0.99 |
| sanitation_safely_managed | 0.01 | 0.99 |
| wgi_corruption_control | 0.01 | 0.99 |
| wgi_regulatory_quality | 0.01 | 0.99 |
| water_basic | 0.01 | 0.99 |
| co2_per_capita | 0.01 | 0.99 |
| nonstaple_energy_share | 0.01 | 0.99 |
| protein_supply | 0.01 | 0.99 |
| wgi_gov_effectiveness | 0.01 | 0.99 |
| malaria_incidence | 0.01 | 0.99 |
| fat_supply | 0.01 | 0.99 |
| electricity_access | 0.01 | 0.99 |
| wgi_voice_accountability | 0.02 | 0.98 |
| irrigated_share_arable | 0.02 | 0.98 |
| caloric_losses | 0.02 | 0.98 |
| secondary_enrol_female | 0.02 | 0.98 |
| life_exp_female | 0.02 | 0.98 |
| fies_mod_sev | 0.03 | 0.97 |
| wgi_political_stability | 0.03 | 0.97 |
| life_exp_male | 0.03 | 0.97 |
| dietary_energy_adequacy | 0.03 | 0.97 |
| unemployment | 0.06 | 0.94 |
| food_imports_share_exports | 0.07 | 0.93 |
| life_exp_ratio_f_m | 0.14 | 0.86 |
| pop_growth | 0.19 | 0.81 |
| conflict_death_rate | 0.28 | 0.72 |
| food_production_index | 0.34 | 0.66 |
| food_supply_variability | 0.38 | 0.62 |
| inflation | 0.51 | 0.49 |
| fdi_inflow_pct_gdp | 0.54 | 0.46 |
| temp_anomaly_c | 0.74 | 0.26 |

## Settings

```
{
  "seed": 60033,
  "train_years": [
    2015,
    2016,
    2017,
    2018,
    2019,
    2020
  ],
  "test_years": [
    2021,
    2022,
    2023
  ],
  "validation_years": [
    2017,
    2018,
    2019,
    2020
  ],
  "never_predictors": [
    "fies_mod_sev",
    "fies_mod_sev_wdi",
    "fies_severe",
    "fies_severe_wdi",
    "pou"
  ],
  "not_used": {
    "wgi_composite": "exact mean of the six WGI estimates, which are all in the model",
    "staple_energy_share": "exactly 100 minus nonstaple_energy_share, which is in the model",
    "battle_deaths": "WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; replaced by conflict_death_rate (UCDP), whose blanks are set to 0 by a stated assumption in get_data.py"
  },
  "transforms": {
    "gdp_pc_ppp": "log",
    "ghg_total_mt": "signed_log1p",
    "inflation": "signed_log1p",
    "conflict_death_rate": "signed_log1p"
  },
  "max_missing_train": 0.5,
  "max_missing_test": 0.5,
  "elastic_net_alphas": [
    0.001,
    0.00172,
    0.00296,
    0.005092,
    0.008761,
    0.015073,
    0.025932,
    0.044613,
    0.076754,
    0.132051,
    0.227185,
    0.390857,
    0.672443,
    1.156894,
    1.990359,
    3.424281,
    5.891249,
    10.135504,
    17.437463,
    30.0
  ],
  "l1_ratios": [
    0.1,
    0.3,
    0.5,
    0.7,
    0.9,
    0.95,
    1.0
  ],
  "ridge_alphas": [
    0.0001,
    0.000147,
    0.000215,
    0.000316,
    0.000464,
    0.000681,
    0.001,
    0.001468,
    0.002154,
    0.003162,
    0.004642,
    0.006813,
    0.01,
    0.014678,
    0.021544,
    0.031623,
    0.046416,
    0.068129,
    0.1,
    0.14678,
    0.215443,
    0.316228,
    0.464159,
    0.681292,
    1.0,
    1.467799,
    2.154435,
    3.162278,
    4.641589,
    6.812921,
    10.0,
    14.677993,
    21.544347,
    31.622777,
    46.415888,
    68.129207,
    100.0,
    146.779927,
    215.443469,
    316.227766,
    464.158883,
    681.292069,
    1000.0,
    1467.799268,
    2154.43469,
    3162.27766,
    4641.588834,
    6812.920691,
    10000.0,
    14677.992676,
    21544.3469,
    31622.776602,
    46415.888336,
    68129.206906,
    100000.0
  ],
  "stability_resamples": 200,
  "stability_threshold": 0.6,
  "test_bootstrap_draws": 1000,
  "leak_correlation": 0.98,
  "quick": false,
  "revisions": [
    "run 1 (29 predictors, no FAOSTAT items) scored; main elastic net RMSE 11.21, R2 0.782",
    "run 2: FAOSTAT food-security items added (data download had failed in run 1); 38 predictors; main elastic net RMSE 10.38, R2 0.813",
    "run 3 (this one): UCDP conflict death rate (log scale) added because the literature and WFP name conflict as a leading driver; lasso-based stability selection added because the CV-chosen elastic net kept nearly all predictors; clipped and without-worst-row sensitivity rows (clipped to 0-100, without the worst row) added to every run",
    "None of these changes was chosen by comparing test scores, but the test years had been seen"
  ]
}
```
