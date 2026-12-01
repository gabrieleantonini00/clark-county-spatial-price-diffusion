# Data Cleaning, Variable Selection, and Multicollinearity Diagnostics

## 1. Unified Workflow

We retain the earlier feature-screening exercise in the notebook below. The current shared clean file is generated separately by `data/scripts/prepare_clean_data.py`; current tract-by-year diagnostics are in `preliminary_analysis_and_multicollinearity.ipynb`.

- **[structural_variable_selection.ipynb](structural_variable_selection.ipynb)**
  1. **Base Cleaning (Steps 0–2):** Loads raw `data/raw/assessor/Clark_County_no_missing_values.csv`, removes structurally unapplicable columns (*RCONVADDSQFT*, *RGRGTYPE*), and restricts the window to `2005–2019` (`549,670` rows) without prematurely deleting rows for NAs on unused features.
  2. **Multicollinearity & Explanatory-Power Screening:** Evaluates VIFs, condition numbers, correlation heatmaps, within-FE residualized VIFs (`Year × Month FE` + `Census Tract FE`), room-size confounding, `effective_age` vs. `era_band`, `RHEATINGTYPE` empirical tests, leave-one-group-out $R^2$/RMSE ablations, and Stage-2 ACS/composition covariates.
  3. **Final Variable-Specific Cleaning (Steps 3–4):** Re-applies missing-value and coding-anomaly filters **strictly on the selected Stage-1 variables**, recovering **`+1,583` valid transactions** compared to naive filtering across unused columns, and saves `data/clean/legacy/clark_county_transactions_cleaned_selected_2005_2019.csv` locally (`549,594` rows × `24` columns).

---

## 2. Final Sample Attrition (Selected Variables Only)

| Step | Filter Description | Remaining Rows | Dropped Rows | Share of Raw Sample |
| :--- | :--- | ---: | ---: | ---: |
| 0 | Raw input (*Clark_County_no_missing_values.csv*) | 549,704 | 0 | 100.00% |
| 1 | Drop structurally unapplicable columns (*RCONVADDSQFT*, *RGRGTYPE*) | 549,704 | 0 | 100.00% |
| 2 | Restrict to active sample window (2005–2019) | 549,670 | 34 | 99.99% |
| 3 | Remove negative upper-floor areas (*RSECONDFLOORSQFT < 0*, *RABOVESECONDSQFT < 0*) | 549,596 | 74 | 99.98% |
| 4 | Remove coding anomalies on selected variables only (fractional *RBATHROOMSFULL = 2.5*) | **549,594** | 2 | **99.98%** |

---

## 3. Variables Kept (Stage 1 Model: 16 Structural Regressors + Fixed Effects)

*(In addition to the dependent variable `log_price = log(PRICE)`, `Year × Month` fixed effects built from `YEAR`/`MONTH`, `Census Tract` fixed effects from `CENSUSTRACT`, and spatial keys `ZIP`, `POINT_X`, `POINT_Y` preserved for Stage 2.)*

| Variable Used | Source Column(s) & Preparation | Empirical Justification |
| :--- | :--- | :--- |
| **`RFIRSTFLOORSQFT`**, **`RSECONDFLOORSQFT`**, **`RABOVESECONDSQFT`** | Floor-by-floor living areas kept separate (in sq. ft.) | Largest explanatory group ($\Delta R^2 = -0.0224$ if dropped); low within-FE VIFs (`3.58`, `3.76`, `1.06`) |
| **`effective_age_centered`**, **`effective_age_centered_sq`** | `effective_age = max(0, YEAR - REFFECYEARBUILT)`, centered around sample mean before squaring | Standard smooth depreciation curve ($\Delta R^2 = -0.0022$); centering cuts VIF from `8.85 / 9.19` to `2.45 / 2.22` (`1.46 / 1.33` within FE) |
| **`story_type_group`** (5 dummies) | Consolidated 6 structural groups mapped from 15 raw `RTYPESTORIES` codes | 2nd largest explanatory group ($\Delta R^2 = -0.0058$), `0` NAs, avoids tiny-cell dummies |
| **`RQUALITYCLASS`** | Continuous Assessor construction-quality index | 3rd largest explanatory group ($\Delta R^2 = -0.0028$), within-FE VIF = `1.97`, `0` NAs |
| **`RGRGSQFT`** | Continuous garage area (sq. ft.) | 4th largest explanatory group ($\Delta R^2 = -0.0023$), within-FE VIF = `1.48`, `0` NAs |
| **`RBATHROOMSFULL`**, **`RBATHROOMSHALF`** | Discrete bathroom counts | Standard hedonic controls with low within-FE VIFs (`2.50`, `1.45`) and only `2` anomalies |
| **`RBEDROOMS`** | Bedroom count | Clean positive sign (`+0.011–0.023`) and low VIF (`2.15` cross-section, `2.86` within FE) once `RTOTALROOMS` is removed |
| **`post_sale_renovated_flag`** | Binary `1` when `REFFECYEARBUILT > YEAR` (`20,228` sales, `3.68%`) | Controls for post-sale renovations recorded in the late-2019 snapshot (`0` NAs, within-FE VIF = `1.12`, $t = 3.00$) alongside `effective_age = 0` flooring |

> **Administrative Snapshot Caveat:** Because structural attributes in *AORes* come from a **late-2019 cross-sectional snapshot** merged onto historical sales (`2005–2019`), recorded characteristics (such as effective year built, living area, or quality class) may not match the property's exact physical state at the transaction date whenever renovations or additions occurred *after* the sale (directly observed in `20,228` rows with `REFFECYEARBUILT > YEAR`, where `effective_age` is floored at `0` and flagged by `post_sale_renovated_flag`).

---

## 4. Variables Excluded (and Why)

