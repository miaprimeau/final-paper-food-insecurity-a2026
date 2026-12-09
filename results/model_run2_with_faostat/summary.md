# Model results

Written by run_model.py on 2026-12-03 16:03. Seed 60033.

Every specification below was fixed before the test years were scored (design note: claude/final-paper-model-design.md). The test years were scored once per run. Runs: main, severe, gap2020, log_outcome.

Coefficients come from a model whose variables were selected on the same data: they carry no valid standard errors or p-values (chapter 05). Selection frequencies are reported instead. Associations only, no causal claim.

The models use predictors from the SAME year as the outcome, so the test is a 'nowcast' of later years from their own conditions, not a forecast. Persistence uses last year's observed outcome, information the other models do not get.

## Run: main

Outcome `fies_mod_sev`. Training rows 716 (148 countries, years 2015-2020); test rows 429 (151 countries, years 2021-2023). 38 predictors.

Tuning (expanding window by year): alpha = 0.02593, l1_ratio = 0.1 (1 = lasso). One-standard-error alpha = 0.2272. Lasso alpha = 0.07675; ridge alpha = 6.813.

CV mean squared error of the chosen elastic net: expanding window 80.513; grouped by country (5 folds) 108.033. The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 10.38 [9.01, 11.74] | 7.89 [6.88, 8.95] | 0.813 | 420 | 149 |
| elastic_net_1se | 10.61 [9.22, 11.96] | 8.05 [7.02, 9.15] | 0.805 | 420 | 149 |
| lasso | 10.38 [9.06, 11.72] | 7.90 [6.93, 8.98] | 0.813 | 420 | 149 |
| ridge | 10.43 [9.04, 11.84] | 7.93 [6.95, 9.01] | 0.812 | 420 | 149 |
| ols | 12.63 [9.49, 16.76] | 8.31 [7.14, 9.69] | 0.724 | 420 | 149 |
| training_mean | 24.23 [21.69, 26.80] | 19.80 [17.63, 22.05] | -0.017 | 420 | 149 |
| persistence | 2.04 [1.74, 2.32] | 1.37 [1.18, 1.56] | 0.993 | 420 | 149 |

Scored on 420 of 429 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | -0.23 | [-0.57, +0.10] | 0.92 |
| elastic_net minus lasso | +0.00 | [-0.12, +0.12] | 0.50 |
| elastic_net minus ridge | -0.05 | [-0.16, +0.05] | 0.81 |
| elastic_net minus ols | -2.25 | [-6.14, +0.06] | 0.94 |
| elastic_net minus training_mean | -13.86 | [-16.14, -11.72] | 1.00 |
| elastic_net minus persistence | +8.34 | [+7.02, +9.66] | 0.00 |

Elastic net keeps 38 of 38 predictors at the chosen alpha.

### Stability selection (200 resamples of training countries)

Headline: refits at the one-standard-error penalty (alpha = 0.2272), the simpler model the course recommends for a shortlist. The CV-minimum penalty is tuned for prediction and lets weak variables in, so its frequencies are shown beside, for comparison only.

Selected in at least 60% of resamples at the one-SE penalty: 38 predictors. A sign that flips between resamples (share positive far from 0 or 1) means the direction is not established even if the variable is selected.

