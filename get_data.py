"""get_data.py - one command to build the country-year panel for the paper.

    python get_data.py              # download (first run), cache, merge, report
    python get_data.py --refresh    # ignore the cache and download everything again
    python get_data.py --selftest   # check the parsing code offline (no internet)

What it builds
--------------
data/processed/panel.csv         one row per country-year (ISO3 + year), FIES outcomes
                                 and every predictor that could be downloaded
results/tables/data_report.md    what was found, what is missing, coverage per variable
results/tables/variables.csv     each column -> source, indicator code, family, and the
                                 article(s) among the six core ones that use it

Where the data come from (all public, all named in the six core articles)
-------------------------------------------------------------------------
FAOSTAT "Suite of Food Security Indicators" (FS)   FIES outcomes + most of the 30
                                                   features of Ayalew et al. (2026), Table 1
World Bank WDI                                     income, unemployment, water, ... (Ayalew; SRCJ; Smith & Haddad; Aziz)
World Bank WGI                                     governance (Smith & Haddad used ICRG, a paid source;
                                                   Aziz used WGI; WGI is the free substitute)
Our World in Data (ERA5 reanalysis)                temperature anomaly (Dasgupta & Robinson used ERA5-Land)
Our World in Data / UCDP                           conflict death rate (added after the first model runs)
UNDP Human Development Report                      HDI (Dasgupta & Robinson used the subnational SHDI)

Honest limits (also written in the report)
------------------------------------------
* FIES values are 3-year averages. The year given is the MIDDLE year (2014-2016 -> 2015).
  Neighbouring years therefore share survey data; they are not independent observations.
* Nothing here was tested against the live servers while writing this file. The first run
  on your computer is the real test; data_report.md lists every download that failed.
* Not included: drought (SPI-6, Dasgupta & Robinson), malaria from the Malaria Atlas Project
  (Ayalew), ICRG governance (paid), GFSI scores (Al-Ansari; Economist Impact, not an open API).
"""

from __future__ import annotations

import argparse
import io
import re
import sys
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
RAW = HERE / "data" / "raw"
OUT = HERE / "data" / "processed"
REP = HERE / "results" / "tables"

YEAR_START, YEAR_END = 2015, 2023      # FIES 3-year averages start with 2014-2016 (= 2015)
FETCH_START = 2010                     # a few earlier years so lags are possible later
UA = {"User-Agent": "Mozilla/5.0 (course research script, HEC Montreal)"}
REFRESH = False

# --------------------------------------------------------------------------------------
# Variable registry. Article tags: SH = Smith & Haddad 2015, SRCJ = Smith, Rabbitt &
# Coleman-Jensen 2017, AY = Ayalew et al. 2026, DR = Dasgupta & Robinson 2022,
# AZ = Aziz et al. 2021, AA = Al-Ansari et al. 2025. "none" = not in the six articles.
# --------------------------------------------------------------------------------------

# FAOSTAT FS items, matched by the START of the item name (the suffix, e.g. the base year of
# a variability index, changes between releases). column -> (name stem, family, articles)
FS_ITEMS = {
    "fies_severe": ("Prevalence of severe food insecurity in the total population (percent)",
                    "outcome", "SRCJ, DR, AY"),
    "fies_mod_sev": ("Prevalence of moderate or severe food insecurity in the total population (percent)",
                     "outcome", "SRCJ, DR"),
    "pou": ("Prevalence of undernourishment (percent)", "outcome (NOT a predictor)", "AZ, AA"),
    "cereal_import_dependency": ("Cereal import dependency ratio", "trade", "AY"),
    "food_imports_share_exports": ("Value of food imports in total merchandise exports", "trade", "AY (Trade_balance)"),
    "irrigated_share_arable": ("Percent of arable land equipped for irrigation", "agriculture", "AY"),
    "food_production_variability": ("Per capita food production variability", "agriculture", "AY"),
    "food_supply_variability": ("Per capita food supply variability", "agriculture", "AY"),
    "caloric_losses": ("Incidence of caloric losses at retail distribution level", "agriculture", "AY"),
    "dietary_energy_adequacy": ("Average dietary energy supply adequacy", "agriculture", "AY, SH (energy supply)"),
    "protein_supply": ("Average protein supply", "agriculture", "AY"),
    "fat_supply": ("Average fat supply", "agriculture", "AY"),
    "staple_energy_share": ("Share of dietary energy supply derived from cereals, roots and tubers",
                            "agriculture", "SH (inverse of non-staple share)"),
    "food_price_volatility": ("Domestic food price volatility index", "trade/prices", "AZ (food prices)"),
}

