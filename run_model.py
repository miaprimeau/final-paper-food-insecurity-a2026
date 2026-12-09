"""run_model.py - elastic net on the country-year FIES panel, with benchmarks and honest evaluation.

    python run_model.py              # everything: main outcome, severe outcome, two robustness runs
    python run_model.py --quick      # same, fewer bootstrap draws (a 1-2 minute check that it runs)
    python run_model.py --selftest   # offline check on a made-up panel (no real data needed)

Run `python get_data.py` first: this script reads data/processed/panel.csv (and, if present,
results/tables/variables.csv for the predictor families). Design: claude/final-paper-model-design.md.

What it does, in order (the specification was revised after two earlier scorings of the test years;
see 'revisions' in the summary.md settings. Each run scores the test years once)
----------------------------------------------------------------------------------------------
1. Predictors = every numeric column of panel.csv EXCEPT the outcomes and their copies
   (fies_*, pou) and three columns that duplicate others exactly or are not usable
   (see NOT_USED). Four skewed variables get a fixed transform (see TRANSFORMS).
   Predictors missing in more than half of the TRAINING rows are dropped. A predictor missing
   in more than half of the TEST rows is also dropped (predictor availability only, the test
   outcome is not used; this affected poverty_headcount).
2. Train 2015-2020, test 2021-2023. The test years are opened once, at the end.
3. Inside every cross-validation fold: median imputation -> standardisation -> model.
4. Elastic net tuned over (alpha, l1_ratio) by expanding-window CV by year:
   train <=2016 / validate 2017, ... , train <=2019 / validate 2020. Minimum CV error is the
   headline; the one-standard-error choice is reported beside it.
5. Benchmarks on the same test rows: training mean, persistence (last year's value),
   OLS, lasso, ridge (lasso and ridge tuned on the same CV folds).
6. Uncertainty: 95% intervals from a bootstrap over COUNTRIES in the test years, for RMSE,
   MAE and the RMSE difference between the elastic net and each benchmark.
7. Stability selection: 200 bootstrap resamples of training countries, selection frequency
   per predictor and per family (chapter 05; Meinshausen & Buhlmann 2010).
8. Also: grouped-by-country CV error, OLS residual checks (chapter 03), between/within
   variance shares (chapter 06), coefficient path, CV curve.
Runs: main (fies_mod_sev), severe (fies_severe), gap2020 (2020 left out of training, because FIES
3-year averages make the 2020 label (2019-2021) and the 2021 label (2020-2022) share two survey
years; the 2019 label (2018-2020) still shares 2020 with it, so this is a partial check, not a
no-overlap one), log_outcome (log(1+y) outcome).

Outputs: results/model/summary.md (read this first) and one folder per run.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
import time
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402
from sklearn.exceptions import ConvergenceWarning  # noqa: E402
from sklearn.impute import SimpleImputer  # noqa: E402
from sklearn.linear_model import ElasticNet, LinearRegression, Ridge, enet_path  # noqa: E402
from sklearn.model_selection import GridSearchCV, GroupKFold, cross_val_score  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

warnings.filterwarnings("ignore", category=ConvergenceWarning)

HERE = Path(__file__).resolve().parent
PANEL = HERE / "data" / "processed" / "panel.csv"
VARIABLES = HERE / "results" / "tables" / "variables.csv"
OUTDIR = HERE / "results" / "model"

# ------------------------------------------------------------------------------------------
# Every modelling choice lives here.
# ------------------------------------------------------------------------------------------
SEED = 60033                                  # the course seed
TRAIN_YEARS = [2015, 2016, 2017, 2018, 2019, 2020]
TEST_YEARS = [2021, 2022, 2023]
VALIDATION_YEARS = [2017, 2018, 2019, 2020]   # expanding window: each validated on all earlier years
MAIN, SEVERE = "fies_mod_sev", "fies_severe"

# never predictors: the outcomes and their copies
NEVER_PREDICTORS = {"fies_mod_sev", "fies_severe", "pou", "fies_mod_sev_wdi", "fies_severe_wdi"}
# in the panel but not used as predictors, with the reason printed in the summary
NOT_USED = {
    "wgi_composite": "exact mean of the six WGI estimates, which are all in the model",
    "staple_energy_share": "exactly 100 minus nonstaple_energy_share, which is in the model",
    "battle_deaths": "WDI leaves it blank when a country had no battle deaths, so blanks are not "
                     "missing values; replaced by conflict_death_rate (UCDP), whose blanks are set to 0 "
                     "by a stated assumption in get_data.py",
}
# fixed transforms (no parameters estimated from data, so no leakage)
TRANSFORMS = {
    "gdp_pc_ppp": "log",              # SRCJ 2017 and Smith & Haddad 2015 use log GDP per capita
    "ghg_total_mt": "signed_log1p",   # totals span five orders of magnitude across countries
    "inflation": "signed_log1p",      # hyperinflation years (thousands of %) would dominate otherwise
    "conflict_death_rate": "signed_log1p",   # deaths per 100,000: zero for most countries, huge in a few
}
MAX_MISSING_TRAIN = 0.5               # drop a predictor missing in more than half the training rows
MAX_MISSING_TEST = 0.5                # ... or in more than half the test rows (mostly imputed there); predictor availability only, not test outcomes

EN_ALPHAS = np.logspace(-3, np.log10(30), 20)
L1_RATIOS = [0.1, 0.3, 0.5, 0.7, 0.9, 0.95, 1.0]
RIDGE_ALPHAS = np.logspace(-4, 5, 55)
N_STABILITY = 200
STABILITY_THRESHOLD = 0.6
N_BOOT_TEST = 1000
LEAK_CORRELATION = 0.98               # a predictor this correlated with the outcome is treated as a leak
FAMILY_FALLBACK = {                   # used only if results/tables/variables.csv is missing
    "gdp_pc_ppp": "macro", "inflation": "macro", "unemployment": "macro", "fdi_inflow_pct_gdp": "macro",
    "poverty_headcount": "macro", "hdi": "macro",
    "cereal_import_dependency": "trade", "food_imports_share_exports": "trade", "food_price_volatility": "trade",
    "temp_anomaly_c": "climate", "temp_mean_c": "climate", "co2_per_capita": "climate", "ghg_total_mt": "climate",
    "literacy_adult": "social", "secondary_enrol_female": "social", "life_exp_female": "social",
    "life_exp_male": "social", "life_exp_ratio_f_m": "social",
    "urban_pop_pct": "demographic", "pop_growth": "demographic", "pop_0_14_pct": "demographic",
    "water_safely_managed": "health/infrastructure", "water_basic": "health/infrastructure",
    "sanitation_safely_managed": "health/infrastructure", "sanitation_basic": "health/infrastructure",
    "electricity_access": "health/infrastructure", "malaria_incidence": "health/infrastructure",
    "irrigated_share_arable": "agriculture", "food_production_variability": "agriculture",
    "food_supply_variability": "agriculture", "caloric_losses": "agriculture",
    "dietary_energy_adequacy": "agriculture", "protein_supply": "agriculture", "fat_supply": "agriculture",
    "nonstaple_energy_share": "agriculture", "food_production_index": "agriculture",
    "conflict_death_rate": "conflict",
}
FAMILY_RENAME = {"trade/prices": "trade", "macro/social": "macro"}

QUICK = False
_TEST_OPENED: set[str] = set()


def log(msg: str = "") -> None:
    print(msg, flush=True)


class LeakError(RuntimeError):
    """Raised when a check finds information from the outcome or the test years in training."""


# ------------------------------------------------------------------------------------------
# Data
# ------------------------------------------------------------------------------------------
def load_families(columns) -> dict[str, str]:
    fam = dict(FAMILY_FALLBACK)
    if VARIABLES.exists():
        v = pd.read_csv(VARIABLES)
        if {"column", "family"}.issubset(v.columns):
            fam.update(dict(zip(v["column"], v["family"].astype(str))))
    out = {}
    for c in columns:
        raw = fam.get(c, "governance" if c.startswith("wgi_") else "other")
        f = FAMILY_RENAME.get(raw, raw)
        out[c] = f
    return out


def transform(name: str, s: pd.Series) -> pd.Series:
    kind = TRANSFORMS.get(name)
    if kind == "log":
        return np.log(s.where(s > 0))
    if kind == "signed_log1p":
        return np.sign(s) * np.log1p(s.abs())
    return s


def prepare(panel: pd.DataFrame, outcome: str, train_years, test_years) -> dict:
    """Build training and test matrices. Data-dependent choices use training rows only, except that a
    predictor is dropped if it is missing in more than half the TEST rows (predictor availability, not outcomes)."""
    for col in ("iso3", "year", outcome):
        if col not in panel.columns:
            raise SystemExit(f"panel.csv has no column '{col}'. Re-run get_data.py.")
    df = panel[panel[outcome].notna() & panel["year"].isin(list(train_years) + list(test_years))].copy()
    df = df.sort_values(["year", "iso3"]).reset_index(drop=True)

    numeric = [c for c in df.columns if c not in ("iso3", "year") and pd.api.types.is_numeric_dtype(df[c])]
    dropped = {}
    candidates = []
    for c in numeric:
        if c in NEVER_PREDICTORS:
            continue
        if c in NOT_USED:
            dropped[c] = NOT_USED[c]
            continue
        candidates.append(c)
    for c in candidates:
        df[c] = transform(c, df[c].astype(float))

    is_train = df["year"].isin(train_years).to_numpy()
    is_test = df["year"].isin(test_years).to_numpy()
    tr = df[is_train]
    te = df[is_test]
    predictors = []
    for c in candidates:
        miss = tr[c].isna().mean()
        miss_te = te[c].isna().mean() if len(te) else 0.0
        if miss > MAX_MISSING_TRAIN:
            dropped[c] = f"missing in {miss:.0%} of training rows"
        elif miss_te > MAX_MISSING_TEST:
            dropped[c] = (f"missing in {miss_te:.0%} of test rows (series ends early?); it would be filled "
                          "with the training median there")
        elif tr[c].nunique(dropna=True) < 2:
            dropped[c] = "constant in the training rows"
        else:
            predictors.append(c)
    if not predictors:
        raise SystemExit("No usable predictors left. Check data_report.md from get_data.py.")

    # --- leakage checks -----------------------------------------------------------------
    bad = [c for c in predictors if c in NEVER_PREDICTORS or c.startswith("fies") or c == "pou"]
    if bad:
        raise LeakError(f"outcome columns among the predictors: {bad}")
    for c in predictors:
        pair = tr[[c, outcome]].dropna()
        if len(pair) > 10 and abs(pair[c].corr(pair[outcome])) > LEAK_CORRELATION:
            raise LeakError(f"'{c}' is correlated {pair[c].corr(pair[outcome]):.3f} with {outcome} in the "
                            "training rows: it looks like a copy of the outcome. Add it to NEVER_PREDICTORS "
                            "if so, or raise LEAK_CORRELATION if you are sure it is a genuine predictor.")
    if set(df.loc[is_train, "year"]) & set(df.loc[is_test, "year"]):
        raise LeakError("a year is in both the training and the test rows")
    if not is_test.any():
        raise SystemExit(f"No test rows ({test_years}) with {outcome} observed.")

    return {
        "df": df, "predictors": predictors, "dropped": dropped,
        "X_tr": df.loc[is_train, predictors].reset_index(drop=True),
        "y_tr": df.loc[is_train, outcome].to_numpy(float),
        "g_tr": df.loc[is_train, "iso3"].to_numpy(),
        "yr_tr": df.loc[is_train, "year"].to_numpy(int),
        "X_te": df.loc[is_test, predictors].reset_index(drop=True),
        "y_te": df.loc[is_test, outcome].to_numpy(float),
        "g_te": df.loc[is_test, "iso3"].to_numpy(),
        "yr_te": df.loc[is_test, "year"].to_numpy(int),
    }


def expanding_folds(years: np.ndarray, validation_years) -> list[tuple[np.ndarray, np.ndarray]]:
    """Each fold trains on every year before the validation year. Never the other way round."""
    folds = []
    for v in validation_years:
        tr = np.where(years < v)[0]
        va = np.where(years == v)[0]
        if len(tr) == 0 or len(va) == 0:
            raise SystemExit(f"expanding-window fold for {v} has no rows; check the panel years.")
        if years[tr].max() >= v:
            raise LeakError("a training fold contains its own validation year or a later one")
        folds.append((tr, va))
    return folds


# ------------------------------------------------------------------------------------------
# Models
# ------------------------------------------------------------------------------------------
def pipe(model) -> Pipeline:
    """Imputation and standardisation are fitted inside each fold, never on the whole sample."""
    return Pipeline([
        ("impute", SimpleImputer(strategy="median", keep_empty_features=True)),
        ("scale", StandardScaler()),
        ("model", model),
    ])


def tune(model, grid: dict, X, y, folds) -> GridSearchCV:
    gs = GridSearchCV(pipe(model), grid, cv=folds, scoring="neg_mean_squared_error",
                      refit=True, n_jobs=1, error_score="raise")
    gs.fit(X, y)
    return gs


def cv_table(gs: GridSearchCV) -> pd.DataFrame:
    res = gs.cv_results_
    k = len([key for key in res if key.startswith("split") and key.endswith("_test_score")])
    folds = np.column_stack([-res[f"split{i}_test_score"] for i in range(k)])
    t = pd.DataFrame({
        "alpha": np.asarray(res["param_model__alpha"], float),
        "l1_ratio": np.asarray(res["param_model__l1_ratio"], float),
        "cv_mse": folds.mean(axis=1),
        "cv_se": folds.std(axis=1, ddof=1) / np.sqrt(k),
    })
    return t


def one_se_choice(t: pd.DataFrame, l1: float) -> float:
    """Largest alpha (simplest model) at the chosen l1_ratio whose CV error is within one SE of the minimum."""
    sub = t[np.isclose(t["l1_ratio"], l1)]
    best = sub.loc[sub["cv_mse"].idxmin()]
    ok = sub[sub["cv_mse"] <= best["cv_mse"] + best["cv_se"]]
    return float(ok["alpha"].max())


def persistence(panel: pd.DataFrame, outcome: str, g: np.ndarray, yr: np.ndarray) -> np.ndarray:
    """Prediction for (country, t) = the observed outcome for (country, t-1); NaN if not observed."""
    s = panel.dropna(subset=[outcome]).set_index(["iso3", "year"])[outcome]
    s = s[~s.index.duplicated()]
    keys = list(zip(g, yr - 1))
    return np.array([s.get(k, np.nan) for k in keys], float)


# ------------------------------------------------------------------------------------------
# Evaluation on the test years (opened once per run)
# ------------------------------------------------------------------------------------------
def score_test(run: str, preds: dict[str, np.ndarray], y: np.ndarray, g: np.ndarray, out: Path,
               yr: np.ndarray | None = None):
    if run in _TEST_OPENED:
        raise LeakError(f"the test years were already scored for run '{run}'")
    _TEST_OPENED.add(run)

    common = ~np.isnan(preds["persistence"])
    rows = []
    for sample, mask in (("common", common), ("all", np.ones_like(common))):
        for name, p in preds.items():
            m = mask & ~np.isnan(p)
            if name == "persistence" and sample == "all":
                continue
            e = y[m] - p[m]
            sst = ((y[m] - y[m].mean()) ** 2).sum()
            rows.append({"sample": sample, "model": name, "n_rows": int(m.sum()),
                         "n_countries": int(pd.Series(g[m]).nunique()),
                         "rmse": float(np.sqrt(np.mean(e ** 2))), "mae": float(np.mean(np.abs(e))),
                         "r2": float(1 - (e ** 2).sum() / sst) if sst > 0 else np.nan})
    # Post-hoc sensitivity rows (added after the test years had been seen; labelled as such everywhere).
    # (a) predictions clipped to the valid 0-100 range; (b) the single worst-predicted row of the elastic net
    # removed for every model. They answer "is one impossible or extreme prediction driving the score?".
    err_en = np.where(common, np.abs(y - preds["elastic_net"]), -np.inf)
    worst = int(np.argmax(err_en))
    worst_label = f"{g[worst]} {int(yr[worst]) if yr is not None else ''}".strip()
    for sample, mask, clip in (("common_clipped_0_100", common, True),
                               ("common_without_worst_row", common & (np.arange(len(y)) != worst), False)):
        for name, p in preds.items():
            q = np.clip(p, 0, 100) if clip else p
            m = mask & ~np.isnan(q)
            e = y[m] - q[m]
            sst = ((y[m] - y[m].mean()) ** 2).sum()
            rows.append({"sample": sample, "model": name, "n_rows": int(m.sum()),
                         "n_countries": int(pd.Series(g[m]).nunique()),
                         "rmse": float(np.sqrt(np.mean(e ** 2))), "mae": float(np.mean(np.abs(e))),
                         "r2": float(1 - (e ** 2).sum() / sst) if sst > 0 else np.nan,
                         "note": f"row removed: {worst_label}" if sample.endswith("worst_row") else ""})
    perf = pd.DataFrame(rows)

    # country bootstrap on the common sample
    yc, gc = y[common], g[common]
    countries, inv = np.unique(gc, return_inverse=True)
    n_c = np.bincount(inv, minlength=len(countries)).astype(float)
    sse, sae = {}, {}
    for name, p in preds.items():
        e = yc - p[common]
        sse[name] = np.bincount(inv, weights=e ** 2, minlength=len(countries))
        sae[name] = np.bincount(inv, weights=np.abs(e), minlength=len(countries))
    rng = np.random.default_rng(SEED)
    B = 200 if QUICK else N_BOOT_TEST
    draws = rng.multinomial(len(countries), np.full(len(countries), 1 / len(countries)), size=B).astype(float)
    nrow = draws @ n_c
    boot_rmse = {k: np.sqrt((draws @ v) / nrow) for k, v in sse.items()}
    boot_mae = {k: (draws @ v) / nrow for k, v in sae.items()}

    def ci(a):
        return np.percentile(a, [2.5, 97.5])

    perf["rmse_ci_low"] = np.nan
    perf["rmse_ci_high"] = np.nan
    perf["mae_ci_low"] = np.nan
    perf["mae_ci_high"] = np.nan
    for name in preds:
        i = perf.index[(perf["sample"] == "common") & (perf["model"] == name)]
        perf.loc[i, ["rmse_ci_low", "rmse_ci_high"]] = ci(boot_rmse[name])
        perf.loc[i, ["mae_ci_low", "mae_ci_high"]] = ci(boot_mae[name])

    diffs = []
    for name in preds:
        if name == "elastic_net":
            continue
        d = boot_rmse["elastic_net"] - boot_rmse[name]
        point = float(perf.query("sample=='common' and model=='elastic_net'")["rmse"].iloc[0]
                      - perf.query("sample=='common' and model==@name")["rmse"].iloc[0])
        lo, hi = ci(d)
        same = bool(np.allclose(preds["elastic_net"], preds[name], equal_nan=True))
        diffs.append({"comparison": f"elastic_net minus {name}", "rmse_difference": point,
                      "ci_low": lo, "ci_high": hi, "identical_predictions": same,
                      "share_of_draws_elastic_net_better": np.nan if same else float((d < 0).mean())})
    diffs = pd.DataFrame(diffs)
    perf.to_csv(out / "performance.csv", index=False)
    diffs.to_csv(out / "rmse_differences.csv", index=False)
    return perf, diffs


# ------------------------------------------------------------------------------------------
# Stability selection
# ------------------------------------------------------------------------------------------
def stability(X, y, g, predictors, families, alpha, l1) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(SEED)
    countries = np.unique(g)
    rows_of = {c: np.where(g == c)[0] for c in countries}
    fam_list = sorted(set(families[p] for p in predictors))
    fam_idx = {f: [i for i, p in enumerate(predictors) if families[p] == f] for f in fam_list}
    B = 30 if QUICK else N_STABILITY
    sel = np.zeros(len(predictors))
    pos = np.zeros(len(predictors))
    fam_hit = dict.fromkeys(fam_list, 0)
    for _ in range(B):
        draw = rng.choice(countries, size=len(countries), replace=True)
        idx = np.concatenate([rows_of[c] for c in draw])
        m = pipe(ElasticNet(alpha=alpha, l1_ratio=l1, max_iter=50_000)).fit(X.iloc[idx], y[idx])
        coef = m.named_steps["model"].coef_
        nz = np.abs(coef) > 1e-8
        sel += nz
        pos += nz & (coef > 0)
        for f in fam_list:
            fam_hit[f] += bool(nz[fam_idx[f]].any())
    st = pd.DataFrame({"predictor": predictors, "family": [families[p] for p in predictors],
                       "selection_frequency": sel / B,
                       "share_positive_when_selected": np.where(sel > 0, pos / np.maximum(sel, 1), np.nan)})
    fam = pd.DataFrame({"family": fam_list, "n_predictors": [len(fam_idx[f]) for f in fam_list],
                        "any_member_selected_frequency": [fam_hit[f] / B for f in fam_list]})
    return st.sort_values("selection_frequency", ascending=False), \
        fam.sort_values("any_member_selected_frequency", ascending=False)


# ------------------------------------------------------------------------------------------
# Figures and diagnostics
# ------------------------------------------------------------------------------------------
def plot_cv_curve(t, l1, a_min, a_1se, out, title):
    sub = t[np.isclose(t["l1_ratio"], l1)].sort_values("alpha")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(sub["alpha"], sub["cv_mse"], marker="o", ms=3, color="#1f4e79")
    ax.fill_between(sub["alpha"], sub["cv_mse"] - sub["cv_se"], sub["cv_mse"] + sub["cv_se"],
                    color="#1f4e79", alpha=0.15, lw=0)
    ax.axvline(a_min, color="#c0392b", ls="--", lw=1.4, label=f"minimum (alpha = {a_min:.3g})")
    ax.axvline(a_1se, color="black", ls=":", lw=1.4, label=f"one standard error (alpha = {a_1se:.3g})")
    ax.set_xscale("log")
    ax.set_xlabel("penalty alpha (lambda)")
    ax.set_ylabel("expanding-window CV mean squared error")
    ax.set_title(f"{title}: CV curve at l1_ratio = {l1}", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "cv_curve.png", dpi=160)
    plt.close(fig)


def plot_path(model, X_tr, y_tr, predictors, l1, a_min, a_1se, out, title):
    Z = model.named_steps["scale"].transform(model.named_steps["impute"].transform(X_tr))
    grid = np.logspace(np.log10(EN_ALPHAS.min()), np.log10(EN_ALPHAS.max()), 80)
    alphas, coefs, _ = enet_path(Z, y_tr - y_tr.mean(), l1_ratio=l1, alphas=grid, max_iter=50_000)
    final = model.named_steps["model"].coef_
    top = [j for j in np.argsort(-np.abs(final))[:8] if abs(final[j]) > 0]
    cmap = plt.get_cmap("tab10")
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for j in range(coefs.shape[0]):
        if j not in top:
            ax.plot(alphas, coefs[j], lw=0.8, alpha=0.45, color="#9aa5b1")
    for k, j in enumerate(top):
        ax.plot(alphas, coefs[j], lw=1.9, color=cmap(k), label=predictors[j])
    ax.axvline(a_min, color="#c0392b", ls="--", lw=1.2)
    ax.axvline(a_1se, color="black", ls=":", lw=1.2)
    ax.axhline(0, color="grey", lw=0.8)
    ax.set_xscale("log")
    ax.set_xlabel("penalty alpha (lambda)  - dashed: chosen, dotted: one standard error")
    ax.set_ylabel("coefficient (per standard deviation)")
    ax.set_title(f"{title}: elastic net path at l1_ratio = {l1}", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=7, loc="best")
    fig.tight_layout()
    fig.savefig(out / "coefficient_path.png", dpi=160)
    plt.close(fig)


def plot_stability(st, fam, out, title, fname="stability.png", col="selection_frequency", label="stability selection"):
    fig, axes = plt.subplots(1, 2, figsize=(11, max(4, 0.25 * len(st))),
                             gridspec_kw={"width_ratios": [3, 2]})
    s = st.iloc[::-1]
    colors = ["#c0392b" if v >= STABILITY_THRESHOLD else "#9aa5b1" for v in s[col]]
    axes[0].barh(s["predictor"], s[col], color=colors)
    axes[0].axvline(STABILITY_THRESHOLD, color="black", ls="--", lw=0.8)
    axes[0].set_xlim(0, 1)
    axes[0].set_xlabel("share of bootstrap resamples where selected")
    axes[0].tick_params(axis="y", labelsize=7)
    f = fam.iloc[::-1]
    axes[1].barh(f["family"], f["any_member_selected_frequency"], color="#1f4e79")
    axes[1].set_xlim(0, 1)
    axes[1].set_xlabel("share where at least one member selected")
    fig.suptitle(f"{title}: {label}", fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out / fname, dpi=160)
    plt.close(fig)


def plot_test(y, preds, g, out, title):
    common = ~np.isnan(preds["persistence"])
    fig, ax = plt.subplots(figsize=(5.2, 5))
    ax.scatter(y[common], preds["elastic_net"][common], s=10, alpha=0.6, color="#1f4e79", label="elastic net")
    ax.scatter(y[common], preds["persistence"][common], s=10, alpha=0.4, color="#c0392b", label="persistence")
    lim = [0, max(np.nanmax(y), np.nanmax(preds["elastic_net"])) * 1.05]
    ax.plot(lim, lim, color="black", lw=0.8)
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_xlabel("observed (test years)")
    ax.set_ylabel("predicted")
    ax.set_title(f"{title}: test years", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "test_predictions.png", dpi=160)
    plt.close(fig)


def ols_diagnostics(ols, X_tr, y_tr, out) -> dict:
    """Chapter 03 checks on the OLS benchmark: residuals vs fitted, QQ plot, Breusch-Pagan."""
    fitted = ols.predict(X_tr)
    e = y_tr - fitted
    Z = ols.named_steps["scale"].transform(ols.named_steps["impute"].transform(X_tr))
    A = np.column_stack([np.ones(len(Z)), Z])
    u = e ** 2
    b, *_ = np.linalg.lstsq(A, u, rcond=None)
    r2 = 1 - ((u - A @ b) ** 2).sum() / ((u - u.mean()) ** 2).sum()
    lm = len(u) * r2
    p_bp = float(stats.chi2.sf(lm, Z.shape[1]))
    order = np.argsort(fitted)
    bins = np.array_split(order, 12)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].scatter(fitted, e, s=8, alpha=0.5, color="#1f4e79")
    axes[0].plot([fitted[i].mean() for i in bins], [e[i].mean() for i in bins], color="#c0392b",
                 lw=2, label="mean residual in 12 bins")
    axes[0].axhline(0, color="black", lw=0.8)
    axes[0].set_xlabel("fitted (training rows)")
    axes[0].set_ylabel("residual")
    axes[0].legend(frameon=False, fontsize=8)
    stats.probplot(e, dist="norm", plot=axes[1])
    axes[1].set_title("normal QQ plot of residuals")
    fig.suptitle(f"OLS benchmark: Breusch-Pagan LM = {lm:.1f}, p = {p_bp:.3g}", fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out / "ols_residuals.png", dpi=160)
    plt.close(fig)
    curvature = float(np.ptp([e[i].mean() for i in bins]) / e.std())
    return {"breusch_pagan_lm": lm, "breusch_pagan_p": p_bp,
            "binned_residual_range_in_sd": curvature}


def variance_decomposition(df: pd.DataFrame, cols, out: Path) -> pd.DataFrame:
    rows = []
    for c in cols:
        d = df[["iso3", c]].dropna()
        if len(d) < 3 or d[c].var() == 0:
            continue
        within = d[c] - d.groupby("iso3")[c].transform("mean")
        tot = d[c].var(ddof=1)
        rows.append({"variable": c, "n_rows": len(d), "total_variance": tot,
                     "within_country_share": within.var(ddof=1) / tot,
                     "between_country_share": 1 - within.var(ddof=1) / tot})
    t = pd.DataFrame(rows)
    t.to_csv(out / "variance_decomposition.csv", index=False)
    return t


# ------------------------------------------------------------------------------------------
# One run
# ------------------------------------------------------------------------------------------
def run(name: str, panel: pd.DataFrame, outcome: str, train_years, test_years, val_years,
        log_outcome: bool = False, full: bool = True) -> dict:
    title = f"{name} ({outcome}{', log(1+y)' if log_outcome else ''})"
    log(f"\n=== Run '{name}': outcome {outcome}{' on log(1+y)' if log_outcome else ''}, "
        f"train {train_years[0]}-{train_years[-1]}, test {test_years[0]}-{test_years[-1]} ===")
    out = OUTDIR / name
    out.mkdir(parents=True, exist_ok=True)
    d = prepare(panel, outcome, train_years, test_years)
    families = load_families(d["predictors"])
    X_tr, X_te = d["X_tr"], d["X_te"]
    y_tr_raw, y_te = d["y_tr"], d["y_te"]
    y_tr = np.log1p(y_tr_raw) if log_outcome else y_tr_raw
    back = np.expm1 if log_outcome else (lambda a: a)
    log(f"  training rows {len(y_tr)} ({len(set(d['g_tr']))} countries), test rows {len(y_te)} "
        f"({len(set(d['g_te']))} countries), predictors {len(d['predictors'])}")

    folds = expanding_folds(d["yr_tr"], val_years)
    for tr_i, va_i in folds:   # the test years never enter tuning
        assert not set(d["yr_tr"][tr_i]) & set(test_years) and not set(d["yr_tr"][va_i]) & set(test_years)

    log("  tuning elastic net ...")
    gs = tune(ElasticNet(max_iter=50_000), {"model__alpha": EN_ALPHAS, "model__l1_ratio": L1_RATIOS},
              X_tr, y_tr, folds)
    a_min = float(gs.best_params_["model__alpha"])
    l1 = float(gs.best_params_["model__l1_ratio"])
    t = cv_table(gs)
    t.to_csv(out / "tuning_grid.csv", index=False)
    a_1se = one_se_choice(t, l1)
    edge = "upper" if a_min == EN_ALPHAS.max() else ("lower" if a_min == EN_ALPHAS.min() else "")
    log(f"  chosen alpha {a_min:.4g}, l1_ratio {l1}; one-SE alpha {a_1se:.4g}"
        f"{'  (WARNING: at the upper edge of the grid)' if edge == 'upper' else ''}"
        f"{'  (smallest penalty in the grid: close to no shrinkage)' if edge == 'lower' else ''}")
    en = gs.best_estimator_
    en_1se = pipe(ElasticNet(alpha=a_1se, l1_ratio=l1, max_iter=50_000)).fit(X_tr, y_tr)

    log("  tuning lasso and ridge benchmarks on the same folds ...")
    lasso = tune(ElasticNet(max_iter=50_000), {"model__alpha": EN_ALPHAS, "model__l1_ratio": [1.0]},
                 X_tr, y_tr, folds)
    ridge = tune(Ridge(), {"model__alpha": RIDGE_ALPHAS}, X_tr, y_tr, folds)
    ols = pipe(LinearRegression()).fit(X_tr, y_tr)
    ra = float(ridge.best_params_["model__alpha"])
    ridge_edge_check = "upper" if ra == RIDGE_ALPHAS.max() else ("lower" if ra == RIDGE_ALPHAS.min() else "")
    if ridge_edge_check == "upper":
        log("  WARNING: ridge alpha is at the upper edge of its grid")

    grouped_k = min(5, len(set(d["g_tr"])))
    grouped_mse = -cross_val_score(pipe(ElasticNet(alpha=a_min, l1_ratio=l1, max_iter=50_000)), X_tr, y_tr,
                                   groups=d["g_tr"], cv=GroupKFold(n_splits=grouped_k),
                                   scoring="neg_mean_squared_error").mean()
    expanding_mse = float(-gs.best_score_)

    # ----- test years: opened here, once -----
    preds = {
        "elastic_net": back(en.predict(X_te)),
        "elastic_net_1se": back(en_1se.predict(X_te)),
        "lasso": back(lasso.predict(X_te)),
        "ridge": back(ridge.predict(X_te)),
        "ols": back(ols.predict(X_te)),
        "training_mean": np.full(len(y_te), y_tr_raw.mean()),
        "persistence": persistence(panel, outcome, d["g_te"], d["yr_te"]),
    }
    perf, diffs = score_test(name, preds, y_te, d["g_te"], out, d["yr_te"])
    plot_test(y_te, preds, d["g_te"], out, title)
    pd.DataFrame({"country": d["g_te"], "year": d["yr_te"], "observed": y_te, **preds}).to_csv(
        out / "test_predictions.csv", index=False)      # one row per test country-year, for error checks

    coef = en.named_steps["model"].coef_
    scale = en.named_steps["scale"].scale_
    ct = pd.DataFrame({"predictor": d["predictors"], "family": [families[p] for p in d["predictors"]],
                       "transform": [TRANSFORMS.get(p, "none") for p in d["predictors"]],
                       "coef_per_sd": coef, "coef_per_unit": coef / scale,
                       "selected": np.abs(coef) > 1e-8})
    result = {"name": name, "outcome": outcome, "log_outcome": log_outcome, "d": d, "a_min": a_min,
              "a_1se": a_1se, "l1": l1, "edge": edge, "perf": perf, "diffs": diffs,
              "expanding_mse": expanding_mse, "grouped_mse": grouped_mse, "grouped_k": grouped_k,
              "lasso_alpha": float(lasso.best_params_["model__alpha"]),
              "ridge_alpha": float(ridge.best_params_["model__alpha"]), "ridge_edge": ridge_edge_check,
              "families": families}

    if full:
        log("  stability selection at the one-SE penalty (headline) and at the CV minimum ...")
        st, fam = stability(X_tr, y_tr, d["g_tr"], d["predictors"], families, a_1se, l1)
        st_min, fam_min = stability(X_tr, y_tr, d["g_tr"], d["predictors"], families, a_min, l1)
        st.to_csv(out / "stability.csv", index=False)
        fam.to_csv(out / "stability_by_family.csv", index=False)
        st_min.to_csv(out / "stability_at_cv_minimum.csv", index=False)
        fam_min.to_csv(out / "stability_by_family_at_cv_minimum.csv", index=False)
        # Added after the first model runs (disclosed): the elastic net the CV chose was close to ridge,
        # so nearly everything was selected. The lasso at its own one-SE penalty gives a real shortlist.
        a_lasso = one_se_choice(cv_table(lasso), 1.0)
        log(f"  stability selection for the lasso at its own one-SE penalty (alpha = {a_lasso:.4g}) ...")
        st_l, fam_l = stability(X_tr, y_tr, d["g_tr"], d["predictors"], families, a_lasso, 1.0)
        st_l.to_csv(out / "stability_lasso_1se.csv", index=False)
        fam_l.to_csv(out / "stability_by_family_lasso_1se.csv", index=False)
        result["lasso_a_1se"] = a_lasso
        st = st.merge(st_min[["predictor", "selection_frequency"]].rename(
            columns={"selection_frequency": "selection_frequency_at_cv_minimum"}), on="predictor", how="left")
        st = st.merge(st_l[["predictor", "selection_frequency", "share_positive_when_selected"]].rename(
            columns={"selection_frequency": "selection_frequency_lasso_1se",
                     "share_positive_when_selected": "share_positive_lasso_1se"}), on="predictor", how="left")
        ct = ct.merge(st[["predictor", "selection_frequency", "share_positive_when_selected",
                          "selection_frequency_at_cv_minimum", "selection_frequency_lasso_1se",
                          "share_positive_lasso_1se"]], on="predictor", how="left")
        plot_stability(st, fam, out, title)
        plot_stability(st_l.merge(st[["predictor"]], on="predictor"), fam_l, out, title,
                       fname="stability_lasso_1se.png", label="stability selection, lasso at its one-SE penalty")
        result["family_stability_lasso"] = fam_l
        plot_cv_curve(t, l1, a_min, a_1se, out, title)
        plot_path(en, X_tr, y_tr, d["predictors"], l1, a_min, a_1se, out, title)
        result["diag"] = ols_diagnostics(ols, X_tr, y_tr, out)
        result["stability"], result["family_stability"] = st, fam
    ct = ct.sort_values("coef_per_sd", key=np.abs, ascending=False)
    ct.to_csv(out / "coefficients.csv", index=False)
    result["coef"] = ct
    com = perf[perf["sample"] == "common"].set_index("model")["rmse"]
    log(f"  test RMSE (common rows): elastic net {com['elastic_net']:.2f}, "
        f"persistence {com['persistence']:.2f}, training mean {com['training_mean']:.2f}")
    return result


# ------------------------------------------------------------------------------------------
# Summary
# ------------------------------------------------------------------------------------------
def fmt_perf(perf: pd.DataFrame) -> list[str]:
    p = perf[perf["sample"] == "common"]
    lines = ["| model | RMSE [95% CI] | MAE [95% CI] | R2 | rows | countries |", "|---|---|---|---|---|---|"]
    for _, r in p.iterrows():
        lines.append(f"| {r['model']} | {r['rmse']:.2f} [{r['rmse_ci_low']:.2f}, {r['rmse_ci_high']:.2f}] | "
                     f"{r['mae']:.2f} [{r['mae_ci_low']:.2f}, {r['mae_ci_high']:.2f}] | {r['r2']:.3f} | "
                     f"{r['n_rows']} | {r['n_countries']} |")
    return lines


def write_summary(results: list[dict], var_dec: pd.DataFrame) -> None:
    L = ["# Model results", "",
         f"Written by run_model.py on {time.strftime('%Y-%m-%d %H:%M')}. Seed {SEED}."
         f"{' QUICK MODE: fewer bootstrap draws; do not report these intervals.' if QUICK else ''}", "",
         "The specification was revised AFTER two earlier scorings of the test years (see settings: "
         "'revisions'). The revisions were motivated by missing data and the literature, not by test "
         "scores, but the test years are no longer untouched and the paper must say so. Each run still scores "
         "the test years once. Earlier results are kept in results/model_run1_* and results/model_run2_*. "
         f"Runs: {', '.join(r['name'] for r in results)}.", "",
         "Coefficients come from a model whose variables were selected on the same data: they carry no "
         "valid standard errors or p-values (chapter 05). Selection frequencies are reported instead. "
         "Associations only, no causal claim.", "",
         "The models use predictors from the SAME year as the outcome, so the test is a 'nowcast' of later "
         "years from their own conditions, not a forecast. Persistence uses last year's observed outcome, "
         "information the other models do not get.", "",
         "Limits to state in the paper (added after review): (1) R2 uses the test-sample mean as reference and "
         "is dominated by differences BETWEEN countries (about 97% of the outcome variance); the models do not "
         "track year-to-year change within a country. (2) FIES values are 3-year averages, so the last training "
         "label (2020) and the first test label (2021) share two survey years, which flatters the test scores "
         "slightly; gap2020 only partly removes this. (3) Missing predictors in test rows are filled with the "
         "training median, and a predictor missing in over half the test rows was dropped. (4) The bootstrap "
         "intervals resample test countries and do not include the uncertainty of refitting the models. "
         "(5) Stability selection resamples countries at full size, not the half-size subsamples of the original "
         "method, so the threshold has no formal error-control meaning; signs of correlated variables "
         "(governance, life expectancy, water and sanitation) are not individually interpretable. "
         "(6) Headline predictions are not limited to 0-100; the clipped rows are post-hoc.", ""]
    for r in results:
        d = r["d"]
        L += [f"## Run: {r['name']}", "",
              f"Outcome `{r['outcome']}`{' modelled as log(1+y), predictions converted back to %' if r['log_outcome'] else ''}. "
              f"Training rows {len(d['y_tr'])} ({len(set(d['g_tr']))} countries, years "
              f"{d['yr_tr'].min()}-{d['yr_tr'].max()}); test rows {len(d['y_te'])} "
              f"({len(set(d['g_te']))} countries, years {d['yr_te'].min()}-{d['yr_te'].max()}). "
              f"{len(d['predictors'])} predictors.", "",
              f"Tuning (expanding window by year): alpha = {r['a_min']:.4g}, l1_ratio = {r['l1']} "
              f"(1 = lasso). One-standard-error alpha = {r['a_1se']:.4g}. "
              f"{'**The chosen alpha is at the upper edge of the grid: widen EN_ALPHAS.** ' if r['edge'] == 'upper' else ''}"
              f"{'The chosen alpha is the smallest in the grid: cross-validation found almost no shrinkage useful. ' if r['edge'] == 'lower' else ''}"
              f"Lasso alpha = {r['lasso_alpha']:.4g}; ridge alpha = {r['ridge_alpha']:.4g}"
              f"{' (upper edge of its grid: widen RIDGE_ALPHAS)' if r['ridge_edge'] == 'upper' else ''}"
              f"{' (the smallest in its grid: ridge chose essentially no shrinkage, so it is close to OLS)' if r['ridge_edge'] == 'lower' else ''}.", "",
              f"CV mean squared error of the chosen elastic net: expanding window {r['expanding_mse']:.3f}; "
              f"grouped by country ({r['grouped_k']} folds) {r['grouped_mse']:.3f}"
              f"{' (on the log scale)' if r['log_outcome'] else ''}. The first asks how well later years are "
              "predicted from earlier ones, the second how well an unseen country is predicted.", "",
              "### Test years (rows where last year's value exists, so every model is scored on the same rows)", ""]
        n_all = int(r["perf"].query("sample=='all' and model=='elastic_net'")["n_rows"].iloc[0])
        n_com = int(r["perf"].query("sample=='common' and model=='elastic_net'")["n_rows"].iloc[0])
        L += fmt_perf(r["perf"]) + ["", f"Scored on {n_com} of {n_all} test rows (the rest have no observed value "
                                    "for the year before). Scores on all test rows, without persistence, are in "
                                    "performance.csv (sample = all).", ""]
        sens = r["perf"][r["perf"]["sample"].isin(["common_clipped_0_100", "common_without_worst_row"])]
        if len(sens):
            note = sens["note"].replace("", np.nan).dropna()
            L += ["Post-hoc sensitivity (added after the test years were seen; point estimates only, no intervals):", "",
                  "| sample | " + " | ".join(sens["model"].unique()) + " |",
                  "|---|" + "---|" * sens["model"].nunique()]
            for smp, grp in sens.groupby("sample", sort=False):
                grp = grp.set_index("model")
                L.append(f"| {smp} | " + " | ".join(f"{grp.loc[m, 'rmse']:.2f}" for m in sens['model'].unique()) + " |")
            L += ["", "Values are RMSE. " + (f"{note.iloc[0]}." if len(note) else ""), ""]
        L += ["RMSE of the elastic net minus each benchmark (negative = elastic net better), 95% country-bootstrap interval:", "",
              "| comparison | difference | 95% CI | share of draws where elastic net better |", "|---|---|---|---|"]
        for _, x in r["diffs"].iterrows():
            if x["identical_predictions"]:
                L.append(f"| {x['comparison']} | identical predictions (CV chose the same model) | - | - |")
            else:
                L.append(f"| {x['comparison']} | {x['rmse_difference']:+.2f} | [{x['ci_low']:+.2f}, {x['ci_high']:+.2f}] | "
                         f"{x['share_of_draws_elastic_net_better']:.2f} |")
        L.append("")
        sel = r["coef"][r["coef"]["selected"]]
        L += [f"Elastic net keeps {len(sel)} of {len(d['predictors'])} predictors at the chosen alpha.", ""]
        if "stability" in r:
            st = r["stability"]
            stable = st[st["selection_frequency"] >= STABILITY_THRESHOLD]
            L += [f"### Stability selection ({30 if QUICK else N_STABILITY} resamples of training countries)", "",
                  f"Refits at the one-standard-error penalty (alpha = {r['a_1se']:.4g}). When that penalty is weak it "
                  "selects almost every predictor and says little; the LASSO columns (lasso at its own one-SE "
                  "penalty) are the more selective view. The CV-minimum penalty is tuned for prediction and lets "
                  "weak variables in, so its frequencies are shown beside, for comparison only.", "",
                  f"Selected in at least {STABILITY_THRESHOLD:.0%} of resamples at the one-SE penalty: "
                  f"{len(stable)} predictors. A sign that flips between resamples (share positive far from "
                  "0 or 1) means the direction is not established even if the variable is selected.", "",
                  "| predictor | family | frequency (one-SE) | share positive when selected | frequency (CV minimum) | coefficient per SD (CV minimum fit) | LASSO frequency (its one-SE) | LASSO share positive |",
                  "|---|---|---|---|---|---|---|---|"]
            cps = r["coef"].set_index("predictor")["coef_per_sd"]
            for _, x in st.iterrows():
                L.append(f"| {x['predictor']} | {x['family']} | {x['selection_frequency']:.2f} | "
                         f"{x['share_positive_when_selected']:.2f} | {x['selection_frequency_at_cv_minimum']:.2f} | "
                         f"{cps[x['predictor']]:+.3f} | {x['selection_frequency_lasso_1se']:.2f} | "
                         f"{x['share_positive_lasso_1se']:.2f} |")
            stable_l = st[st["selection_frequency_lasso_1se"] >= STABILITY_THRESHOLD]
            L += ["", f"Lasso at its own one-SE penalty (alpha = {r['lasso_a_1se']:.4g}; added after the first "
                  f"runs, because the elastic net chosen by CV kept nearly everything): {len(stable_l)} predictors "
                  f"selected in at least {STABILITY_THRESHOLD:.0%} of resamples.", ""]
            L += ["By family (at least one member selected, elastic net one-SE):", "",
                  "| family | predictors | frequency |", "|---|---|---|"]
            for _, x in r["family_stability"].iterrows():
                L.append(f"| {x['family']} | {x['n_predictors']} | {x['any_member_selected_frequency']:.2f} |")
            g = r["diag"]
            L += ["", f"OLS benchmark checks (training rows): Breusch-Pagan LM {g['breusch_pagan_lm']:.1f}, "
                  f"p = {g['breusch_pagan_p']:.3g}; range of binned mean residuals = "
                  f"{g['binned_residual_range_in_sd']:.2f} residual SDs (see ols_residuals.png for curvature).", ""]
        if d["dropped"]:
            L += ["Predictors not used:", ""] + [f"- `{k}`: {v}" for k, v in d["dropped"].items()] + [""]
    if var_dec is not None and len(var_dec):
        L += ["## Where the variation lives (chapter 06)", "",
              "Share of each variable's variance that is within countries over time vs between countries "
              "(all rows of the main run, 2015-2023).", "",
              "| variable | within | between |", "|---|---|---|"]
        for _, x in var_dec.sort_values("within_country_share").iterrows():
            L.append(f"| {x['variable']} | {x['within_country_share']:.2f} | {x['between_country_share']:.2f} |")
        L.append("")
    L += ["## Settings", "", "```", json.dumps(settings(), indent=2), "```", ""]
    (OUTDIR / "summary.md").write_text("\n".join(L), encoding="utf-8")


def settings() -> dict:
    return {"seed": SEED, "train_years": TRAIN_YEARS, "test_years": TEST_YEARS,
            "validation_years": VALIDATION_YEARS, "never_predictors": sorted(NEVER_PREDICTORS),
            "not_used": NOT_USED, "transforms": TRANSFORMS, "max_missing_train": MAX_MISSING_TRAIN,
            "max_missing_test": MAX_MISSING_TEST,
            "elastic_net_alphas": [round(float(a), 6) for a in EN_ALPHAS], "l1_ratios": L1_RATIOS,
            "ridge_alphas": [round(float(a), 6) for a in RIDGE_ALPHAS],
            "stability_resamples": 30 if QUICK else N_STABILITY, "stability_threshold": STABILITY_THRESHOLD,
            "test_bootstrap_draws": 200 if QUICK else N_BOOT_TEST, "leak_correlation": LEAK_CORRELATION,
            "quick": QUICK,
            "revisions": [
                "run 1 (29 predictors, no FAOSTAT items) scored; main elastic net RMSE 11.21, R2 0.782",
                "run 2: FAOSTAT food-security items added (data download had failed in run 1); 38 predictors; "
                "main elastic net RMSE 10.38, R2 0.813",
                "run 3 (this one): UCDP conflict death rate (log scale) added because the "
                "literature and WFP name conflict as a leading driver; lasso-based stability selection added "
                "because the CV-chosen elastic net kept nearly all predictors; clipped and without-worst-row "
                "sensitivity rows (clipped to 0-100, without the worst row) added to every run",
                "None of these changes was chosen by comparing test scores, but the test years had been seen"]}


def main_run() -> int:
    t0 = time.time()
    if not PANEL.exists():
        raise SystemExit(f"{PANEL} not found. Run `python get_data.py` first.")
    panel = pd.read_csv(PANEL)
    panel["year"] = panel["year"].astype(int)
    dup = panel.duplicated(["iso3", "year"])
    if dup.any():
        raise SystemExit(f"panel.csv has {int(dup.sum())} duplicated country-years (e.g. "
                         f"{panel.loc[dup, ['iso3', 'year']].head(3).values.tolist()}). Fix get_data.py first.")
    if OUTDIR.exists():
        shutil.rmtree(OUTDIR)
    OUTDIR.mkdir(parents=True)
    log(f"Panel: {len(panel):,} rows, {panel['iso3'].nunique()} countries, years "
        f"{panel['year'].min()}-{panel['year'].max()}.")
    results = [
        run("main", panel, MAIN, TRAIN_YEARS, TEST_YEARS, VALIDATION_YEARS),
    ]
    if SEVERE in panel.columns and panel[SEVERE].notna().sum() > 50:
        results.append(run("severe", panel, SEVERE, TRAIN_YEARS, TEST_YEARS, VALIDATION_YEARS))
    else:
        log("\n(fies_severe not available: severe run skipped)")
    gap_train = [y for y in TRAIN_YEARS if y != 2020]
    results.append(run("gap2020", panel, MAIN, gap_train, TEST_YEARS, [v for v in VALIDATION_YEARS if v != 2020],
                       full=False))
    results.append(run("log_outcome", panel, MAIN, TRAIN_YEARS, TEST_YEARS, VALIDATION_YEARS,
                       log_outcome=True, full=False))
    d = results[0]["d"]
    var_dec = variance_decomposition(d["df"], [MAIN] + d["predictors"], OUTDIR)
    write_summary(results, var_dec)
    (OUTDIR / "settings.json").write_text(json.dumps(settings(), indent=2), encoding="utf-8")
    log(f"\nDone in {time.time() - t0:.0f} s. Read {OUTDIR / 'summary.md'} first.")
    return 0


# ------------------------------------------------------------------------------------------
# Self-test on a made-up panel (offline)
# ------------------------------------------------------------------------------------------
def synthetic_panel(seed: int = 1, n_countries: int = 120) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A fake panel with the same columns as get_data.py writes. Food insecurity is built from
    three predictors only (log GDP, unemployment, temperature anomaly) plus noise; the rest is noise."""
    rng = np.random.default_rng(seed)
    years = np.arange(2015, 2024)
    iso = [f"C{i:03d}" for i in range(n_countries)]
    rows = []
    base = {c: rng.normal(size=4) for c in iso}
    for c in iso:
        b = base[c]
        for t in years:
            k = t - 2015
            lgdp = 9 + 1.1 * b[0] + 0.02 * k + rng.normal(0, 0.03)
            unemp = np.clip(7 + 3 * b[1] + rng.normal(0, 0.8), 0.5, 40)
            temp = 0.8 + 0.3 * b[2] + 0.04 * k + rng.normal(0, 0.15)
            y = 35 - 12 * (lgdp - 9) + 1.2 * (unemp - 7) + 10 * (temp - 0.8) + 4 * b[3] + rng.normal(0, 2)
            y = float(np.clip(y, 1, 90))
            r = {"iso3": c, "year": int(t), "fies_mod_sev": y,
                 "fies_severe": float(np.clip(0.35 * y + rng.normal(0, 1.5), 0.5, 60)),
                 "pou": float(np.clip(0.6 * y + rng.normal(0, 3), 2.5, 70)),
                 "fies_mod_sev_wdi": y, "fies_severe_wdi": np.nan,
                 "gdp_pc_ppp": float(np.exp(lgdp)), "unemployment": unemp, "temp_anomaly_c": temp,
                 "inflation": float(rng.lognormal(1.5, 0.8) if rng.random() > 0.02 else 5000.0),
                 "ghg_total_mt": float(np.exp(rng.normal(3, 2))),
                 "battle_deaths": float(rng.integers(30, 3000)) if rng.random() < 0.1 else np.nan,
                 "conflict_death_rate": float(rng.exponential(5)) if b[3] > 1.2 else 0.0,
                 "literacy_adult": float(rng.uniform(40, 99)) if rng.random() < 0.2 else np.nan}
            for j in range(12):
                r[f"noise_{j:02d}"] = float(rng.normal() + 0.5 * b[j % 4]) if rng.random() > 0.1 else np.nan
            r["wgi_a"], r["wgi_b"] = rng.normal(), rng.normal()
            r["wgi_composite"] = (r["wgi_a"] + r["wgi_b"]) / 2
            rows.append(r)
    panel = pd.DataFrame(rows)
    fam = {"gdp_pc_ppp": "macro", "unemployment": "macro", "inflation": "macro", "temp_anomaly_c": "climate",
           "ghg_total_mt": "climate", "literacy_adult": "social", "wgi_a": "governance", "wgi_b": "governance",
           "wgi_composite": "governance", "battle_deaths": "conflict", "conflict_death_rate": "conflict"}
    fam.update({f"noise_{j:02d}": ("trade/prices" if j < 6 else "health/infrastructure") for j in range(12)})
    variables = pd.DataFrame({"column": list(fam), "source": "synthetic", "code_or_item": "-",
                              "family": list(fam.values()), "articles": "-"})
    return panel, variables