| predictor | family | frequency (one-SE) | share positive when selected | frequency (CV minimum) | coefficient per SD (CV minimum fit) |
|---|---|---|---|---|---|
| water_basic | health/infrastructure | 1.00 | 0.01 | 0.99 | -2.449 |
| sanitation_basic | health/infrastructure | 1.00 | 0.00 | 0.99 | -4.903 |
| dietary_energy_adequacy | agriculture | 1.00 | 0.00 | 0.99 | -2.651 |
| life_exp_female | social | 1.00 | 0.01 | 0.96 | -0.799 |
| electricity_access | health/infrastructure | 1.00 | 0.00 | 1.00 | -5.469 |
| wgi_rule_of_law | governance | 1.00 | 0.00 | 0.99 | -6.066 |
| inflation | macro | 1.00 | 1.00 | 1.00 | +2.200 |
| unemployment | macro | 1.00 | 0.99 | 1.00 | +1.977 |
| pop_0_14_pct | demographic | 0.99 | 1.00 | 1.00 | +2.707 |
| food_imports_share_exports | trade | 0.99 | 0.96 | 1.00 | +1.455 |
| life_exp_male | social | 0.99 | 0.01 | 0.97 | +0.040 |
| cereal_import_dependency | trade | 0.99 | 1.00 | 1.00 | +1.377 |
| caloric_losses | agriculture | 0.99 | 0.92 | 1.00 | +1.537 |
| temp_anomaly_c | climate | 0.99 | 0.94 | 1.00 | +0.464 |
| protein_supply | agriculture | 0.99 | 0.01 | 0.99 | -1.140 |
| urban_pop_pct | demographic | 0.99 | 0.94 | 0.99 | +1.750 |
| food_supply_variability | agriculture | 0.99 | 0.35 | 0.99 | -0.343 |
| malaria_incidence | health/infrastructure | 0.98 | 0.95 | 0.99 | +0.886 |
| irrigated_share_arable | agriculture | 0.98 | 0.11 | 0.99 | -0.353 |
| gdp_pc_ppp | macro | 0.98 | 0.02 | 0.99 | -1.284 |
| water_safely_managed | health/infrastructure | 0.98 | 0.10 | 0.99 | -1.751 |
| fdi_inflow_pct_gdp | macro | 0.98 | 0.04 | 1.00 | -0.650 |
| ghg_total_mt | climate | 0.97 | 0.03 | 0.99 | -1.458 |
| nonstaple_energy_share | agriculture | 0.97 | 0.93 | 0.99 | +2.305 |
| secondary_enrol_female | social | 0.97 | 0.86 | 0.99 | +0.757 |
| food_production_index | agriculture | 0.96 | 0.31 | 1.00 | -0.150 |
| temp_mean_c | climate | 0.96 | 0.96 | 1.00 | +1.272 |
| pop_growth | demographic | 0.96 | 0.27 | 0.99 | -1.189 |
| co2_per_capita | climate | 0.96 | 0.08 | 0.99 | -0.588 |
| life_exp_ratio_f_m | social | 0.96 | 0.44 | 0.99 | +0.120 |
| wgi_voice_accountability | governance | 0.95 | 0.73 | 1.00 | +1.109 |
| wgi_corruption_control | governance | 0.94 | 0.10 | 0.99 | -0.827 |
| sanitation_safely_managed | health/infrastructure | 0.94 | 0.60 | 0.99 | +1.370 |
| wgi_regulatory_quality | governance | 0.94 | 0.13 | 0.97 | +0.445 |
| fat_supply | agriculture | 0.93 | 0.29 | 0.99 | -1.018 |
| wgi_political_stability | governance | 0.92 | 0.54 | 0.99 | +0.448 |
| hdi | macro | 0.91 | 0.13 | 0.99 | +2.284 |
| wgi_gov_effectiveness | governance | 0.88 | 0.31 | 0.98 | +2.398 |

By family (at least one member selected):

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

OLS benchmark checks (training rows): Breusch-Pagan LM 140.2, p = 1.25e-13; range of binned mean residuals = 1.13 residual SDs (see ols_residuals.png for curvature).

Predictors not used:

- `staple_energy_share`: exactly 100 minus nonstaple_energy_share, which is in the model
- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; and it is not in the six core articles
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 56% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 72% of training rows

## Run: severe

Outcome `fies_severe`. Training rows 667 (142 countries, years 2015-2020); test rows 403 (143 countries, years 2021-2023). 38 predictors.

Tuning (expanding window by year): alpha = 0.005092, l1_ratio = 1.0 (1 = lasso). One-standard-error alpha = 0.005092. Lasso alpha = 0.005092; ridge alpha = 0.03162.

CV mean squared error of the chosen elastic net: expanding window 35.686; grouped by country (5 folds) 55.379. The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 10.11 [5.86, 15.30] | 5.41 [4.47, 6.73] | 0.265 | 392 | 142 |
| elastic_net_1se | 10.11 [5.86, 15.30] | 5.41 [4.47, 6.73] | 0.265 | 392 | 142 |
| lasso | 10.11 [5.86, 15.30] | 5.41 [4.47, 6.73] | 0.265 | 392 | 142 |
| ridge | 11.68 [5.86, 18.36] | 5.54 [4.48, 7.07] | 0.020 | 392 | 142 |
| ols | 12.93 [5.85, 20.76] | 5.62 [4.46, 7.35] | -0.202 | 392 | 142 |
| training_mean | 11.84 [9.16, 14.32] | 8.39 [7.09, 9.81] | -0.008 | 392 | 142 |
| persistence | 1.07 [0.91, 1.24] | 0.69 [0.59, 0.81] | 0.992 | 392 | 142 |

Scored on 392 of 403 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | identical predictions (CV chose the same model) | - | - |
| elastic_net minus lasso | identical predictions (CV chose the same model) | - | - |
| elastic_net minus ridge | -1.57 | [-3.22, +0.03] | 0.85 |
| elastic_net minus ols | -2.82 | [-5.70, +0.06] | 0.79 |
| elastic_net minus training_mean | -1.73 | [-6.33, +3.07] | 0.77 |
| elastic_net minus persistence | +9.04 | [+4.81, +14.18] | 0.00 |

Elastic net keeps 36 of 38 predictors at the chosen alpha.