# WDI indicator code -> (column, family, articles)
WDI = {
    "NY.GDP.PCAP.PP.KD": ("gdp_pc_ppp", "macro", "SRCJ, SH, AY, AZ"),
    "FP.CPI.TOTL.ZG": ("inflation", "macro", "AY"),
    "SL.UEM.TOTL.ZS": ("unemployment", "macro", "AY, SRCJ"),
    "BX.KLT.DINV.WD.GD.ZS": ("fdi_inflow_pct_gdp", "macro", "AY"),
    "SI.POV.DDAY": ("poverty_headcount", "macro", "AA (poverty line indicator); sparse"),
    "AG.PRD.FOOD.XD": ("food_production_index", "agriculture", "AZ"),
    "EN.GHG.CO2.PC.CE.AR5": ("co2_per_capita", "climate", "AY"),   # EDGAR; replaces EN.ATM.CO2E.PC (ends 2020)
    "EN.GHG.ALL.MT.CE.AR5": ("ghg_total_mt", "climate", "AY"),
    "SE.ADT.LITR.ZS": ("literacy_adult", "social", "AY"),
    "SE.SEC.ENRR.FE": ("secondary_enrol_female", "social", "SH"),
    "SP.DYN.LE00.FE.IN": ("life_exp_female", "social", "SH (ratio built below)"),
    "SP.DYN.LE00.MA.IN": ("life_exp_male", "social", "SH (ratio built below)"),
    "SP.URB.TOTL.IN.ZS": ("urban_pop_pct", "demographic", "SRCJ, SH"),
    "SP.POP.GROW": ("pop_growth", "demographic", "AY"),
    "SP.POP.0014.TO.ZS": ("pop_0_14_pct", "demographic", "SH"),
    "SH.H2O.SMDW.ZS": ("water_safely_managed", "health/infrastructure", "AY"),
    "SH.H2O.BASW.ZS": ("water_basic", "health/infrastructure", "SH (safe water access)"),
    "SH.STA.SMSS.ZS": ("sanitation_safely_managed", "health/infrastructure", "AY"),
    "SH.STA.BASS.ZS": ("sanitation_basic", "health/infrastructure", "SH"),
    "EG.ELC.ACCS.ZS": ("electricity_access", "health/infrastructure", "AY"),
    "SH.MLR.INCD.P3": ("malaria_incidence", "health/infrastructure", "AY (they used Malaria Atlas Project)"),
    "VC.BTL.DETH": ("battle_deaths", "conflict", "none (UCDP via WDI; not in the six articles)"),
    # cross-check of the FAO series through the World Bank
    "SN.ITK.MSFI.ZS": ("fies_mod_sev_wdi", "outcome cross-check", "same series as FAOSTAT"),
    "SN.ITK.SVFI.ZS": ("fies_severe_wdi", "outcome cross-check", "same series as FAOSTAT"),
}

# If a WDI code returns nothing, try this older code instead (series renamed by the World Bank).
WDI_FALLBACK = {"EN.GHG.CO2.PC.CE.AR5": "EN.ATM.CO2E.PC"}

# WGI codes (World Bank API source 3). Estimate scale about -2.5 (weak) to +2.5 (strong).
WGI = {
    "PV.EST": ("wgi_political_stability", "governance", "AY, SH"),
    "GE.EST": ("wgi_gov_effectiveness", "governance", "SH, AZ"),
    "RL.EST": ("wgi_rule_of_law", "governance", "SH, AZ"),
    "CC.EST": ("wgi_corruption_control", "governance", "SH, AZ"),
    "VA.EST": ("wgi_voice_accountability", "governance", "SH, AZ"),
    "RQ.EST": ("wgi_regulatory_quality", "governance", "SH (merged with effectiveness), AZ"),
}

OWID_URLS = {
    "temp_anomaly_c": ("https://ourworldindata.org/grapher/annual-temperature-anomalies.csv"
                       "?v=1&csvType=full&useColumnShortNames=false",
                       "climate", "DR (they used ERA5-Land vs 1981-2010; OWID uses ERA5 vs 1991-2020)"),
    "temp_mean_c": ("https://ourworldindata.org/grapher/average-annual-surface-temperature.csv"
                    "?v=1&csvType=full&useColumnShortNames=false",
                    "climate", "DR (annual mean temperature)"),
    # Direct conflict measure. None of the six articles uses one (AY and SH use the WGI political-stability
    # index). Added after the first two model runs, because the literature (and WFP) names conflict as a
    # leading driver of food insecurity; the addition is disclosed in the paper.
    "conflict_death_rate": ("https://ourworldindata.org/grapher/death-rate-in-armed-conflicts.csv"
                            "?v=1&csvType=full&useColumnShortNames=false",
                            "conflict", "none (UCDP deaths per 100,000, where they occurred; via OWID)"),
}
UCDP_YEARS = (1989, 2025)              # years the UCDP series covers; absent country-years inside it = 0
CONFLICT_CHECK = ("AFG", "SYR", "YEM")  # must show positive values 2015-2023, or the zero-fill is not trusted

