# Model results

Written by run_model.py on 2026-12-03 15:38. Seed 60033.

Every specification below was fixed before the test years were scored (design note: claude/final-paper-model-design.md). The test years were scored once per run. Runs: main, severe, gap2020, log_outcome.

Coefficients come from a model whose variables were selected on the same data: they carry no valid standard errors or p-values (chapter 05). Selection frequencies are reported instead. Associations only, no causal claim.

The models use predictors from the SAME year as the outcome, so the test is a 'nowcast' of later years from their own conditions, not a forecast. Persistence uses last year's observed outcome, information the other models do not get.

## Run: main

Outcome `fies_mod_sev`. Training rows 716 (148 countries, years 2015-2020); test rows 429 (151 countries, years 2021-2023). 29 predictors.

Tuning (expanding window by year): alpha = 0.02593, l1_ratio = 0.9 (1 = lasso). One-standard-error alpha = 0.2272. Lasso alpha = 0.04461; ridge alpha = 1.468.

CV mean squared error of the chosen elastic net: expanding window 90.558; grouped by country (5 folds) 109.815. The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 11.21 [9.58, 12.98] | 8.34 [7.24, 9.60] | 0.782 | 420 | 149 |
| elastic_net_1se | 11.29 [9.79, 12.92] | 8.53 [7.47, 9.75] | 0.779 | 420 | 149 |
| lasso | 11.21 [9.60, 12.97] | 8.34 [7.26, 9.64] | 0.782 | 420 | 149 |
| ridge | 11.34 [9.63, 13.12] | 8.36 [7.24, 9.62] | 0.777 | 420 | 149 |
| ols | 12.93 [9.91, 16.42] | 8.61 [7.37, 10.11] | 0.710 | 420 | 149 |
| training_mean | 24.23 [21.69, 26.80] | 19.80 [17.63, 22.05] | -0.017 | 420 | 149 |
| persistence | 2.04 [1.74, 2.32] | 1.37 [1.18, 1.56] | 0.993 | 420 | 149 |

Scored on 420 of 429 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | -0.08 | [-0.53, +0.34] | 0.65 |
| elastic_net minus lasso | +0.00 | [-0.04, +0.05] | 0.44 |
| elastic_net minus ridge | -0.12 | [-0.33, +0.02] | 0.94 |
| elastic_net minus ols | -1.72 | [-5.02, +0.05] | 0.91 |
| elastic_net minus training_mean | -13.02 | [-15.20, -10.87] | 1.00 |
| elastic_net minus persistence | +9.17 | [+7.64, +10.85] | 0.00 |

Elastic net keeps 27 of 29 predictors at the chosen alpha.

### Stability selection (200 resamples of training countries)

Headline: refits at the one-standard-error penalty (alpha = 0.2272), the simpler model the course recommends for a shortlist. The CV-minimum penalty is tuned for prediction and lets weak variables in, so its frequencies are shown beside, for comparison only.

Selected in at least 60% of resamples at the one-SE penalty: 19 predictors. A sign that flips between resamples (share positive far from 0 or 1) means the direction is not established even if the variable is selected.

| predictor | family | frequency (one-SE) | share positive when selected | frequency (CV minimum) | coefficient per SD (CV minimum fit) |
|---|---|---|---|---|---|
| ghg_total_mt | climate | 1.00 | 0.00 | 1.00 | -3.634 |
| inflation | macro | 1.00 | 1.00 | 1.00 | +2.480 |
| unemployment | macro | 0.99 | 0.99 | 1.00 | +2.314 |
| wgi_rule_of_law | governance | 0.98 | 0.00 | 0.99 | -11.710 |
| sanitation_basic | health/infrastructure | 0.98 | 0.00 | 0.99 | -6.872 |
| temp_mean_c | climate | 0.96 | 1.00 | 0.99 | +2.528 |
| electricity_access | health/infrastructure | 0.95 | 0.00 | 0.95 | -5.125 |
| urban_pop_pct | demographic | 0.94 | 1.00 | 0.98 | +1.991 |
| water_basic | health/infrastructure | 0.92 | 0.01 | 0.95 | -3.188 |
| pop_0_14_pct | demographic | 0.86 | 1.00 | 0.95 | +3.986 |
| fdi_inflow_pct_gdp | macro | 0.84 | 0.00 | 1.00 | -0.858 |
| gdp_pc_ppp | macro | 0.80 | 0.01 | 0.96 | -2.588 |
| water_safely_managed | health/infrastructure | 0.79 | 0.13 | 0.98 | -1.451 |
| secondary_enrol_female | social | 0.76 | 0.94 | 0.95 | +0.825 |
| food_production_index | agriculture | 0.75 | 0.17 | 0.99 | -0.497 |
| temp_anomaly_c | climate | 0.69 | 0.91 | 0.96 | +0.176 |
| life_exp_ratio_f_m | social | 0.67 | 0.66 | 0.93 | +0.264 |
| co2_per_capita | climate | 0.60 | 0.10 | 0.94 | +0.155 |
| malaria_incidence | health/infrastructure | 0.60 | 0.73 | 0.93 | +0.113 |
| life_exp_female | social | 0.59 | 0.02 | 0.69 | -0.329 |
| wgi_political_stability | governance | 0.59 | 0.89 | 0.94 | +1.072 |
| sanitation_safely_managed | health/infrastructure | 0.56 | 0.77 | 0.98 | +1.668 |
| wgi_voice_accountability | governance | 0.52 | 0.83 | 0.96 | +2.358 |
| life_exp_male | social | 0.49 | 0.01 | 0.47 | -0.000 |
| pop_growth | demographic | 0.47 | 0.27 | 0.96 | -1.242 |
| wgi_corruption_control | governance | 0.38 | 0.01 | 0.85 | -0.000 |
| wgi_regulatory_quality | governance | 0.28 | 0.21 | 0.88 | +0.357 |
| wgi_gov_effectiveness | governance | 0.24 | 0.88 | 0.95 | +5.096 |
| hdi | macro | 0.12 | 0.42 | 0.93 | +3.655 |

