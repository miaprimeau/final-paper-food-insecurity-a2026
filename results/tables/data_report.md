# Data report

Panel window for modelling: 2015-2023. FIES years are the middle year of a 3-year average (2015 = 2014-2016), so adjacent years overlap.

Rows (country-years with the main outcome): 1,145. Countries: 157.

## Coverage per variable (rows of the panel above)

| column | source | family | articles | non-missing | % missing | countries | years |
|---|---|---|---|---|---|---|---|
| fies_severe | FAOSTAT FS (Prevalence of severe food insecurity in the total population (percent)) | outcome | SRCJ, DR, AY | 1070 | 7 | 152 | 2015-2023 |
| fies_mod_sev | FAOSTAT FS (Prevalence of moderate or severe food insecurity in the total population (percent)) | outcome | SRCJ, DR | 1145 | 0 | 157 | 2015-2023 |
| pou | FAOSTAT FS (Prevalence of undernourishment (percent)) | outcome (NOT a predictor) | AZ, AA | 634 | 45 | 93 | 2015-2023 |
| cereal_import_dependency | FAOSTAT FS (Cereal import dependency ratio) | trade | AY | 1093 | 5 | 147 | 2015-2023 |
| food_imports_share_exports | FAOSTAT FS (Value of food imports in total merchandise exports) | trade | AY (Trade_balance) | 1142 | 0 | 156 | 2015-2023 |
| irrigated_share_arable | FAOSTAT FS (Percent of arable land equipped for irrigation) | agriculture | AY | 953 | 17 | 144 | 2015-2022 |
| food_supply_variability | FAOSTAT FS (Per capita food supply variability) | agriculture | AY | 1030 | 10 | 134 | 2015-2023 |
| caloric_losses | FAOSTAT FS (Incidence of caloric losses at retail distribution level) | agriculture | AY | 1145 | 0 | 157 | 2015-2023 |
| dietary_energy_adequacy | FAOSTAT FS (Average dietary energy supply adequacy) | agriculture | AY, SH (energy supply) | 1034 | 10 | 135 | 2015-2023 |
| protein_supply | FAOSTAT FS (Average protein supply) | agriculture | AY | 943 | 18 | 143 | 2015-2022 |
| fat_supply | FAOSTAT FS (Average fat supply) | agriculture | AY | 943 | 18 | 143 | 2015-2022 |
| staple_energy_share | FAOSTAT FS (Share of dietary energy supply derived from cereals, roots and tubers) | agriculture | SH (inverse of non-staple share) | 943 | 18 | 143 | 2015-2022 |
| gdp_pc_ppp | WDI (NY.GDP.PCAP.PP.KD) | macro | SRCJ, SH, AY, AZ | 1129 | 1 | 155 | 2015-2023 |
| inflation | WDI (FP.CPI.TOTL.ZG) | macro | AY | 1113 | 3 | 152 | 2015-2023 |
| unemployment | WDI (SL.UEM.TOTL.ZS) | macro | AY, SRCJ | 1113 | 3 | 149 | 2015-2023 |
| fdi_inflow_pct_gdp | WDI (BX.KLT.DINV.WD.GD.ZS) | macro | AY | 1125 | 2 | 156 | 2015-2023 |
| poverty_headcount | WDI (SI.POV.DDAY) | macro | AA (poverty line indicator); sparse | 587 | 49 | 120 | 2015-2023 |
| food_production_index | WDI (AG.PRD.FOOD.XD) | agriculture | AZ | 1143 | 0 | 156 | 2015-2023 |
| co2_per_capita | WDI (EN.GHG.CO2.PC.CE.AR5) | climate | AY | 1114 | 3 | 153 | 2015-2023 |
| ghg_total_mt | WDI (EN.GHG.ALL.MT.CE.AR5) | climate | AY | 1114 | 3 | 153 | 2015-2023 |
| literacy_adult | WDI (SE.ADT.LITR.ZS) | social | AY | 293 | 74 | 84 | 2015-2023 |
| secondary_enrol_female | WDI (SE.SEC.ENRR.FE) | social | SH | 878 | 23 | 142 | 2015-2023 |
| life_exp_female | WDI (SP.DYN.LE00.FE.IN) | social | SH (ratio built below) | 1145 | 0 | 157 | 2015-2023 |
| life_exp_male | WDI (SP.DYN.LE00.MA.IN) | social | SH (ratio built below) | 1145 | 0 | 157 | 2015-2023 |
| urban_pop_pct | WDI (SP.URB.TOTL.IN.ZS) | demographic | SRCJ, SH | 1145 | 0 | 157 | 2015-2023 |
| pop_growth | WDI (SP.POP.GROW) | demographic | AY | 1145 | 0 | 157 | 2015-2023 |
| pop_0_14_pct | WDI (SP.POP.0014.TO.ZS) | demographic | SH | 1145 | 0 | 157 | 2015-2023 |
| water_safely_managed | WDI (SH.H2O.SMDW.ZS) | health/infrastructure | AY | 918 | 20 | 120 | 2015-2023 |
| water_basic | WDI (SH.H2O.BASW.ZS) | health/infrastructure | SH (safe water access) | 1125 | 2 | 155 | 2015-2023 |
| sanitation_safely_managed | WDI (SH.STA.SMSS.ZS) | health/infrastructure | AY | 898 | 22 | 119 | 2015-2023 |
| sanitation_basic | WDI (SH.STA.BASS.ZS) | health/infrastructure | SH | 1120 | 2 | 154 | 2015-2023 |
| electricity_access | WDI (EG.ELC.ACCS.ZS) | health/infrastructure | AY | 1145 | 0 | 157 | 2015-2023 |
| malaria_incidence | WDI (SH.MLR.INCD.P3) | health/infrastructure | AY (they used Malaria Atlas Project) | 589 | 49 | 82 | 2015-2023 |
| battle_deaths | WDI (VC.BTL.DETH) | conflict | none (UCDP via WDI; not in the six articles) | 225 | 80 | 46 | 2015-2023 |
| fies_mod_sev_wdi | WDI (SN.ITK.MSFI.ZS) | outcome cross-check | same series as FAOSTAT | 1145 | 0 | 157 | 2015-2023 |
| fies_severe_wdi | WDI (SN.ITK.SVFI.ZS) | outcome cross-check | same series as FAOSTAT | 1127 | 2 | 155 | 2015-2023 |
| wgi_political_stability | WGI (WB API source 3) (GOV_WGI_PV.EST) | governance | AY, SH | 1145 | 0 | 157 | 2015-2023 |
| wgi_gov_effectiveness | WGI (WB API source 3) (GOV_WGI_GE.EST) | governance | SH, AZ | 1145 | 0 | 157 | 2015-2023 |
| wgi_rule_of_law | WGI (WB API source 3) (GOV_WGI_RL.EST) | governance | SH, AZ | 1145 | 0 | 157 | 2015-2023 |
| wgi_corruption_control | WGI (WB API source 3) (GOV_WGI_CC.EST) | governance | SH, AZ | 1145 | 0 | 157 | 2015-2023 |
| wgi_voice_accountability | WGI (WB API source 3) (GOV_WGI_VA.EST) | governance | SH, AZ | 1145 | 0 | 157 | 2015-2023 |
| wgi_regulatory_quality | WGI (WB API source 3) (GOV_WGI_RQ.EST) | governance | SH (merged with effectiveness), AZ | 1145 | 0 | 157 | 2015-2023 |
| temp_anomaly_c | Our World in Data / ERA5 (annual-temperature-anomalies.csv) | climate | DR (they used ERA5-Land vs 1981-2010; OWID uses ERA5 vs 1991-2020) | 1095 | 4 | 146 | 2015-2023 |
| temp_mean_c | Our World in Data / ERA5 (average-annual-surface-temperature.csv) | climate | DR (annual mean temperature) | 1095 | 4 | 146 | 2015-2023 |
| conflict_death_rate | Our World in Data / UCDP (death-rate-in-armed-conflicts.csv) | conflict | none (UCDP deaths per 100,000, where they occurred) | 1145 | 0 | 157 | 2015-2023 |
| hdi | UNDP HDR 2025 (hdi_YYYY columns) | macro/social | DR (they used the subnational SHDI) | 1144 | 0 | 157 | 2015-2023 |
| wgi_composite | derived (mean of the six WGI estimates) | governance | AZ | 1145 | 0 | 157 | 2015-2023 |
| life_exp_ratio_f_m | derived (female / male life expectancy) | social | SH | 1145 | 0 | 157 | 2015-2023 |
| nonstaple_energy_share | derived (100 - share from cereals, roots and tubers) | agriculture | SH (share of energy from non-staples) | 943 | 18 | 143 | 2015-2022 |