FS_URL = "https://bulks-faostat.fao.org/production/Food_Security_Data_E_All_Data_(Normalized).zip"
UNDP_URL = ("https://hdr.undp.org/sites/default/files/2025_HDR/"
            "HDR25_Composite_indices_complete_time_series.csv")
WB = "https://api.worldbank.org/v2"


# --------------------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------------------
def log(msg: str) -> None:
    print(msg, flush=True)


def http_get(url: str, params: dict | None = None, tries: int = 3) -> requests.Response:
    last = None
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=300)
            r.raise_for_status()
            return r
        except Exception as e:  # noqa: BLE001 - we retry and then re-raise
            last = e
            time.sleep(2 * (k + 1))
    raise RuntimeError(f"download failed after {tries} tries: {url} ({last})")


def record_download(name: str, url: str) -> None:
    """Append file, URL and UTC download time to data/raw/download_log.csv (provenance)."""
    path = RAW / "download_log.csv"
    new = not path.exists()
    with path.open("a", encoding="utf-8") as fh:
        if new:
            fh.write("file,url,downloaded_utc\n")
        fh.write(f"{name},\"{url}\",{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")


def cached_bytes(url: str, name: str) -> bytes:
    path = RAW / name
    if path.exists() and not REFRESH:
        return path.read_bytes()
    log(f"  downloading {name} ...")
    content = http_get(url).content
    path.write_bytes(content)
    record_download(name, url)
    return content


# --------------------------------------------------------------------------------------
# World Bank API (WDI and WGI)
# --------------------------------------------------------------------------------------
def wb_country_set() -> set[str]:
    """ISO3 codes of real countries (aggregates such as 'WLD' or 'SSF' are excluded)."""
    path = RAW / "wb_countries.csv"
    if path.exists() and not REFRESH:
        return set(pd.read_csv(path)["iso3"])
    rows, page = [], 1
    while True:
        data = http_get(f"{WB}/country", {"format": "json", "per_page": 400, "page": page}).json()
        meta, recs = data[0], data[1]
        rows += [(r["id"], r["name"]) for r in recs
                 if r.get("region", {}).get("value", "").strip() != "Aggregates"]
        if page >= meta["pages"]:
            break
        page += 1
    df = pd.DataFrame(rows, columns=["iso3", "name"])
    df.to_csv(path, index=False)
    return set(df["iso3"])


def parse_wb(data: list) -> tuple[pd.DataFrame, int]:
    """One API page -> (rows iso3/year/value, number of pages). Raises if the API sent an error."""
    if (not isinstance(data, list) or len(data) < 2 or data[1] is None):
        msg = data[0].get("message") if data and isinstance(data[0], dict) else data
        raise ValueError(f"API returned no data: {msg}")
    meta, recs = data[0], data[1]
    df = pd.DataFrame([(r.get("countryiso3code"), int(r["date"]), r["value"]) for r in recs],
                      columns=["iso3", "year", "value"])
    return df, int(meta.get("pages", 1))


def wb_indicator(code: str, source: int | None = None) -> pd.DataFrame:
    tag = f"_s{source}" if source else ""
    path = RAW / f"wb_{code}{tag}.csv"
    if path.exists() and not REFRESH:
        return pd.read_csv(path)
    frames, page = [], 1
    while True:
        params = {"format": "json", "per_page": 20000, "page": page,
                  "date": f"{FETCH_START}:{YEAR_END}"}
        if source:
            params["source"] = source
        df, pages = parse_wb(http_get(f"{WB}/country/all/indicator/{code}", params).json())
        frames.append(df)
        if page >= pages:
            break
        page += 1
    df = pd.concat(frames, ignore_index=True)
    df.to_csv(path, index=False)
    record_download(path.name, f"{WB}/country/all/indicator/{code}" + (f"?source={source}" if source else ""))
    return df


def to_wide_col(df: pd.DataFrame, col: str, countries: set[str] | None = None) -> pd.DataFrame:
    out = df.dropna(subset=["iso3"]).copy()
    out = out[out["iso3"].str.len() == 3]
    if countries is not None:
        out = out[out["iso3"].isin(countries)]
    out["value"] = pd.to_numeric(out["value"], errors="coerce")
    out = out.dropna(subset=["value"]).groupby(["iso3", "year"], as_index=False)["value"].mean()
    return out.rename(columns={"value": col})