By family (at least one member selected):

| family | predictors | frequency |
|---|---|---|
| climate | 4 | 1.00 |
| governance | 6 | 1.00 |
| health/infrastructure | 6 | 1.00 |
| macro | 5 | 1.00 |
| demographic | 3 | 0.99 |
| social | 4 | 0.99 |
| agriculture | 1 | 0.75 |

OLS benchmark checks (training rows): Breusch-Pagan LM 114.6, p = 4.04e-12; range of binned mean residuals = 0.85 residual SDs (see ols_residuals.png for curvature).

Predictors not used:

- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; and it is not in the six core articles
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 56% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 72% of training rows

## Run: severe

Outcome `fies_severe`. Training rows 704 (146 countries, years 2015-2020); test rows 423 (149 countries, years 2021-2023). 29 predictors.

Tuning (expanding window by year): alpha = 0.00296, l1_ratio = 1.0 (1 = lasso). One-standard-error alpha = 0.005092. Lasso alpha = 0.00296; ridge alpha = 0.01.

CV mean squared error of the chosen elastic net: expanding window 41.488; grouped by country (5 folds) 47.952. The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 11.61 [6.03, 17.84] | 5.47 [4.44, 6.77] | 0.016 | 414 | 147 |
| elastic_net_1se | 10.57 [6.04, 15.77] | 5.40 [4.43, 6.57] | 0.183 | 414 | 147 |
| lasso | 11.61 [6.03, 17.84] | 5.47 [4.44, 6.77] | 0.016 | 414 | 147 |
| ridge | 12.74 [6.03, 20.07] | 5.56 [4.45, 7.02] | -0.186 | 414 | 147 |
| ols | 13.14 [6.03, 20.84] | 5.58 [4.44, 7.10] | -0.262 | 414 | 147 |
| training_mean | 11.74 [9.35, 14.48] | 8.25 [7.07, 9.74] | -0.008 | 414 | 147 |
| persistence | 1.05 [0.88, 1.20] | 0.66 [0.55, 0.77] | 0.992 | 414 | 147 |

Scored on 414 of 423 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | +1.03 | [-0.03, +2.14] | 0.30 |
| elastic_net minus lasso | identical predictions (CV chose the same model) | - | - |
| elastic_net minus ridge | -1.14 | [-2.26, +0.02] | 0.75 |
| elastic_net minus ols | -1.53 | [-3.04, +0.03] | 0.73 |
| elastic_net minus training_mean | -0.14 | [-5.71, +5.96] | 0.58 |
| elastic_net minus persistence | +10.56 | [+4.96, +16.77] | 0.00 |

Elastic net keeps 28 of 29 predictors at the chosen alpha.

### Stability selection (200 resamples of training countries)

Headline: refits at the one-standard-error penalty (alpha = 0.005092), the simpler model the course recommends for a shortlist. The CV-minimum penalty is tuned for prediction and lets weak variables in, so its frequencies are shown beside, for comparison only.

Selected in at least 60% of resamples at the one-SE penalty: 29 predictors. A sign that flips between resamples (share positive far from 0 or 1) means the direction is not established even if the variable is selected.