| Excluded Variable | Reason for Exclusion | Empirical Evidence (`N = 548,011` Diagnostics) |
| :--- | :--- | :--- |
| **`RCONVADDSQFT`**, **`RGRGTYPE`** | Structurally unapplicable NAs | `93.37%` NA; `9.27%` NA (`100.0%` match `RGRGSQFT = 0`); garage captured by `RGRGSQFT` |
| **`total_living_sqft`** | Exact linear collinearity | Exact sum of the 3 floor areas (`VIF = inf`, `Condition Number = inf`) |
| **`REFFECYEARBUILT`**, **`era_band`** | Collinear with `effective_age` polynomial | Within-FE `corr(REFFECYEARBUILT, effective_age) = -0.9996`; combining `era_band` with `age²` inflates age VIF to `7.99` |
| **`RTOTALROOMS`** | Collinearity & room-size confounding | Highest within-FE VIF (`4.31`); dropping cuts `Spec B -> Spec C` Condition Number (`8.46 -> 5.25`) with negligible $\Delta R^2$ (`0.8712 -> 0.8711`) and avoids `116` missing/zero-room rows |
| **`RHEATINGTYPE`** (`has_heating`) | Near-constant + heavy NA loss | `99.37%` Forced Air, `0.63%` Furnace (`t = -0.97`), `6` anomalous `None` rows; $\Delta R^2 = +0.000011$, while costing **`1,182` NA rows** |
| **`RCOOLINGTYPE`** (`has_ac`, `evaporative_ac`) | Near-constant + NA loss | `98.6%` Central AC; dropping HVAC gives $\Delta R^2 = -0.0000$ (`0.870521 -> 0.870505`) and recovers **`402` NA rows** |
| **`RSUBFLOOR`** (`wood_subfloor`) | Near-constant + zero gain | `98.62%` concrete slab, $\Delta R^2 = -0.0000$; avoiding it saves `49` NA + `31` `RSUBFLOOR = 12` rows |
| **`REXTERIORWALLS`** | Near-constant + zero gain | `93.9%` stucco (`code 1`); `9` dummies yield $\Delta R^2 = -0.0000$ |
| **`RROOF`** (`roof_group`) | Low variation + NA cost | `81.9%` tile/slate; $\Delta R^2 = -0.0001$ and costs `82` NA rows |
| **`RBASEMENTSQFT`**, **`RBASEMENTFINSQFT`** | Ultra-sparse + subset redundancy | `99.43%` and `99.56%` zeros in Las Vegas; $\Delta R^2 = -0.0000$ |
| **`RCARPORTSQFT`** | Ultra-sparse | `96.81%` zeros; negligible incremental contribution beyond `RGRGSQFT` |
| **`ZIP`**, **`POINT_X`**, **`POINT_Y`** | Not Stage-1 regressors | `ZIP` is strictly coarser than `478` Census Tract FE; `POINT_X`/`POINT_Y` are kept for Stage-2 spatial coordinates |

---

## 5. Stage-2 Tract-Level ACS Covariate Selection (`2012–2019` Balanced Panel)

Because `unemployment_rate` is unavailable in 2010 and `bachelors_or_higher_share` (ACS Table `B15003`) is unavailable in 2010–2011, Stage-2 dynamic models cover **`2012–2019`** (`3,520 / 3,520` complete rows across `440` balanced tracts × `8` years). Within-year standardized diagnostics select **6 socio-demographic ACS controls** (`Condition Number = 4.68` across all `3,520` rows; `4.65` on the `3,498` 9-variable common sample):

- **Kept (`6` variables, `0` missing in `2012–2019`):** `log_household_income` (full-sample VIF = `5.25`; common-sample VIF = `5.20`), `bachelors_or_higher_share` (`2.76`), `owner_occupancy_rate` (`2.40`), `unemployment_rate` (`1.58`), `vacancy_rate` (`1.19`), `log_population` (`1.14`).
- **Excluded (`3` variables):**
  - `log_median_home_value` & `log_median_gross_rent`: mechanical endogeneity / bad controls (local housing-market price outcomes), high collinearity with income (`corr = 0.809` / `0.846`, pushing income VIF to `8.35`), and `11` missing values each (`22` rows lost across `12` tracts in `2012–2019`).
  - `poverty_rate`: redundant tail indicator strongly correlated with `log_household_income` (`corr = -0.814`); dropping `poverty_rate` reduces the ACS Condition Number (`5.38 -> 4.65`) while retaining median household income.

---

## 6. Processed Datasets Generated (*data/clean/legacy/*)

- **Local Only (excluded via `.gitignore`):**
  - `clark_county_transactions_cleaned_selected_2005_2019.csv` (`549,594` rows × `24` cols): output of [structural_variable_selection.ipynb](structural_variable_selection.ipynb) filtered strictly on selected Stage-1 variables.
  - `clark_county_transactions_cleaned_2005_2019.csv` (`548,011` rows × `57` cols): exploratory full-column transaction file generated by `data/analysis/archive/02_clean_and_prepare_data.py`.
- **Tracked Tract-Level Stage-2 Panels (generated via `data/analysis/archive/02_clean_and_prepare_data.py`):**
  1. `tract_cross_section_2015_2019.csv` (`478` tracts; `461` tracts $\ge 30$ sales)
  2. `tract_annual_panel_2005_2019.csv` (`7,108` tract-year rows)
  3. `tract_dynamic_panel_2010_2019_acs_merged.csv` (`4,753` tract-year rows)
  4. `tract_dynamic_panel_2012_2019_balanced_min10.csv` (`3,520` rows; `440` tracts × `8` years)
  5. `tract_dynamic_panel_2012_2019_balanced_min20.csv` (`3,208` rows; `401` tracts × `8` years)