# --------------------------------------------------------------------------------------
# FAOSTAT Suite of Food Security Indicators
# --------------------------------------------------------------------------------------
def fs_year(year_code, year_label) -> int | None:
    """3-year averages come as 20152017 (or '2015-2017'); we use the middle year."""
    s = str(year_code).strip()
    if re.fullmatch(r"\d{8}", s):
        a, b = int(s[:4]), int(s[4:])
        return (a + b) // 2 if b - a == 2 else b
    if re.fullmatch(r"\d{4}", s):
        return int(s)
    m = re.fullmatch(r"(\d{4})\s*-\s*(\d{4})", str(year_label).strip())
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return (a + b) // 2 if b - a == 2 else b
    return None


def coco_code_table() -> pd.DataFrame:
    """Read country_converter's own code table directly (its converter fails on recent pandas because the
    ISO2 code of Namibia, 'NA', is read as a missing value). keep_default_na=False keeps 'NA' as text."""
    import importlib.util
    spec = importlib.util.find_spec("country_converter")
    if spec is None or not spec.submodule_search_locations:
        raise RuntimeError("install country_converter (pip install country_converter): its code table maps "
                           "FAOSTAT countries to ISO3")
    path = Path(list(spec.submodule_search_locations)[0]) / "country_data.tsv"
    tab = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False)
    return tab


def fao_to_iso3(df: pd.DataFrame, notes: list[str] | None = None) -> pd.Series:
    """FAOSTAT area -> ISO3. Route 1: the UN M49 code (equal to the ISO numeric code for countries; the file
    writes it like '004). Route 2, for areas route 1 does not match: the FAO area code. Areas matched by
    neither (regions, former states) are dropped, and the number of countries matched is written to the notes."""
    tab = coco_code_table()
    need = {"ISO3", "ISOnumeric", "FAOcode"}
    if not need.issubset(tab.columns):
        raise ValueError(f"unexpected country_converter table columns: {list(tab.columns)}")

    def num(x):
        x = str(x).strip().lstrip("'")
        return int(x) if x.isdigit() else None

    ok = tab["ISO3"].str.fullmatch(r"[A-Z]{3}")
    by_iso = {num(n): i for n, i in zip(tab.loc[ok, "ISOnumeric"], tab.loc[ok, "ISO3"]) if num(n) is not None}
    by_fao = {num(n): i for n, i in zip(tab.loc[ok, "FAOcode"], tab.loc[ok, "ISO3"]) if num(n) is not None}
    out = pd.Series([None] * len(df), index=df.index, dtype=object)
    if "Area Code (M49)" in df.columns:
        out = df["Area Code (M49)"].map(lambda v: by_iso.get(num(v)))
    out = out.where(out.notna(), df["Area Code"].map(lambda v: by_fao.get(num(v))))
    if notes is not None:
        notes.append(f"FAOSTAT: areas mapped to ISO3 by M49 code, then FAO code: {out.dropna().nunique()} "
                     "distinct countries.")
    if out.dropna().nunique() < 100:
        raise ValueError(f"only {out.dropna().nunique()} FAOSTAT areas matched an ISO3 code; expected ~180+")
    return out


def fs_extract(fs: pd.DataFrame, notes: list[str]) -> dict[str, pd.DataFrame]:
    needed = {"Area Code", "Item", "Element", "Year Code", "Value"}
    if not needed.issubset(fs.columns):
        raise ValueError(f"unexpected FAOSTAT columns: {list(fs.columns)}")
    fs = fs[fs["Element"].astype(str).str.strip().str.lower() == "value"].copy()
    fs["iso3"] = fao_to_iso3(fs, notes)
    unmatched = fs.loc[fs["iso3"].isna(), "Area"].nunique() if "Area" in fs.columns else 0
    notes.append(f"FAOSTAT: {unmatched} non-country areas (regions, former states, ...) were not matched to "
                 f"an ISO3 code and are dropped.")
    fs = fs.dropna(subset=["iso3"])
    fs["year"] = [fs_year(c, y) for c, y in zip(fs["Year Code"],
                                                fs["Year"] if "Year" in fs.columns else fs["Year Code"])]
    fs = fs.dropna(subset=["year"])
    fs["year"] = fs["year"].astype(int)
    items = pd.Series(fs["Item"].unique())
    out = {}
    for col, (stem, _fam, _art) in FS_ITEMS.items():
        hits = sorted(items[items.str.lower().str.startswith(stem.lower())])
        if not hits:
            notes.append(f"MISSING in FAOSTAT FS: no item starts with '{stem}' (column {col}).")
            continue
        if len(hits) > 1:
            notes.append(f"{col}: {len(hits)} FAOSTAT items match '{stem}'; used '{hits[-1]}'. Others: {hits[:-1]}")
        sub = fs[fs["Item"] == hits[-1]][["iso3", "year", "Value"]].rename(columns={"Value": "value"})
        out[col] = to_wide_col(sub, col)
        notes.append(f"{col}: FAOSTAT item '{hits[-1]}'")
    return out