Cross-check fies_mod_sev vs fies_mod_sev_wdi: correlation 1.0000 on 1145 rows (should be about 1).
Cross-check fies_severe vs fies_severe_wdi: correlation 1.0000 on 1070 rows (should be about 1).

## Downloads that failed

None.

## Notes

- FAOSTAT: areas mapped to ISO3 by M49 code, then FAO code: 203 distinct countries.
- FAOSTAT: 42 non-country areas (regions, former states, ...) were not matched to an ISO3 code and are dropped.
- fies_severe: FAOSTAT item 'Prevalence of severe food insecurity in the total population (percent) (3-year average)'
- fies_mod_sev: FAOSTAT item 'Prevalence of moderate or severe food insecurity in the total population (percent) (3-year average)'
- pou: FAOSTAT item 'Prevalence of undernourishment (percent) (3-year average)'
- cereal_import_dependency: FAOSTAT item 'Cereal import dependency ratio (percent) (3-year average)'
- food_imports_share_exports: FAOSTAT item 'Value of food imports in total merchandise exports (percent) (3-year average)'
- irrigated_share_arable: FAOSTAT item 'Percent of arable land equipped for irrigation (percent) (3-year average)'
- MISSING in FAOSTAT FS: no item starts with 'Per capita food production variability' (column food_production_variability).
- food_supply_variability: FAOSTAT item 'Per capita food supply variability (kcal/cap/day)'
- caloric_losses: FAOSTAT item 'Incidence of caloric losses at retail distribution level (percent)'
- dietary_energy_adequacy: FAOSTAT item 'Average dietary energy supply adequacy (percent) (3-year average)'
- protein_supply: FAOSTAT item 'Average protein supply (g/cap/day) (3-year average)'
- fat_supply: FAOSTAT item 'Average fat supply (g/cap/day) (3-year average)'
- staple_energy_share: FAOSTAT item 'Share of dietary energy supply derived from cereals, roots and tubers (percent) (3-year average)'
- MISSING in FAOSTAT FS: no item starts with 'Domestic food price volatility index' (column food_price_volatility).
- WGI wgi_political_stability: series code used = GOV_WGI_PV.EST.
- WGI wgi_gov_effectiveness: series code used = GOV_WGI_GE.EST.
- WGI wgi_rule_of_law: series code used = GOV_WGI_RL.EST.
- WGI wgi_corruption_control: series code used = GOV_WGI_CC.EST.
- WGI wgi_voice_accountability: series code used = GOV_WGI_VA.EST.
- WGI wgi_regulatory_quality: series code used = GOV_WGI_RQ.EST.
- conflict_death_rate: 195 countries appear in the UCDP file; 364 blank country-years inside 1989-2025 set to 0 (assumption: no recorded conflict deaths). Country-years with conflict deaths > 0 in 2015-2023: 448.

