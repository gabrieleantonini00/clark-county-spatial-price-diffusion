"""Step 02: Data Cleaning, Feature Engineering, and First-Stage Hedonic Estimation.

Operations:
- Drops `RCONVADDSQFT` (93.37% structural NA) and `RGRGTYPE` (9.27% NA,
  100% corresponding to `RGRGSQFT == 0`), retaining continuous `RGRGSQFT`.
- Filters to the active sample period 2005-2019 (removing 34 sparse 1996-2004 rows).
- Removes genuine missing values (1,442 rows = 0.26%) and coding anomalies
  (negative floor areas, undocumented `RSUBFLOOR = 12`, fractional `RBATHROOMSFULL`,
  and `RTOTALROOMS == 0`), retaining 548,011 clean transactions (99.69% of raw sample).
- Constructs chronological `year_month` keys, `effective_age = YEAR - REFFECYEARBUILT`,
  age/era cohorts, consolidated `RTYPESTORIES` and `RROOF` groups, and HVAC indicators.
- Estimates first-stage hedonic regressions (with and without Census tract fixed effects)
  to construct quality-adjusted local price indices alongside raw transaction prices.
- Exports clean transaction-level, cross-sectional tract-level (2015-2019), and
  dynamic tract-year panel (2005-2019 & 2010-2019) datasets merged with ACS & TIGER.
"""

# %% ==========================================================================
# SECTION 1: Libraries, directories, and codebook mappings
# =============================================================================
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse.linalg import lsqr

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from config import (
    CENSUS_DIR,
    CLEAN_DATA_DIR,
    RAW_CSV_PATH,
    REPORTS_DIR,
    ROOF_GROUP_MAP,
    TIGER_DIR,
    TYPE_STORIES_GROUP_MAP,
)