| predictor | family | frequency (one-SE) | share positive when selected | frequency (CV minimum) | coefficient per SD (CV minimum fit) |
|---|---|---|---|---|---|
| electricity_access | health/infrastructure | 1.00 | 0.01 | 1.00 | -7.686 |
| unemployment | macro | 1.00 | 0.99 | 1.00 | +1.474 |
| temp_mean_c | climate | 1.00 | 0.96 | 1.00 | +1.044 |
| ghg_total_mt | climate | 1.00 | 0.00 | 1.00 | -1.720 |
| inflation | macro | 1.00 | 0.99 | 0.99 | +1.528 |
| sanitation_safely_managed | health/infrastructure | 1.00 | 1.00 | 1.00 | +2.441 |
| life_exp_ratio_f_m | social | 0.99 | 0.96 | 0.98 | +12.664 |
| food_production_index | agriculture | 0.99 | 0.37 | 1.00 | -0.283 |
| life_exp_female | social | 0.99 | 0.00 | 1.00 | -50.531 |
| urban_pop_pct | demographic | 0.99 | 0.80 | 0.98 | +0.351 |
| malaria_incidence | health/infrastructure | 0.99 | 0.42 | 0.99 | +0.234 |
| water_safely_managed | health/infrastructure | 0.99 | 0.19 | 0.98 | -1.446 |
| secondary_enrol_female | social | 0.99 | 0.63 | 0.99 | +0.271 |
| temp_anomaly_c | climate | 0.98 | 0.62 | 0.96 | +0.063 |
| wgi_voice_accountability | governance | 0.98 | 0.82 | 0.99 | +1.259 |
| wgi_rule_of_law | governance | 0.98 | 0.05 | 0.98 | -5.325 |
| water_basic | health/infrastructure | 0.98 | 0.42 | 0.98 | -0.154 |
| fdi_inflow_pct_gdp | macro | 0.98 | 0.10 | 0.98 | -0.409 |
| gdp_pc_ppp | macro | 0.98 | 0.57 | 0.99 | +0.952 |
| sanitation_basic | health/infrastructure | 0.97 | 0.48 | 0.99 | -0.000 |
| pop_0_14_pct | demographic | 0.97 | 0.80 | 0.99 | +1.602 |
| wgi_political_stability | governance | 0.97 | 0.56 | 0.98 | +0.207 |
| pop_growth | demographic | 0.97 | 0.23 | 0.99 | -0.579 |
| wgi_regulatory_quality | governance | 0.97 | 0.27 | 0.98 | -0.756 |
| co2_per_capita | climate | 0.97 | 0.45 | 0.99 | -0.118 |
| wgi_gov_effectiveness | governance | 0.96 | 0.85 | 0.96 | +2.942 |
| hdi | macro | 0.96 | 0.82 | 0.97 | +2.786 |
| wgi_corruption_control | governance | 0.95 | 0.36 | 0.97 | -0.500 |
| life_exp_male | social | 0.95 | 0.99 | 0.98 | +49.616 |

By family (at least one member selected):

| family | predictors | frequency |
|---|---|---|
| climate | 4 | 1.00 |
| demographic | 3 | 1.00 |
| governance | 6 | 1.00 |
| health/infrastructure | 6 | 1.00 |
| macro | 5 | 1.00 |
| social | 4 | 1.00 |
| agriculture | 1 | 0.99 |

OLS benchmark checks (training rows): Breusch-Pagan LM 278.7, p = 1.28e-42; range of binned mean residuals = 0.98 residual SDs (see ols_residuals.png for curvature).

Predictors not used:

- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; and it is not in the six core articles
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 56% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 72% of training rows

## Run: gap2020

Outcome `fies_mod_sev`. Training rows 572 (138 countries, years 2015-2019); test rows 429 (151 countries, years 2021-2023). 29 predictors.

Tuning (expanding window by year): alpha = 0.02593, l1_ratio = 0.95 (1 = lasso). One-standard-error alpha = 0.07675. Lasso alpha = 0.02593; ridge alpha = 1.

CV mean squared error of the chosen elastic net: expanding window 84.218; grouped by country (5 folds) 116.062. The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 11.68 [9.92, 13.52] | 8.60 [7.44, 9.89] | 0.764 | 420 | 149 |
| elastic_net_1se | 11.54 [9.87, 13.35] | 8.51 [7.37, 9.82] | 0.769 | 420 | 149 |
| lasso | 11.71 [9.96, 13.56] | 8.62 [7.46, 9.92] | 0.762 | 420 | 149 |
| ridge | 11.82 [10.05, 13.63] | 8.66 [7.49, 10.00] | 0.758 | 420 | 149 |
| ols | 12.83 [10.34, 15.52] | 8.85 [7.63, 10.26] | 0.715 | 420 | 149 |
| training_mean | 24.34 [21.72, 26.98] | 19.76 [17.61, 22.05] | -0.027 | 420 | 149 |
| persistence | 2.04 [1.74, 2.32] | 1.37 [1.18, 1.56] | 0.993 | 420 | 149 |