### Stability selection (200 resamples of training countries)

Headline: refits at the one-standard-error penalty (alpha = 0.005092), the simpler model the course recommends for a shortlist. The CV-minimum penalty is tuned for prediction and lets weak variables in, so its frequencies are shown beside, for comparison only.

Selected in at least 60% of resamples at the one-SE penalty: 38 predictors. A sign that flips between resamples (share positive far from 0 or 1) means the direction is not established even if the variable is selected.

| predictor | family | frequency (one-SE) | share positive when selected | frequency (CV minimum) | coefficient per SD (CV minimum fit) |
|---|---|---|---|---|---|
| inflation | macro | 1.00 | 1.00 | 1.00 | +1.561 |
| food_imports_share_exports | trade | 1.00 | 0.96 | 1.00 | +1.374 |
| life_exp_female | social | 1.00 | 0.00 | 1.00 | -40.263 |
| sanitation_safely_managed | health/infrastructure | 1.00 | 0.99 | 1.00 | +2.637 |
| electricity_access | health/infrastructure | 1.00 | 0.01 | 1.00 | -8.417 |
| unemployment | macro | 1.00 | 0.99 | 1.00 | +1.314 |
| urban_pop_pct | demographic | 1.00 | 0.54 | 1.00 | +0.000 |
| temp_mean_c | climate | 1.00 | 0.34 | 1.00 | -0.277 |
| caloric_losses | agriculture | 1.00 | 0.91 | 1.00 | +1.306 |
| secondary_enrol_female | social | 0.99 | 0.76 | 0.99 | +0.403 |
| irrigated_share_arable | agriculture | 0.99 | 0.40 | 0.99 | -0.108 |
| water_safely_managed | health/infrastructure | 0.99 | 0.12 | 0.99 | -1.955 |
| malaria_incidence | health/infrastructure | 0.99 | 0.63 | 0.99 | +0.604 |
| food_production_index | agriculture | 0.99 | 0.56 | 0.99 | +0.001 |
| food_supply_variability | agriculture | 0.99 | 0.23 | 0.99 | -0.665 |
| water_basic | health/infrastructure | 0.99 | 0.48 | 0.99 | +0.237 |
| cereal_import_dependency | trade | 0.99 | 0.96 | 0.99 | +1.035 |
| temp_anomaly_c | climate | 0.98 | 0.85 | 0.98 | +0.224 |
| life_exp_ratio_f_m | social | 0.98 | 0.95 | 0.98 | +9.816 |
| nonstaple_energy_share | agriculture | 0.98 | 0.96 | 0.98 | +2.482 |
| dietary_energy_adequacy | agriculture | 0.98 | 0.19 | 0.98 | -1.172 |
| gdp_pc_ppp | macro | 0.98 | 0.74 | 0.98 | +2.197 |
| pop_growth | demographic | 0.97 | 0.26 | 0.97 | -0.418 |
| co2_per_capita | climate | 0.97 | 0.21 | 0.97 | -0.642 |
| sanitation_basic | health/infrastructure | 0.97 | 0.49 | 0.97 | +0.283 |
| fdi_inflow_pct_gdp | macro | 0.97 | 0.13 | 0.97 | -0.274 |
| wgi_voice_accountability | governance | 0.97 | 0.46 | 0.97 | +0.051 |
| pop_0_14_pct | demographic | 0.97 | 0.69 | 0.97 | +0.883 |
| wgi_rule_of_law | governance | 0.97 | 0.04 | 0.97 | -5.148 |
| wgi_gov_effectiveness | governance | 0.96 | 0.81 | 0.96 | +2.231 |
| wgi_political_stability | governance | 0.96 | 0.65 | 0.96 | +0.409 |
| wgi_corruption_control | governance | 0.96 | 0.46 | 0.96 | +0.000 |
| wgi_regulatory_quality | governance | 0.96 | 0.34 | 0.96 | -0.080 |
| protein_supply | agriculture | 0.96 | 0.07 | 0.96 | -0.941 |
| fat_supply | agriculture | 0.95 | 0.36 | 0.95 | -0.739 |
| hdi | macro | 0.95 | 0.73 | 0.95 | +2.297 |
| ghg_total_mt | climate | 0.95 | 0.36 | 0.95 | -0.245 |
| life_exp_male | social | 0.89 | 1.00 | 0.89 | +39.089 |

By family (at least one member selected):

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

OLS benchmark checks (training rows): Breusch-Pagan LM 304.1, p = 3.06e-43; range of binned mean residuals = 1.20 residual SDs (see ols_residuals.png for curvature).

Predictors not used:

- `staple_energy_share`: exactly 100 minus nonstaple_energy_share, which is in the model
- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; and it is not in the six core articles
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 57% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 72% of training rows