# %% ==========================================================================
# SECTION 2: Sequential cleaning and feature engineering
# =============================================================================
def clean_transactions(df_raw):
    """Apply sequential sample filters and construct structural and temporal variables."""
    attrition = []

    def record_step(step_name, frame, note):
        prev_rows = attrition[-1]["rows_remaining"] if attrition else len(frame)
        dropped = prev_rows - len(frame)
        attrition.append(
            {
                "step": step_name,
                "rows_remaining": int(len(frame)),
                "rows_dropped": int(dropped),
                "pct_of_raw": round(100.0 * len(frame) / len(df_raw), 4),
                "note": note,
            }
        )

    df = df_raw.copy()
    record_step(
        "0_raw_input",
        df,
        "Raw Clark County Assessor dataset (AOSales + AO_XY + AORes)",
    )

    # 1. Drop structural NA columns (RCONVADDSQFT and RGRGTYPE)
    df = df.drop(columns=["RCONVADDSQFT", "RGRGTYPE"])
    record_step(
        "1_drop_structural_na_columns",
        df,
        "Dropped columns RCONVADDSQFT (93.37% NA) and RGRGTYPE (9.27% NA, captured by RGRGSQFT)",
    )

    # 2. Restrict to active temporal coverage 2005-2019
    df = df.loc[df["YEAR"].between(2005, 2019)].copy()
    record_step(
        "2_active_period_2005_2019",
        df,
        "Restricted to active sample window 2005-2019 (1996-2004 has only 34 sales)",
    )

    # 3. Drop genuine missing values in remaining variables
    genuine_na_cols = ["RHEATINGTYPE", "RCOOLINGTYPE", "RROOF", "RSUBFLOOR", "RTOTALROOMS"]
    df = df.dropna(subset=genuine_na_cols).copy()
    record_step(
        "3_drop_genuine_missing_rows",
        df,
        "Removed rows with genuine NAs in heating, cooling, roof, subfloor, or total rooms",
    )

    # 4. Remove negative floor square footage anomalies
    df = df.loc[(df["RSECONDFLOORSQFT"] >= 0) & (df["RABOVESECONDSQFT"] >= 0)].copy()
    record_step(
        "4_remove_negative_sqft",
        df,
        "Removed records with negative RSECONDFLOORSQFT (7) or RABOVESECONDSQFT (67)",
    )

    # 5. Remove undocumented subfloor code (12), fractional full baths (2.5), and zero rooms
    valid_mask = (
        df["RSUBFLOOR"].isin([1, 2])
        & ((df["RBATHROOMSFULL"] % 1) == 0)
        & (df["RTOTALROOMS"] > 0)
    )
    df = df.loc[valid_mask].copy()
    record_step(
        "5_remove_coding_anomalies",
        df,
        "Removed undocumented RSUBFLOOR=12 (31), fractional RBATHROOMSFULL=2.5 (2), and RTOTALROOMS=0",
    )

    # -----------------------------------------------------------------------
    # Feature Engineering
    # -----------------------------------------------------------------------
    int_cols = [
        "DAY",
        "MONTH",
        "YEAR",
        "ZIP",
        "CENSUSTRACT",
        "REFFECYEARBUILT",
        "RQUALITYCLASS",
        "RTYPESTORIES",
        "RSUBFLOOR",
        "REXTERIORWALLS",
        "RROOF",
        "RHEATINGTYPE",
        "RCOOLINGTYPE",
        "RTOTALROOMS",
        "RBEDROOMS",
        "RBATHROOMSFULL",
        "RBATHROOMSHALF",
    ]
    for col in int_cols:
        df[col] = df[col].astype(int)

    df["sale_date"] = pd.to_datetime(
        df[["YEAR", "MONTH", "DAY"]].rename(
            columns={"YEAR": "year", "MONTH": "month", "DAY": "day"}
        )
    )
    df["year_month"] = (
        df["YEAR"].astype(str) + "-" + df["MONTH"].astype(str).str.zfill(2)
    )
    df["year_month_num"] = df["YEAR"] * 100 + df["MONTH"]

    df["log_price"] = np.log(df["PRICE"])
    df["total_living_sqft"] = (
        df["RFIRSTFLOORSQFT"] + df["RSECONDFLOORSQFT"] + df["RABOVESECONDSQFT"]
    )
    df["log_first_floor_sqft"] = np.log(df["RFIRSTFLOORSQFT"])
    df["log_total_living_sqft"] = np.log(df["total_living_sqft"])
    df["price_per_sqft"] = df["PRICE"] / df["total_living_sqft"]
    df["log_price_per_sqft"] = np.log(df["price_per_sqft"])

    df["effective_age_raw"] = df["YEAR"] - df["REFFECYEARBUILT"]
    df["post_sale_renovated_flag"] = (df["REFFECYEARBUILT"] > df["YEAR"]).astype(int)
    df["effective_age"] = np.maximum(0, df["effective_age_raw"])
    df["effective_age_sq"] = df["effective_age"] ** 2

    df["age_band"] = pd.cut(
        df["effective_age"],
        bins=[-1, 3, 5, 10, 20, 40, 200],
        labels=["0_3_yr", "4_5_yr", "6_10_yr", "11_20_yr", "21_40_yr", "41plus_yr"],
    ).astype(str)

    df["era_band"] = pd.cut(
        df["REFFECYEARBUILT"],
        bins=[1899, 1979, 1989, 1999, 2009, 2025],
        labels=["pre_1980", "1980s", "1990s", "2000s", "2010s"],
    ).astype(str)

    df["story_type_group"] = df["RTYPESTORIES"].map(TYPE_STORIES_GROUP_MAP).fillna("other")
    df["roof_group"] = df["RROOF"].map(ROOF_GROUP_MAP).fillna("wood_metal_other")
    df["has_ac"] = df["RCOOLINGTYPE"].isin([1, 2]).astype(int)
    df["central_ac"] = (df["RCOOLINGTYPE"] == 1).astype(int)
    df["evaporative_ac"] = (df["RCOOLINGTYPE"] == 2).astype(int)
    df["has_heating"] = (df["RHEATINGTYPE"] > 0).astype(int)
    df["has_garage"] = (df["RGRGSQFT"] > 0).astype(int)
    df["has_carport"] = (df["RCARPORTSQFT"] > 0).astype(int)
    df["has_basement"] = (df["RBASEMENTSQFT"] > 0).astype(int)
    df["wood_subfloor"] = (df["RSUBFLOOR"] == 2).astype(int)

    df["crisis_regime"] = np.select(
        [
            df["YEAR"].between(2005, 2006),
            df["YEAR"].between(2007, 2009),
            df["YEAR"].between(2010, 2012),
            df["YEAR"] >= 2013,
        ],
        ["boom_2005_2006", "crash_2007_2009", "trough_2010_2012", "recovery_2013_2019"],
        default="other",
    )

    df = df.reset_index(drop=True)
    return df, attrition