# --------------------------------------------------------------------------------------
# Our World in Data (temperature) and UNDP (HDI)
# --------------------------------------------------------------------------------------
def parse_owid(text: str, col: str, countries: set[str]) -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(text))
    if not {"Code", "Year"}.issubset(df.columns):
        raise ValueError(f"unexpected OWID columns: {list(df.columns)}")
    # The value is the LAST column that holds numbers. (OWID sometimes adds a text column after it, e.g.
    # "World region according to OWID"; taking the last column blindly then reads text and keeps no rows.)
    val = None
    for c in reversed([c for c in df.columns if c not in ("Entity", "Code", "Year")]):
        if pd.to_numeric(df[c], errors="coerce").notna().any():
            val = c
            break
    if val is None:
        raise ValueError(f"no numeric value column in the OWID file (columns: {list(df.columns)})")
    sub = pd.DataFrame({"iso3": df["Code"], "year": df["Year"], "value": pd.to_numeric(df[val], errors="coerce")})
    return to_wide_col(sub, col, countries)


def parse_undp_hdi(text: str, countries: set[str]) -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(text), encoding_errors="replace")
    cols = [c for c in df.columns if re.fullmatch(r"hdi_\d{4}", str(c))]
    if "iso3" not in df.columns or not cols:
        raise ValueError(f"unexpected UNDP file layout (columns start: {list(df.columns)[:8]})")
    long = df.melt(id_vars="iso3", value_vars=cols, var_name="y", value_name="value")
    long["year"] = long["y"].str[-4:].astype(int)
    return to_wide_col(long[["iso3", "year", "value"]], "hdi", countries)



def add_conflict(panel: pd.DataFrame, notes: list[str], meta: dict) -> pd.DataFrame:
    """Clean the raw OWID/UCDP death rate (the single conflict predictor).

    UCDP only records countries that had conflict deaths, so a country-year missing from the file inside
    the UCDP years is read as 'no recorded conflict deaths' (0). This is an ASSUMPTION; it is only applied
    if the file visibly contains the known conflict countries, and every count is written to the report.
    """
    col = "conflict_death_rate"
    if col not in panel.columns:
        return panel
    raw = panel[col]
    ok = all(panel.loc[(panel["iso3"] == c) & panel["year"].between(2015, 2023), col].fillna(0).gt(0).any()
             for c in CONFLICT_CHECK)
    if not ok:
        notes.append(f"{col}: {CONFLICT_CHECK} did not all show positive values in 2015-2023, so the file may "
                     "not have been read correctly. NO zero-fill applied; the column keeps its blanks.")
        return panel
    inside = panel["year"].between(*UCDP_YEARS)
    n_blank = int((raw.isna() & inside).sum())
    panel[col] = raw.where(raw.notna() | ~inside, 0.0)
    n_pos = int((panel.loc[panel["year"].between(YEAR_START, YEAR_END), col] > 0).sum())
    n_c = panel.loc[raw.notna(), "iso3"].nunique()
    notes.append(f"{col}: {n_c} countries appear in the UCDP file; {n_blank} blank country-years inside "
                 f"{UCDP_YEARS[0]}-{UCDP_YEARS[1]} set to 0 (assumption: no recorded conflict deaths). "
                 f"Country-years with conflict deaths > 0 in {YEAR_START}-{YEAR_END}: {n_pos}.")
    meta[col] = ("Our World in Data / UCDP", "death-rate-in-armed-conflicts.csv", "conflict",
                 "none (UCDP deaths per 100,000, where they occurred)")
    return panel