Scored on 420 of 429 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | +0.14 | [-0.05, +0.32] | 0.08 |
| elastic_net minus lasso | -0.03 | [-0.05, -0.01] | 1.00 |
| elastic_net minus ridge | -0.14 | [-0.33, -0.02] | 0.99 |
| elastic_net minus ols | -1.15 | [-3.47, +0.01] | 0.96 |
| elastic_net minus training_mean | -12.66 | [-14.88, -10.53] | 1.00 |
| elastic_net minus persistence | +9.64 | [+8.01, +11.42] | 0.00 |

Elastic net keeps 26 of 29 predictors at the chosen alpha.

Predictors not used:

- `battle_deaths`: WDI leaves it blank when a country had no battle deaths, so blanks are not missing values; and it is not in the six core articles
- `wgi_composite`: exact mean of the six WGI estimates, which are all in the model
- `poverty_headcount`: missing in 56% of test rows (series ends early?); it would be filled with the training median there
- `literacy_adult`: missing in 70% of training rows

## Run: log_outcome

Outcome `fies_mod_sev` modelled as log(1+y), predictions converted back to %. Training rows 716 (148 countries, years 2015-2020); test rows 429 (151 countries, years 2021-2023). 29 predictors.

Tuning (expanding window by year): alpha = 0.005092, l1_ratio = 0.1 (1 = lasso). One-standard-error alpha = 0.02593. Lasso alpha = 0.001; ridge alpha = 2.154.

CV mean squared error of the chosen elastic net: expanding window 0.155; grouped by country (5 folds) 0.219 (on the log scale). The first asks how well later years are predicted from earlier ones, the second how well an unseen country is predicted.

### Test years (rows where last year's value exists, so every model is scored on the same rows)

| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |
|---|---|---|---|---|---|
| elastic_net | 15.41 [10.72, 21.32] | 9.24 [7.72, 11.06] | 0.588 | 420 | 149 |
| elastic_net_1se | 12.80 [10.66, 15.19] | 8.81 [7.48, 10.32] | 0.716 | 420 | 149 |
| lasso | 15.52 [10.73, 21.52] | 9.23 [7.70, 11.05] | 0.583 | 420 | 149 |
| ridge | 16.31 [10.86, 23.11] | 9.37 [7.80, 11.28] | 0.539 | 420 | 149 |
| ols | 56.84 [10.93, 98.36] | 11.68 [7.84, 18.55] | -4.597 | 420 | 149 |
| training_mean | 24.23 [21.69, 26.80] | 19.80 [17.63, 22.05] | -0.017 | 420 | 149 |
| persistence | 2.04 [1.74, 2.32] | 1.37 [1.18, 1.56] | 0.993 | 420 | 149 |

Scored on 420 of 429 test rows (the rest have no observed value for the year before). Scores on all test rows, without persistence, are in performance.csv (sample = all).

RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:

| comparison | difference | 95% CI | share of draws where elastic net better |
|---|---|---|---|
| elastic_net minus elastic_net_1se | +2.62 | [-0.13, +6.42] | 0.05 |
| elastic_net minus lasso | -0.10 | [-0.25, +0.05] | 0.84 |
| elastic_net minus ridge | -0.90 | [-1.95, -0.02] | 0.99 |
| elastic_net minus ols | -41.43 | [-77.98, -0.03] | 0.98 |
| elastic_net minus training_mean | -8.82 | [-13.22, -3.39] | 1.00 |
| elastic_net minus persistence | +13.38 | [+8.79, +19.24] | 0.00 |

Elastic net keeps 28 of 29 predictors at the chosen alpha.

Predictors not used:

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
| wgi_rule_of_law | 0.01 | 0.99 |
| sanitation_safely_managed | 0.01 | 0.99 |
| wgi_corruption_control | 0.01 | 0.99 |
| wgi_regulatory_quality | 0.01 | 0.99 |
| water_basic | 0.01 | 0.99 |
| co2_per_capita | 0.01 | 0.99 |
| wgi_gov_effectiveness | 0.01 | 0.99 |
| malaria_incidence | 0.01 | 0.99 |
| electricity_access | 0.01 | 0.99 |
| wgi_voice_accountability | 0.02 | 0.98 |
| secondary_enrol_female | 0.02 | 0.98 |
| life_exp_female | 0.02 | 0.98 |
| fies_mod_sev | 0.03 | 0.97 |
| wgi_political_stability | 0.03 | 0.97 |
| life_exp_male | 0.03 | 0.97 |
| unemployment | 0.06 | 0.94 |
| life_exp_ratio_f_m | 0.14 | 0.86 |
| pop_growth | 0.19 | 0.81 |
| food_production_index | 0.34 | 0.66 |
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