# %% ==========================================================================
# SECTION 3: First-stage hedonic OLS regressions (Models H1 and H2)
# =============================================================================
def fit_first_stage_hedonics(df):
    """Estimate baseline transaction-level hedonic models (with and without Tract FE)."""
    y = df["log_price"].to_numpy(dtype=float)
    y_mean = float(y.mean())
    tss = float(np.sum((y - y_mean) ** 2))

    cont_cols = [
        "RQUALITYCLASS",
        "RFIRSTFLOORSQFT",
        "RSECONDFLOORSQFT",
        "RABOVESECONDSQFT",
        "RBASEMENTSQFT",
        "RGRGSQFT",
        "RCARPORTSQFT",
        "RTOTALROOMS",
        "RBEDROOMS",
        "RBATHROOMSFULL",
        "RBATHROOMSHALF",
        "effective_age",
        "effective_age_sq",
        "has_ac",
        "evaporative_ac",
        "has_heating",
        "wood_subfloor",
    ]
    X_cont = sparse.csr_matrix(
        (df[cont_cols].to_numpy(dtype=float) - df[cont_cols].mean().to_numpy())
        / df[cont_cols].std().replace(0, 1).to_numpy()
    )

    story_dummies = pd.get_dummies(df["story_type_group"], prefix="story", drop_first=True, dtype=float)
    roof_dummies = pd.get_dummies(df["roof_group"], prefix="roof", drop_first=True, dtype=float)
    era_dummies = pd.get_dummies(df["era_band"], prefix="era", drop_first=True, dtype=float)
    ym_dummies = pd.get_dummies(df["year_month"], prefix="ym", drop_first=True, dtype=float)

    X_base = sparse.hstack(
        [
            sparse.csr_matrix(np.ones((len(df), 1))),
            X_cont,
            sparse.csr_matrix(story_dummies.to_numpy()),
            sparse.csr_matrix(roof_dummies.to_numpy()),
            sparse.csr_matrix(era_dummies.to_numpy()),
            sparse.csr_matrix(ym_dummies.to_numpy()),
        ],
        format="csr",
    )

    # Model H1: Structural characteristics + Year x Month FE (no Tract FE)
    sol_h1 = lsqr(X_base, y, atol=1e-10, btol=1e-10, iter_lim=2000)
    beta_h1 = sol_h1[0]
    fitted_h1 = X_base @ beta_h1
    resid_h1 = y - fitted_h1
    r2_h1 = 1.0 - float(np.sum(resid_h1**2)) / tss

    # Model H2: Structural characteristics + Year x Month FE + Census Tract FE
    tract_dummies = pd.get_dummies(df["CENSUSTRACT"], prefix="tract", drop_first=True, dtype=float)
    X_full = sparse.hstack([X_base, sparse.csr_matrix(tract_dummies.to_numpy())], format="csr")
    sol_h2 = lsqr(X_full, y, atol=1e-10, btol=1e-10, iter_lim=2000)
    beta_h2 = sol_h2[0]
    fitted_h2 = X_full @ beta_h2
    resid_h2 = y - fitted_h2
    r2_h2 = 1.0 - float(np.sum(resid_h2**2)) / tss

    n_struct = 1 + len(cont_cols) + story_dummies.shape[1] + roof_dummies.shape[1] + era_dummies.shape[1]
    X_struct_only = X_full[:, 1:n_struct]
    struct_means = np.asarray(X_struct_only.mean(axis=0)).ravel()
    structural_component = (X_struct_only @ beta_h2[1:n_struct]) - float(struct_means @ beta_h2[1:n_struct])

    df = df.copy()
    df["hedonic_resid_no_tract_fe"] = resid_h1
    df["hedonic_resid_with_tract_fe"] = resid_h2
    df["log_price_quality_adjusted"] = y - structural_component
    df["price_quality_adjusted"] = np.exp(df["log_price_quality_adjusted"])

    diagnostics = {
        "model_h1_no_tract_fe": {
            "description": "Structural controls + Year x Month FE (without Census Tract FE)",
            "n_obs": int(len(df)),
            "n_parameters": int(X_base.shape[1]),
            "r2": round(r2_h1, 4),
            "rmse": round(float(np.sqrt(np.mean(resid_h1**2))), 4),
        },
        "model_h2_with_tract_fe": {
            "description": "Structural controls + Year x Month FE + Census Tract FE",
            "n_obs": int(len(df)),
            "n_parameters": int(X_full.shape[1]),
            "r2": round(r2_h2, 4),
            "rmse": round(float(np.sqrt(np.mean(resid_h2**2))), 4),
        },
    }
    return df, diagnostics