# --------------------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------------------
def build(skip: set[str]) -> int:
    for d in (RAW, OUT, REP):
        d.mkdir(parents=True, exist_ok=True)
    notes: list[str] = []
    failures: list[str] = []
    tables: dict[str, pd.DataFrame] = {}
    meta: dict[str, tuple[str, str, str, str]] = {}   # column -> source, code, family, articles

    def attempt(label: str, fn):
        if label in skip:
            notes.append(f"{label}: skipped by --skip")
            return None
        try:
            return fn()
        except Exception as e:  # noqa: BLE001 - one failed source must not stop the others
            failures.append(f"{label}: {e}")
            log(f"  FAILED {label}: {e}")
            return None

    log("World Bank country list ...")
    countries = attempt("wb_countries", wb_country_set)
    if countries is None:
        log("Cannot continue without the World Bank country list (is the internet working?).")
        _write_report(failures, notes, pd.DataFrame(), meta)
        return 1

    log("FAOSTAT Suite of Food Security Indicators ...")

    def run_fs():
        z = zipfile.ZipFile(io.BytesIO(cached_bytes(FS_URL, "faostat_food_security.zip")))
        member = next(n for n in z.namelist() if "Normalized" in n and n.lower().endswith(".csv"))
        return fs_extract(pd.read_csv(z.open(member), encoding="latin-1", low_memory=False), notes)

    fs_tables = attempt("faostat_fs", run_fs)
    for col, t in (fs_tables or {}).items():
        tables[col] = t
        stem, fam, art = FS_ITEMS[col]
        meta[col] = ("FAOSTAT FS", stem, fam, art)

    log("World Bank WDI ...")
    def wdi_fetch(code: str, col: str):
        errors = []
        for cand in [code] + ([WDI_FALLBACK[code]] if code in WDI_FALLBACK else []):
            try:
                t = to_wide_col(wb_indicator(cand), col, countries)
                if len(t):
                    return cand, t
                errors.append(f"{cand}: no rows")
            except Exception as e:  # noqa: BLE001 - try the fallback code
                errors.append(f"{cand}: {e}")
        raise RuntimeError("; ".join(errors))

    for code, (col, fam, art) in WDI.items():
        got = attempt(f"wdi:{code}", lambda c=code, k=col: wdi_fetch(c, k))
        if got is not None:
            used, t = got
            if used != code:
                notes.append(f"{col}: {code} returned nothing; used the older code {used} "
                             "(check its year coverage in the table above).")
            tables[col] = t
            meta[col] = ("WDI", used, fam, art)

    log("World Bank WGI ...")

    def wgi_fetch(code: str, col: str):
        """The 2025 WGI revision renamed the series (GE.EST -> GOV_WGI_GE.EST). Try the new code, then
        the old one; the first that returns data is used, and the code used is recorded."""
        errors = []
        for cand in (f"GOV_WGI_{code}", code):
            try:
                t = to_wide_col(wb_indicator(cand, source=3), col, countries)
                if len(t):
                    return cand, t
                errors.append(f"{cand}: no rows")
            except Exception as e:  # noqa: BLE001 - try the next code
                errors.append(f"{cand}: {e}")
        raise RuntimeError("; ".join(errors))

    for code, (col, fam, art) in WGI.items():
        got = attempt(f"wgi:{code}", lambda c=code, k=col: wgi_fetch(c, k))
        t = None
        if got is not None:
            used, t = got
            notes.append(f"WGI {col}: series code used = {used}.")
            code = used
        if t is not None:
            tables[col] = t
            meta[col] = ("WGI (WB API source 3)", code, fam, art)

    log("Our World in Data (ERA5 temperature) ...")
    for col, (url, fam, art) in OWID_URLS.items():
        t = attempt(f"owid:{col}",
                    lambda u=url, k=col: parse_owid(cached_bytes(u, f"owid_{k}.csv").decode("utf-8"), k, countries))
        if t is not None:
            tables[col] = t
            meta[col] = ("Our World in Data / ERA5", url.split("?")[0].rsplit("/", 1)[-1], fam, art)

    log("UNDP human development index ...")
    t = attempt("undp_hdi", lambda: parse_undp_hdi(cached_bytes(UNDP_URL, "undp_hdr25.csv").decode("utf-8", "replace"),
                                                   countries))
    if t is not None:
        tables["hdi"] = t
        meta["hdi"] = ("UNDP HDR 2025", "hdi_YYYY columns", "macro/social", "DR (they used the subnational SHDI)")

    if "fies_mod_sev" not in tables and "fies_mod_sev_wdi" in tables:
        notes.append("fies_mod_sev taken from the WDI copy because the FAOSTAT download failed.")
        tables["fies_mod_sev"] = tables["fies_mod_sev_wdi"].rename(columns={"fies_mod_sev_wdi": "fies_mod_sev"})
        meta["fies_mod_sev"] = ("WDI", "SN.ITK.MSFI.ZS", "outcome", "SRCJ, DR")
    if "fies_severe" not in tables and "fies_severe_wdi" in tables:
        notes.append("fies_severe taken from the WDI copy because the FAOSTAT download failed.")
        tables["fies_severe"] = tables["fies_severe_wdi"].rename(columns={"fies_severe_wdi": "fies_severe"})
        meta["fies_severe"] = ("WDI", "SN.ITK.SVFI.ZS", "outcome", "SRCJ, DR, AY")

    if "fies_mod_sev" not in tables:
        log("No FIES outcome could be downloaded. See the report.")
        _write_report(failures, notes, pd.DataFrame(), meta)
        return 1

    panel = None
    for t in tables.values():
        panel = t if panel is None else panel.merge(t, on=["iso3", "year"], how="outer")
    panel = panel[(panel["year"] >= FETCH_START) & (panel["year"] <= YEAR_END)]

    panel = add_conflict(panel, notes, meta)

    # derived variables
    gov_cols = [v[0] for v in WGI.values() if v[0] in panel.columns]
    if len(gov_cols) == len(WGI):
        panel["wgi_composite"] = panel[gov_cols].mean(axis=1, skipna=False)   # as in Aziz et al. (2021)
        meta["wgi_composite"] = ("derived", "mean of the six WGI estimates", "governance", "AZ")
    if {"life_exp_female", "life_exp_male"}.issubset(panel.columns):
        panel["life_exp_ratio_f_m"] = panel["life_exp_female"] / panel["life_exp_male"]
        meta["life_exp_ratio_f_m"] = ("derived", "female / male life expectancy", "social", "SH")
    if "staple_energy_share" in panel.columns:
        panel["nonstaple_energy_share"] = 100 - panel["staple_energy_share"]
        meta["nonstaple_energy_share"] = ("derived", "100 - share from cereals, roots and tubers",
                                          "agriculture", "SH (share of energy from non-staples)")

    panel = panel.sort_values(["iso3", "year"]).reset_index(drop=True)
    modeling = panel[(panel["year"] >= YEAR_START) & panel["fies_mod_sev"].notna()].copy()
    modeling.to_csv(OUT / "panel.csv", index=False)
    try:
        modeling.to_parquet(OUT / "panel.parquet")
    except Exception:  # noqa: BLE001 - pyarrow is optional
        pass

    _write_report(failures, notes, modeling, meta, full=panel)
    log(f"\nDone. panel.csv: {len(modeling):,} country-years, "
        f"{modeling['iso3'].nunique()} countries, {modeling.shape[1] - 2} variables.")
    log(f"Read {REP / 'data_report.md'} before using the panel.")
    return 0