## Download dates (UTC; from data/raw/download_log.csv)

| file | downloaded |
|---|---|
| faostat_food_security.zip | 2026-12-03T20:25:48Z |
| wb_NY.GDP.PCAP.PP.KD.csv | 2026-12-03T20:25:49Z |
| wb_FP.CPI.TOTL.ZG.csv | 2026-12-03T20:25:50Z |
| wb_SL.UEM.TOTL.ZS.csv | 2026-12-03T20:25:51Z |
| wb_BX.KLT.DINV.WD.GD.ZS.csv | 2026-12-03T20:25:51Z |
| wb_SI.POV.DDAY.csv | 2026-12-03T20:25:53Z |
| wb_AG.PRD.FOOD.XD.csv | 2026-12-03T20:25:53Z |
| wb_EN.GHG.CO2.PC.CE.AR5.csv | 2026-12-03T20:25:54Z |
| wb_EN.GHG.ALL.MT.CE.AR5.csv | 2026-12-03T20:25:55Z |
| wb_SE.ADT.LITR.ZS.csv | 2026-12-03T20:25:56Z |
| wb_SE.SEC.ENRR.FE.csv | 2026-12-03T20:25:56Z |
| wb_SP.DYN.LE00.FE.IN.csv | 2026-12-03T20:25:57Z |
| wb_SP.DYN.LE00.MA.IN.csv | 2026-12-03T20:25:58Z |
| wb_SP.URB.TOTL.IN.ZS.csv | 2026-12-03T20:25:59Z |
| wb_SP.POP.GROW.csv | 2026-12-03T20:25:59Z |
| wb_SP.POP.0014.TO.ZS.csv | 2026-12-03T20:26:01Z |
| wb_SH.H2O.SMDW.ZS.csv | 2026-12-03T20:26:01Z |
| wb_SH.H2O.BASW.ZS.csv | 2026-12-03T20:26:02Z |
| wb_SH.STA.SMSS.ZS.csv | 2026-12-03T20:26:03Z |
| wb_SH.STA.BASS.ZS.csv | 2026-12-03T20:26:03Z |
| wb_EG.ELC.ACCS.ZS.csv | 2026-12-03T20:27:19Z |
| wb_SH.MLR.INCD.P3.csv | 2026-12-03T20:27:21Z |
| wb_VC.BTL.DETH.csv | 2026-12-03T20:27:22Z |
| wb_SN.ITK.MSFI.ZS.csv | 2026-12-03T20:27:22Z |
| wb_SN.ITK.SVFI.ZS.csv | 2026-12-03T20:28:37Z |
| wb_GOV_WGI_PV.EST_s3.csv | 2026-12-03T20:28:38Z |
| wb_GOV_WGI_GE.EST_s3.csv | 2026-12-03T20:28:38Z |
| wb_GOV_WGI_RL.EST_s3.csv | 2026-12-03T20:28:39Z |
| wb_GOV_WGI_CC.EST_s3.csv | 2026-12-03T20:28:40Z |
| wb_GOV_WGI_VA.EST_s3.csv | 2026-12-03T20:28:41Z |
| wb_GOV_WGI_RQ.EST_s3.csv | 2026-12-03T20:28:42Z |
| owid_temp_anomaly_c.csv | 2026-12-03T20:28:43Z |
| owid_temp_mean_c.csv | 2026-12-03T20:28:43Z |
| undp_hdr25.csv | 2026-12-03T20:28:44Z |
| owid_conflict_death_rate.csv | 2026-12-03T21:27:03Z |

Licences: FAOSTAT CC BY 4.0; World Bank WDI and WGI CC BY 4.0; Our World in Data CC BY 4.0; UNDP HDR data free to reuse with attribution. Check each source's page before citing.