# %% ==========================================================================
# SECTION 4: Build tract-level cross-section and balanced panel datasets
# =============================================================================
def filter_balanced_panel(panel, start_year, end_year, min_transactions):
    """Return a strictly balanced tract-year panel meeting a minimum annual sales threshold."""
    expected_years = end_year - start_year + 1
    sub = panel.loc[panel["YEAR"].between(start_year, end_year)].copy()
    tract_stats = sub.groupby("CENSUSTRACT").agg(
        n_years=("YEAR", "nunique"),
        min_tx=("transactions", "min"),
    )
    eligible_tracts = tract_stats.index[
        (tract_stats["n_years"] == expected_years)
        & (tract_stats["min_tx"] >= min_transactions)
    ]
    return (
        sub.loc[sub["CENSUSTRACT"].isin(eligible_tracts)]
        .sort_values(["CENSUSTRACT", "YEAR"])
        .reset_index(drop=True)
    )


def build_tract_datasets(df):
    """Construct cross-sectional (2015-2019), annual, and balanced tract datasets with ACS & TIGER."""
    acs_path = CENSUS_DIR / "acs5_clark_county_tract_2010_2019_harmonized.csv"
    tiger_path = TIGER_DIR / "clark_county_tracts_2019_epsg3421.gpkg"

    acs = pd.read_csv(acs_path)
    tracts_gdf = gpd.read_file(tiger_path)
    tracts_gdf["tract_centroid_x"] = tracts_gdf.geometry.centroid.x
    tracts_gdf["tract_centroid_y"] = tracts_gdf.geometry.centroid.y
    tracts_gdf["tract_area_sq_miles"] = tracts_gdf.geometry.area / (5280.0**2)
    geom_meta = pd.DataFrame(
        tracts_gdf[
            [
                "GEOID",
                "local_tract_candidate",
                "tract_centroid_x",
                "tract_centroid_y",
                "tract_area_sq_miles",
            ]
        ]
    )

    df_cs = df.loc[df["YEAR"].between(2015, 2019)].copy()
    tract_cs = (
        df_cs.groupby("CENSUSTRACT", as_index=False)
        .agg(
            transactions=("PRICE", "size"),
            price_median=("PRICE", "median"),
            price_mean=("PRICE", "mean"),
            log_price_median=("log_price", "median"),
            log_price_mean=("log_price", "mean"),
            log_price_quality_adj_mean=("log_price_quality_adjusted", "mean"),
            price_quality_adj_median=("price_quality_adjusted", "median"),
            hedonic_resid_no_tract_fe_mean=("hedonic_resid_no_tract_fe", "mean"),
            point_x_median=("POINT_X", "median"),
            point_y_median=("POINT_Y", "median"),
            quality_mean=("RQUALITYCLASS", "mean"),
            effective_age_mean=("effective_age", "mean"),
            effective_year_built_mean=("REFFECYEARBUILT", "mean"),
            first_floor_sqft_mean=("RFIRSTFLOORSQFT", "mean"),
            second_floor_sqft_mean=("RSECONDFLOORSQFT", "mean"),
            total_living_sqft_mean=("total_living_sqft", "mean"),
            log_first_floor_sqft_mean=("log_first_floor_sqft", "mean"),
            log_total_living_sqft_mean=("log_total_living_sqft", "mean"),
            garage_sqft_mean=("RGRGSQFT", "mean"),
            rooms_mean=("RTOTALROOMS", "mean"),
            bedrooms_mean=("RBEDROOMS", "mean"),
            bathrooms_full_mean=("RBATHROOMSFULL", "mean"),
            has_ac_share=("has_ac", "mean"),
            has_garage_share=("has_garage", "mean"),
        )
    )
    acs_2019 = acs.loc[acs["acs_vintage_year"] == 2019].copy()
    tract_cs = tract_cs.merge(
        geom_meta, left_on="CENSUSTRACT", right_on="local_tract_candidate", how="left"
    ).merge(
        acs_2019[
            [
                "local_tract_candidate",
                "total_population_estimate",
                "median_household_income_estimate",
                "unemployment_rate",
                "poverty_rate",
                "bachelors_or_higher_share",
                "vacancy_rate",
                "owner_occupancy_rate",
                "median_home_value_estimate",
                "median_gross_rent_estimate",
            ]
        ],
        on="local_tract_candidate",
        how="left",
    )

    tract_year = (
        df.groupby(["CENSUSTRACT", "YEAR"], as_index=False)
        .agg(
            transactions=("PRICE", "size"),
            price_median=("PRICE", "median"),
            price_mean=("PRICE", "mean"),
            log_price_median=("log_price", "median"),
            log_price_mean=("log_price", "mean"),
            log_price_quality_adj_mean=("log_price_quality_adjusted", "mean"),
            price_quality_adj_median=("price_quality_adjusted", "median"),
            price_quality_adj_mean=("price_quality_adjusted", "mean"),
            hedonic_resid_with_tract_fe_mean=("hedonic_resid_with_tract_fe", "mean"),
            quality_mean=("RQUALITYCLASS", "mean"),
            effective_age_mean=("effective_age", "mean"),
            effective_year_built_mean=("REFFECYEARBUILT", "mean"),
            log_first_floor_sqft_mean=("log_first_floor_sqft", "mean"),
            log_total_living_sqft_mean=("log_total_living_sqft", "mean"),
            garage_sqft_mean=("RGRGSQFT", "mean"),
            rooms_mean=("RTOTALROOMS", "mean"),
            bedrooms_mean=("RBEDROOMS", "mean"),
            bathrooms_full_mean=("RBATHROOMSFULL", "mean"),
            has_ac_share=("has_ac", "mean"),
        )
        .sort_values(["CENSUSTRACT", "YEAR"])
        .reset_index(drop=True)
    )

    tract_year["price_median_next"] = tract_year.groupby("CENSUSTRACT")["price_median"].shift(-1)
    tract_year["price_quality_adj_mean_next"] = tract_year.groupby("CENSUSTRACT")[
        "price_quality_adj_mean"
    ].shift(-1)
    tract_year["year_next"] = tract_year.groupby("CENSUSTRACT")["YEAR"].shift(-1)

    consecutive = tract_year["year_next"] == (tract_year["YEAR"] + 1)
    tract_year["growth_raw_median"] = np.where(
        consecutive,
        (tract_year["price_median_next"] - tract_year["price_median"]) / tract_year["price_median"],
        np.nan,
    )
    tract_year["growth_hedonic_quality_adj"] = np.where(
        consecutive,
        (tract_year["price_quality_adj_mean_next"] - tract_year["price_quality_adj_mean"])
        / tract_year["price_quality_adj_mean"],
        np.nan,
    )

    for comp_col in [
        "log_first_floor_sqft_mean",
        "log_total_living_sqft_mean",
        "bathrooms_full_mean",
        "bedrooms_mean",
        "effective_year_built_mean",
        "effective_age_mean",
        "garage_sqft_mean",
        "quality_mean",
    ]:
        next_val = tract_year.groupby("CENSUSTRACT")[comp_col].shift(-1)
        tract_year[f"delta_{comp_col}"] = np.where(consecutive, next_val - tract_year[comp_col], np.nan)

    tract_year = tract_year.merge(
        geom_meta, left_on="CENSUSTRACT", right_on="local_tract_candidate", how="left"
    ).merge(
        acs[
            [
                "acs_vintage_year",
                "local_tract_candidate",
                "total_population_estimate",
                "median_household_income_estimate",
                "unemployment_rate",
                "poverty_rate",
                "bachelors_or_higher_share",
                "vacancy_rate",
                "owner_occupancy_rate",
                "median_home_value_estimate",
                "median_gross_rent_estimate",
            ]
        ],
        left_on=["CENSUSTRACT", "YEAR"],
        right_on=["local_tract_candidate", "acs_vintage_year"],
        how="left",
        suffixes=("", "_acs"),
    )

    panel_2010_2019 = tract_year.loc[tract_year["YEAR"].between(2010, 2019)].copy()
    balanced_2012_2019_min10 = filter_balanced_panel(panel_2010_2019, 2012, 2019, min_transactions=10)
    balanced_2012_2019_min20 = filter_balanced_panel(panel_2010_2019, 2012, 2019, min_transactions=20)

    CLEAN_DATA_DIR.mkdir(parents=True, exist_ok=True)
    cs_path = CLEAN_DATA_DIR / "tract_cross_section_2015_2019.csv"
    panel_all_path = CLEAN_DATA_DIR / "tract_annual_panel_2005_2019.csv"
    panel_acs_path = CLEAN_DATA_DIR / "tract_dynamic_panel_2010_2019_acs_merged.csv"
    bal10_path = CLEAN_DATA_DIR / "tract_dynamic_panel_2012_2019_balanced_min10.csv"
    bal20_path = CLEAN_DATA_DIR / "tract_dynamic_panel_2012_2019_balanced_min20.csv"

    tract_cs.to_csv(cs_path, index=False)
    tract_year.to_csv(panel_all_path, index=False)
    panel_2010_2019.to_csv(panel_acs_path, index=False)
    balanced_2012_2019_min10.to_csv(bal10_path, index=False)
    balanced_2012_2019_min20.to_csv(bal20_path, index=False)

    return {
        "cross_section_2015_2019": {
            "path": "data/clean/legacy/tract_cross_section_2015_2019.csv",
            "tracts_total": int(len(tract_cs)),
            "tracts_ge_30_sales": int((tract_cs["transactions"] >= 30).sum()),
            "transactions_total": int(tract_cs["transactions"].sum()),
        },
        "annual_panel_2005_2019": {
            "path": "data/clean/legacy/tract_annual_panel_2005_2019.csv",
            "tract_year_obs": int(len(tract_year)),
            "distinct_tracts": int(tract_year["CENSUSTRACT"].nunique()),
        },
        "dynamic_panel_2010_2019_acs": {
            "path": "data/clean/legacy/tract_dynamic_panel_2010_2019_acs_merged.csv",
            "tract_year_obs": int(len(panel_2010_2019)),
            "distinct_tracts": int(panel_2010_2019["CENSUSTRACT"].nunique()),
        },
        "balanced_panel_2012_2019_min10": {
            "path": "data/clean/legacy/tract_dynamic_panel_2012_2019_balanced_min10.csv",
            "tract_year_obs": int(len(balanced_2012_2019_min10)),
            "distinct_tracts": int(balanced_2012_2019_min10["CENSUSTRACT"].nunique()),
            "annual_transitions": int(len(balanced_2012_2019_min10) - balanced_2012_2019_min10["CENSUSTRACT"].nunique()),
        },
        "balanced_panel_2012_2019_min20": {
            "path": "data/clean/legacy/tract_dynamic_panel_2012_2019_balanced_min20.csv",
            "tract_year_obs": int(len(balanced_2012_2019_min20)),
            "distinct_tracts": int(balanced_2012_2019_min20["CENSUSTRACT"].nunique()),
            "annual_transitions": int(len(balanced_2012_2019_min20) - balanced_2012_2019_min20["CENSUSTRACT"].nunique()),
        },
    }