def selftest() -> int:
    global PANEL, VARIABLES, OUTDIR, QUICK
    QUICK = True
    tmp = Path(tempfile.mkdtemp(prefix="run_model_selftest_"))
    try:
        PANEL = tmp / "panel.csv"
        VARIABLES = tmp / "variables.csv"
        OUTDIR = tmp / "model"
        panel, variables = synthetic_panel()
        panel.to_csv(PANEL, index=False)
        variables.to_csv(VARIABLES, index=False)

        # 1. the folds never look forward
        f = expanding_folds(np.array([2015, 2016, 2017, 2018, 2019, 2020] * 3), VALIDATION_YEARS)
        assert all(np.array([2015, 2016, 2017, 2018, 2019, 2020] * 3)[tr].max() < v
                   for (tr, _), v in zip(f, VALIDATION_YEARS))

        # 2. outcome copies never become predictors, and a disguised copy is caught
        d = prepare(panel, MAIN, TRAIN_YEARS, TEST_YEARS)
        assert not set(d["predictors"]) & NEVER_PREDICTORS
        assert "wgi_composite" not in d["predictors"] and "battle_deaths" not in d["predictors"]
        assert "literacy_adult" in d["dropped"]        # 80% missing
        ends = panel.assign(old_series=np.where(panel["year"] <= 2020, 1.0 + panel["year"] % 3, np.nan))
        assert "old_series" in prepare(ends, MAIN, TRAIN_YEARS, TEST_YEARS)["dropped"]
        leaky = panel.assign(mystery=panel[MAIN] * 1.01 + 0.1)
        try:
            prepare(leaky, MAIN, TRAIN_YEARS, TEST_YEARS)
            raise AssertionError("the leak check did not fire")
        except LeakError:
            pass

        # 3. persistence uses exactly the year before
        p = persistence(panel, MAIN, np.array(["C000"]), np.array([2021]))
        want = panel.query("iso3=='C000' and year==2020")[MAIN].iloc[0]
        assert np.isclose(p[0], want)

        # 4. the whole pipeline, end to end
        main_run()
        r = (OUTDIR / "summary.md").read_text(encoding="utf-8")
        st = pd.read_csv(OUTDIR / "main" / "stability.csv").set_index("predictor")["selection_frequency"]
        for real in ("gdp_pc_ppp", "unemployment", "temp_anomaly_c"):
            assert st[real] >= 0.9, f"planted predictor {real} not stably selected ({st[real]:.2f})"
        perf = pd.read_csv(OUTDIR / "main" / "performance.csv").query("sample=='common'").set_index("model")
        assert perf.loc["elastic_net", "rmse"] < perf.loc["training_mean", "rmse"]
        for fname in ("cv_curve.png", "coefficient_path.png", "stability.png", "ols_residuals.png",
                      "test_predictions.png", "coefficients.csv", "tuning_grid.csv", "rmse_differences.csv",
                      "stability_at_cv_minimum.csv"):
            assert (OUTDIR / "main" / fname).exists(), fname
        assert "## Run: gap2020" in r and "## Run: log_outcome" in r
        assert "conflict_death_rate" in d["predictors"] and TRANSFORMS["conflict_death_rate"] == "signed_log1p"
        assert (OUTDIR / "main" / "stability_lasso_1se.csv").exists() and "LASSO frequency" in r
        stl = pd.read_csv(OUTDIR / "main" / "stability_lasso_1se.csv").set_index("predictor")["selection_frequency"]
        for real in ("gdp_pc_ppp", "unemployment", "temp_anomaly_c"):
            assert stl[real] >= 0.9, f"lasso stability: planted predictor {real} at {stl[real]:.2f}"
        assert (stl >= STABILITY_THRESHOLD).sum() < len(stl), "lasso shortlist should not contain everything"
        sm = pd.read_csv(OUTDIR / "main" / "performance.csv")
        assert {"common_clipped_0_100", "common_without_worst_row"} <= set(sm["sample"])
        assert sm.query("sample=='common_without_worst_row' and model=='elastic_net'")["n_rows"].iloc[0] == \
            sm.query("sample=='common' and model=='elastic_net'")["n_rows"].iloc[0] - 1
        # 5. the test years cannot be scored twice in one run
        try:
            score_test("main", {"elastic_net": np.zeros(2), "persistence": np.zeros(2)},
                       np.zeros(2), np.array(["a", "b"]), OUTDIR)
            raise AssertionError("second scoring of the test years was not blocked")
        except LeakError:
            pass
        log("\nSELFTEST PASSED: folds look only backwards, outcome copies are excluded, a disguised "
            "copy is caught, persistence uses t-1, the planted predictors are recovered, the elastic "
            "net beats the training mean, all outputs are written, and the test years are scored once.")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    global QUICK
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--quick", action="store_true", help="fewer bootstrap draws, for a fast check")
    ap.add_argument("--selftest", action="store_true", help="offline test on a made-up panel")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    QUICK = a.quick
    return main_run()


if __name__ == "__main__":
    sys.exit(main())