def _write_report(failures, notes, panel: pd.DataFrame, meta: dict, full: pd.DataFrame | None = None) -> None:
    REP.mkdir(parents=True, exist_ok=True)
    lines = ["# Data report", "",
             f"Panel window for modelling: {YEAR_START}-{YEAR_END}. FIES years are the middle year of a "
             "3-year average (2015 = 2014-2016), so adjacent years overlap.", ""]
    if panel.empty:
        lines += ["**No panel was built.**", ""]
    else:
        lines += [f"Rows (country-years with the main outcome): {len(panel):,}. "
                  f"Countries: {panel['iso3'].nunique()}.", "",
                  "## Coverage per variable (rows of the panel above)", "",
                  "| column | source | family | articles | non-missing | % missing | countries | years |",
                  "|---|---|---|---|---|---|---|---|"]
        rows = []
        for col in panel.columns:
            if col in ("iso3", "year"):
                continue
            s = panel[col]
            sub = panel[s.notna()]
            src, code, fam, art = meta.get(col, ("?", "?", "?", "?"))
            rows.append(f"| {col} | {src} ({code}) | {fam} | {art} | {int(s.notna().sum())} | "
                        f"{100 * s.isna().mean():.0f} | {sub['iso3'].nunique()} | "
                        f"{int(sub['year'].min()) if len(sub) else '-'}-{int(sub['year'].max()) if len(sub) else '-'} |")
        lines += rows + [""]
        pairs = [("fies_mod_sev", "fies_mod_sev_wdi"), ("fies_severe", "fies_severe_wdi")]
        for a, b in pairs:
            if a in panel.columns and b in panel.columns and panel[[a, b]].dropna().shape[0] > 10:
                d = panel[[a, b]].dropna()
                lines.append(f"Cross-check {a} vs {b}: correlation {d[a].corr(d[b]):.4f} on {len(d)} rows "
                             f"(should be about 1).")
        lines.append("")
    if failures:
        lines += ["## Downloads that FAILED (nothing was invented to fill them)", ""] + [f"- {f}" for f in failures] + [""]
    else:
        lines += ["## Downloads that failed", "", "None.", ""]
    lines += ["## Notes", ""] + [f"- {n}" for n in notes] + [""]
    dl = RAW / "download_log.csv"
    if dl.exists():
        lines += ["## Download dates (UTC; from data/raw/download_log.csv)", "", "| file | downloaded |", "|---|---|"]
        for _, r in pd.read_csv(dl).drop_duplicates("file", keep="last").iterrows():
            lines.append(f"| {r['file']} | {r['downloaded_utc']} |")
        lines += ["", "Licences: FAOSTAT CC BY 4.0; World Bank WDI and WGI CC BY 4.0; Our World in Data "
                  "CC BY 4.0; UNDP HDR data free to reuse with attribution. Check each source's page before "
                  "citing.", ""]
    (REP / "data_report.md").write_text("\n".join(lines), encoding="utf-8")
    if meta:
        pd.DataFrame([(c, *v) for c, v in meta.items()],
                     columns=["column", "source", "code_or_item", "family", "articles"]).to_csv(
            REP / "variables.csv", index=False)