# %% ==========================================================================
# SECTION 5: Write Markdown summary report (cleaning_and_hedonic_summary.md)
# =============================================================================
def write_markdown_summary(attrition, hedonic_diag, df_clean, tract_outputs, out_path):
    """Write human-readable cleaning, hedonic OLS, and dataset summary in Markdown."""
    lines = [
        "# Data Cleaning, Hedonic Benchmark & Output Summary",
        "",
        f"**Generated UTC:** `{datetime.now(timezone.utc).isoformat()}`",
        "",
        "## 1. Sequential Sample Attrition",
        "",
        "| Step | Filter | Remaining Rows | Dropped | % of Raw |",
        "|---|---|---:|---:|---:|",
    ]
    for s in attrition:
        lines.append(
            f"| `{s['step']}` | {s['note']} | {s['rows_remaining']:,} | "
            f"{s['rows_dropped']:,} | {s['pct_of_raw']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 2. First-Stage Hedonic OLS Benchmark",
            "",
            "| Model | Specification | Obs | Parameters | R² | RMSE |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for key, m in hedonic_diag.items():
        lines.append(
            f"| `{key}` | {m['description']} | {m['n_obs']:,} | "
            f"{m['n_parameters']:,} | {m['r2']:.4f} | {m['rmse']:.4f} |"
        )

    lines.extend(
        [
            "",
            "## 3. Output Datasets",
            "",
            f"- **Cleaned transactions (local only):** `data/clean/legacy/clark_county_transactions_cleaned_2005_2019.csv` ({len(df_clean):,} rows x {df_clean.shape[1]} cols)",
        ]
    )
    for key, info in tract_outputs.items():
        meta = ", ".join(
            f"{k}: {v:,}" if isinstance(v, int) else f"{k}: {v}"
            for k, v in info.items()
            if k != "path"
        )
        lines.append(f"- **`{key}`:** `{info['path']}` ({meta})")
    lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")


# %% ==========================================================================
# SECTION 6: Execute full cleaning and panel generation pipeline
# =============================================================================
CLEAN_DATA_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

print("1. Loading raw property dataset...")
df_raw = pd.read_csv(RAW_CSV_PATH, na_values=["NA", "N/A", ".", ""])

print("2. Cleaning transactions and engineering features...")
df_clean, attrition = clean_transactions(df_raw)

print("3. Estimating first-stage hedonic regressions (Model H1 & Model H2)...")
df_clean, hedonic_diag = fit_first_stage_hedonics(df_clean)
print(
    f"   Model H1 R2 = {hedonic_diag['model_h1_no_tract_fe']['r2']:.4f} | "
    f"Model H2 R2 = {hedonic_diag['model_h2_with_tract_fe']['r2']:.4f}"
)

clean_csv_path = CLEAN_DATA_DIR / "clark_county_transactions_cleaned_2005_2019.csv"
print(f"4. Saving cleaned transaction dataset ({len(df_clean):,} rows) to {clean_csv_path.name}...")
df_clean.to_csv(clean_csv_path, index=False)

print("5. Building tract-level cross-sectional and balanced panel datasets with ACS & TIGER...")
tract_outputs = build_tract_datasets(df_clean)

summary_md_path = REPORTS_DIR / "cleaning_and_hedonic_summary.md"
write_markdown_summary(attrition, hedonic_diag, df_clean, tract_outputs, summary_md_path)
print(f"Pipeline complete. Summary saved to: {summary_md_path}")