## Run: gap2020

Outcome `fies_mod_sev`. Training rows 572 (138 countries, years 2015-2019); test rows 429 (151 countries, years 2021-2023). 38 predictors.

Tuning (expanding window by year): alpha = 0.04461, l1_ratio = 0.9 (1 = lasso). One-standard-error alpha = 0.1321. Lasso alpha = 0.07675; ridge alpha = 6.813.

CV mean squared error of the chosen elastic net: expanding window 75.540; grouped by country (5 folds) 106.436. The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 10.76 [9.39, 12.16] | 8.19 [7.20, 9.31] | 0.799 | 420 | 149 |
| elastic_net_1se | 10.67 [9.35, 12.02] | 8.13 [7.13, 9.19] | 0.803 | 420 | 149 |
| lasso | 10.74 [9.38, 12.13] | 8.15 [7.17, 9.27] | 0.800 | 420 | 149 |
| ridge | 10.79 [9.42, 12.22] | 8.22 [7.23, 9.33] | 0.798 | 420 | 149 |
| ols | 12.10 [9.86, 14.75] | 8.58 [7.46, 9.84] | 0.746 | 420 | 149 |
| training_mean | 24.34 [21.72, 26.98] | 19.76 [17.61, 22.05] | -0.027 | 420 | 149 |
| persistence | 2.04 [1.74, 2.32] | 1.37 [1.18, 1.56] | 0.993 | 420 | 149 |

Scored on 420 of 429 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | +0.09 | [-0.18, +0.32] | 0.24 |
| elastic_net minus lasso | +0.03 | [-0.06, +0.10] | 0.27 |
| elastic_net minus ridge | -0.02 | [-0.08, +0.04] | 0.75 |
| elastic_net minus ols | -1.34 | [-3.67, -0.03] | 0.98 |
| elastic_net minus training_mean | -13.58 | [-15.87, -11.43] | 1.00 |
| elastic_net minus persistence | +8.72 | [+7.39, +10.12] | 0.00 |

Elastic net keeps 33 of 38 predictors at the chosen alpha.

Predictors not used:

- `staple_energy_share`: exactly 100 minus nonstaple_energy_share, which is in the model
- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; and it is not in the six core articles
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 56% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 70% of training rows

## Run: log_outcome

Outcome `fies_mod_sev` modelled as log(1+y), predictions converted back to %. Training rows 716 (148 countries, years 2015-2020); test rows 429 (151 countries, years 2021-2023). 38 predictors.

Tuning (expanding window by year): alpha = 0.00296, l1_ratio = 0.7 (1 = lasso). One-standard-error alpha = 0.01507. Lasso alpha = 0.00172; ridge alpha = 6.813.

CV mean squared error of the chosen elastic net: expanding window 0.148; grouped by country (5 folds) 0.198 (on the log scale). The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 11.73 [10.11, 13.36] | 8.52 [7.47, 9.77] | 0.762 | 420 | 149 |
| elastic_net_1se | 10.89 [9.50, 12.27] | 8.05 [6.99, 9.25] | 0.795 | 420 | 149 |
| lasso | 11.96 [10.24, 13.77] | 8.60 [7.50, 9.87] | 0.752 | 420 | 149 |
| ridge | 12.01 [10.28, 13.71] | 8.65 [7.56, 9.95] | 0.750 | 420 | 149 |
| ols | 22.21 [10.66, 35.32] | 9.65 [7.86, 12.25] | 0.145 | 420 | 149 |
| training_mean | 24.23 [21.69, 26.80] | 19.80 [17.63, 22.05] | -0.017 | 420 | 149 |
| persistence | 2.04 [1.74, 2.32] | 1.37 [1.18, 1.56] | 0.993 | 420 | 149 |

Scored on 420 of 429 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | +0.84 | [+0.17, +1.65] | 0.01 |
| elastic_net minus lasso | -0.23 | [-0.55, -0.04] | 0.99 |
| elastic_net minus ridge | -0.28 | [-0.53, -0.05] | 0.99 |
| elastic_net minus ols | -10.48 | [-23.01, -0.24] | 1.00 |
| elastic_net minus training_mean | -12.50 | [-14.57, -10.51] | 1.00 |
| elastic_net minus persistence | +9.69 | [+8.11, +11.23] | 0.00 |

Elastic net keeps 33 of 38 predictors at the chosen alpha.

Predictors not used:

- `staple_energy_share`: exactly 100 minus nonstaple_energy_share, which is in the model
- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; and it is not in the six core articles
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
    "battle_deaths": "WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; and it is not in the six core articles"
  },
  "transforms": {
    "gdp_pc_ppp": "log",
    "ghg_total_mt": "signed_log1p",
    "inflation": "signed_log1p"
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
  "quick": false
}
```