# --------------------------------------------------------------------------------------
# Offline self-test (no internet): checks the parsing code on small made-up inputs
# --------------------------------------------------------------------------------------
def selftest() -> int:
    import json

    # World Bank page
    page = json.loads('[{"page":1,"pages":1,"per_page":2,"total":2},'
                      '[{"countryiso3code":"AAA","date":"2020","value":1.5},'
                      '{"countryiso3code":"WLD","date":"2020","value":null}]]')
    df, pages = parse_wb(page)
    assert pages == 1 and len(df) == 2
    w = to_wide_col(df, "x", {"AAA"})
    assert list(w.columns) == ["iso3", "year", "x"] and len(w) == 1
    err = json.loads('[{"message":[{"id":"120","key":"Invalid value","value":"bad"}]}]')
    try:
        parse_wb(err)
        raise AssertionError("error page should raise")
    except ValueError:
        pass
    # FAOSTAT year handling
    assert fs_year(20152017, "2015-2017") == 2016
    assert fs_year("20142016", "2014-2016") == 2015
    assert fs_year(2019, "2019") == 2019
    assert fs_year("x", "2021-2023") == 2022
    # OWID
    t = parse_owid("Entity,Code,Year,Temp\nAaa,AAA,2020,10.5\nWorld,OWID_WRL,2020,9\n", "temp", {"AAA"})
    assert len(t) == 1 and t.iloc[0]["temp"] == 10.5
    t2 = parse_owid("Entity,Code,Year,Rate,World region according to OWID\nAaa,AAA,2020,3.5,Asia\n"
                    "Aaa,AAA,2021,,Asia\n", "rate", {"AAA"})        # a text column after the value column
    assert len(t2) == 1 and t2.iloc[0]["rate"] == 3.5
    # conflict zero-fill
    pc = pd.DataFrame({"iso3": ["AFG", "AFG", "SYR", "SYR", "YEM", "YEM", "CHE", "CHE"],
                       "year": [2020, 2021] * 4,
                       "conflict_death_rate": [5.0, 6.0, 20.0, 9.0, 3.0, 2.0, None, None]})
    nn: list[str] = []
    mm: dict = {}
    pc2 = add_conflict(pc.copy(), nn, mm)
    assert pc2.loc[pc2["iso3"] == "CHE", "conflict_death_rate"].eq(0).all()          # absent = 0 (assumption)
    assert "conflict_any" not in pc2.columns
    bad = pc[pc["iso3"] != "SYR"].copy()                                            # known conflict country missing
    nb: list[str] = []
    assert add_conflict(bad, nb, {})["conflict_death_rate"].isna().any() and "NO zero-fill" in nb[0]
    # UNDP wide file
    u = parse_undp_hdi("iso3,country,hdi_2019,hdi_2020\nAAA,Aaa,0.7,0.71\nZZZ.X,Group,0.5,0.5\n", {"AAA"})
    assert len(u) == 2
    # FAOSTAT item matching on a made-up file (monkeypatch the ISO3 mapping)
    global fao_to_iso3
    original = fao_to_iso3
    fao_to_iso3 = lambda d, notes=None: d["Area Code"].map({1: "AAA"})      # noqa: E731
    try:
        fs = pd.DataFrame({
            "Area Code": [1, 1, 1, 9999],
            "Area": ["Aaa", "Aaa", "Aaa", "Region"],
            "Item": ["Prevalence of moderate or severe food insecurity in the total population (percent) (3-year average)"] * 2
                    + ["Prevalence of undernourishment (percent) (3-year average)", "x"],
            "Element": ["Value", "Confidence interval: Lower bound", "Value", "Value"],
            "Year Code": [20182020, 20182020, 20182020, 20182020],
            "Year": ["2018-2020"] * 4,
            "Value": ["12.5", "9", "<2.5", "1"],
        })
        notes: list[str] = []
        out = fs_extract(fs, notes)
        assert out["fies_mod_sev"].iloc[0]["fies_mod_sev"] == 12.5 and int(out["fies_mod_sev"].iloc[0]["year"]) == 2019
        assert "pou" in out and out["pou"].empty          # "<2.5" is not a number -> dropped, not invented
    finally:
        fao_to_iso3 = original
    print("selftest: all checks passed")
    return 0


def main() -> int:
    global REFRESH
    ap = argparse.ArgumentParser(description="Build the food insecurity country-year panel.")
    ap.add_argument("--refresh", action="store_true", help="re-download everything (ignore data/raw)")
    ap.add_argument("--skip", nargs="*", default=[], help="source labels to skip, e.g. owid:temp_mean_c")
    ap.add_argument("--selftest", action="store_true", help="offline check of the parsing code")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    REFRESH = args.refresh
    return build(set(args.skip))


if __name__ == "__main__":
    sys.exit(main())
