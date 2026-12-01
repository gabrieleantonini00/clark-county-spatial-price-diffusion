# Data Cleaning, Hedonic Benchmark & Output Summary

**Generated UTC:** `2026-11-13T19:54:35.624124+00:00`

## 1. Sequential Sample Attrition

| Step | Filter | Remaining Rows | Dropped | % of Raw |
|---|---|---:|---:|---:|
| `0_raw_input` | Raw Clark County Assessor dataset (AOSales + AO_XY + AORes) | 549,704 | 0 | 100.00% |
| `1_drop_structural_na_columns` | Dropped columns RCONVADDSQFT (93.37% NA) and RGRGTYPE (9.27% NA, captured by RGRGSQFT) | 549,704 | 0 | 100.00% |
| `2_active_period_2005_2019` | Restricted to active sample window 2005-2019 (1996-2004 has only 34 sales) | 549,670 | 34 | 99.99% |
| `3_drop_genuine_missing_rows` | Removed rows with genuine NAs in heating, cooling, roof, subfloor, or total rooms | 548,228 | 1,442 | 99.73% |
| `4_remove_negative_sqft` | Removed records with negative RSECONDFLOORSQFT (7) or RABOVESECONDSQFT (67) | 548,154 | 74 | 99.72% |
| `5_remove_coding_anomalies` | Removed undocumented RSUBFLOOR=12 (31), fractional RBATHROOMSFULL=2.5 (2), and RTOTALROOMS=0 | 548,011 | 143 | 99.69% |

## 2. First-Stage Hedonic OLS Benchmark

| Model | Specification | Obs | Parameters | R² | RMSE |
|---|---|---:|---:|---:|---:|
| `model_h1_no_tract_fe` | Structural controls + Year x Month FE (without Census Tract FE) | 548,011 | 208 | 0.8257 | 0.2464 |
| `model_h2_with_tract_fe` | Structural controls + Year x Month FE + Census Tract FE | 548,011 | 685 | 0.8731 | 0.2103 |

## 3. Output Datasets

- **Cleaned transactions (local only):** `data/clean/legacy/clark_county_transactions_cleaned_2005_2019.csv` (548,011 rows x 57 cols)
- **`cross_section_2015_2019`:** `data/clean/legacy/tract_cross_section_2015_2019.csv` (tracts_total: 478, tracts_ge_30_sales: 461, transactions_total: 215,404)
- **`annual_panel_2005_2019`:** `data/clean/legacy/tract_annual_panel_2005_2019.csv` (tract_year_obs: 7,108, distinct_tracts: 478)
- **`dynamic_panel_2010_2019_acs`:** `data/clean/legacy/tract_dynamic_panel_2010_2019_acs_merged.csv` (tract_year_obs: 4,753, distinct_tracts: 478)
- **`balanced_panel_2012_2019_min10`:** `data/clean/legacy/tract_dynamic_panel_2012_2019_balanced_min10.csv` (tract_year_obs: 3,520, distinct_tracts: 440, annual_transitions: 3,080)
- **`balanced_panel_2012_2019_min20`:** `data/clean/legacy/tract_dynamic_panel_2012_2019_balanced_min20.csv` (tract_year_obs: 3,208, distinct_tracts: 401, annual_transitions: 2,807)
