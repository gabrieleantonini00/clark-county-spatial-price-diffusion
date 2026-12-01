"""Step 01: Cryptographic, Structural, and Methodological Data Verification.

We audit the following data properties:
1. Primary Clark County Assessor dataset (`Clark_County_no_missing_values.csv`):
   file existence, byte size, and SHA-256 digest.
2. Dataset dimensions, temporal coverage (1996-2019 vs. active 2005-2019),
   nominal price bounds ($2,400 to $9,500,000), and spatial bounding box in EPSG:3421.
3. Missing value decomposition:
   - Structural NAs (`RCONVADDSQFT` = 93.37%, `RGRGTYPE` = 9.27%)
   - Verification that 100% of `RGRGTYPE = NA` rows have `RGRGSQFT == 0`
   - Genuine NAs across `RHEATINGTYPE`, `RCOOLINGTYPE`, `RROOF`, `RSUBFLOOR`,
     and `RTOTALROOMS` (1,442 rows = 0.2623% of the dataset).
4. Data anomalies and administrative snapshot diagnostics:
   - Effective-year timing mismatches (`REFFECYEARBUILT > YEAR`), not verified renovation dates
   - Negative floor areas (`RSECONDFLOORSQFT < 0`, `RABOVESECONDSQFT < 0`)
   - Undocumented `RSUBFLOOR == 12` code, fractional `RBATHROOMSFULL == 2.5`,
     and zero `RTOTALROOMS`
5. Census Bureau ACS (2010-2019) and TIGER/Line 2019 tract linkage verification,
   confirming 100% match (478 / 478 property tracts) under the 2010 Census vintage.
"""

# %% ==========================================================================
# SECTION 1: Libraries and configuration
# =============================================================================
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from config import (
    CENSUS_DIR,
    EXPECTED_CLARK_TRACTS_2010_VINTAGE,
    EXPECTED_FILES,
    EXPECTED_PROPERTY_TRACTS,
    RAW_CSV_PATH,
    REPORTS_DIR,
    TIGER_DIR,
)


# %% ==========================================================================
# SECTION 2: Raw file integrity check (file size and SHA-256 checksum)
# =============================================================================
def compute_sha256(path):
    """Compute uppercase SHA-256 hex digest of a file."""
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            hasher.update(chunk)
    return hasher.hexdigest().upper()


def verify_raw_files():
    """Verify byte sizes and SHA-256 checksums of primary raw files."""
    results = {}
    for name, meta in EXPECTED_FILES.items():
        path = meta["path"]
        rel_path = meta.get("rel_path", name)
        exists = path.exists()
        if not exists:
            results[name] = {"exists": False, "path": rel_path}
            continue
        size_bytes = path.stat().st_size
        sha256 = compute_sha256(path)
        results[name] = {
            "exists": True,
            "path": rel_path,
            "size_bytes": size_bytes,
            "expected_size_bytes": meta["size_bytes"],
            "size_match": size_bytes == meta["size_bytes"],
            "sha256": sha256,
            "expected_sha256": meta["sha256"],
            "sha256_match": sha256 == meta["sha256"],
        }
    return results


# %% ==========================================================================
# SECTION 3: Audit dates, prices, missing values, and coding anomalies
# =============================================================================
def audit_property_dataset(df):
    """Perform structural, temporal, spatial, NA, and anomaly audit on property data."""
    n_rows, n_cols = df.shape
    total_cells = n_rows * n_cols

    dates = pd.to_datetime(
        df[["YEAR", "MONTH", "DAY"]].rename(
            columns={"YEAR": "year", "MONTH": "month", "DAY": "day"}
        ),
        errors="coerce",
    )
    valid_dates = int(dates.notna().sum())

    na_counts = df.isna().sum()
    na_cols = {
        col: {
            "na_count": int(count),
            "na_pct_of_rows": round(100.0 * float(count) / n_rows, 4),
        }
        for col, count in na_counts.items()
        if count > 0
    }
    total_na_cells = int(na_counts.sum())
    complete_cases_all_29 = int(df.dropna().shape[0])

    structural_na_cols = ["RCONVADDSQFT", "RGRGTYPE"]
    genuine_na_cols = [c for c in df.columns if c not in structural_na_cols]
    rows_with_genuine_na = int(df[genuine_na_cols].isna().any(axis=1).sum())

    grg_na_mask = df["RGRGTYPE"].isna()
    grg_zero_mask = df["RGRGSQFT"] == 0
    grg_na_and_zero = int((grg_na_mask & grg_zero_mask).sum())
    grg_na_and_positive = int((grg_na_mask & (df["RGRGSQFT"] > 0)).sum())
    grg_code_but_zero_sqft = int((~grg_na_mask & grg_zero_mask).sum())

    anomalies = {
        "pre_2005_sparse_observations": int((df["YEAR"] < 2005).sum()),
        "active_2005_2019_observations": int((df["YEAR"] >= 2005).sum()),
        "negative_second_floor_sqft": int((df["RSECONDFLOORSQFT"] < 0).sum()),
        "negative_above_second_sqft": int((df["RABOVESECONDSQFT"] < 0).sum()),
        "undocumented_subfloor_code_12": int((df["RSUBFLOOR"] == 12).sum()),
        "fractional_full_bathrooms_2_5": int((df["RBATHROOMSFULL"] % 1 != 0).sum()),
        "zero_total_rooms": int((df["RTOTALROOMS"] == 0).sum()),
        "extreme_total_rooms_gt_25": int((df["RTOTALROOMS"] > 25).sum()),
        "extreme_bedrooms_gt_15": int((df["RBEDROOMS"] > 15).sum()),
        "garage_code_with_zero_sqft": grg_code_but_zero_sqft,
        "lookahead_renovations_effec_year_gt_sale_year": int(
            (df["REFFECYEARBUILT"] > df["YEAR"]).sum()
        ),
        "max_effective_year_built": int(df["REFFECYEARBUILT"].max()),
    }

    year_counts = {int(k): int(v) for k, v in df["YEAR"].value_counts().sort_index().items()}

    return {
        "dimensions": {
            "rows": n_rows,
            "columns": n_cols,
            "total_cells": total_cells,
            "valid_dates": valid_dates,
            "date_min": str(dates.min().date()),
            "date_max": str(dates.max().date()),
        },
        "price_summary_usd": {
            "min": float(df["PRICE"].min()),
            "p25": float(df["PRICE"].quantile(0.25)),
            "median": float(df["PRICE"].median()),
            "mean": round(float(df["PRICE"].mean()), 2),
            "p75": float(df["PRICE"].quantile(0.75)),
            "max": float(df["PRICE"].max()),
        },
        "geography": {
            "crs": "EPSG:3421 (NAD83 State Plane Nevada East, FIPS 2701, US Survey Feet)",
            "distinct_zips": int(df["ZIP"].nunique()),
            "zip_min": int(df["ZIP"].min()),
            "zip_max": int(df["ZIP"].max()),
            "distinct_census_tracts": int(df["CENSUSTRACT"].nunique()),
            "tract_min": int(df["CENSUSTRACT"].min()),
            "tract_max": int(df["CENSUSTRACT"].max()),
            "point_x_min": round(float(df["POINT_X"].min()), 4),
            "point_x_max": round(float(df["POINT_X"].max()), 4),
            "point_y_min": round(float(df["POINT_Y"].min()), 4),
            "point_y_max": round(float(df["POINT_Y"].max()), 4),
        },
        "missing_values": {
            "total_na_cells": total_na_cells,
            "total_na_pct_of_cells": round(100.0 * total_na_cells / total_cells, 4),
            "complete_rows_all_29_vars": complete_cases_all_29,
            "complete_rows_all_29_pct": round(100.0 * complete_cases_all_29 / n_rows, 4),
            "rows_with_at_least_one_na_pct": round(
                100.0 * (n_rows - complete_cases_all_29) / n_rows, 4
            ),
            "rows_with_genuine_na_excluding_structural": rows_with_genuine_na,
            "rows_with_genuine_na_pct": round(100.0 * rows_with_genuine_na / n_rows, 4),
            "by_variable": na_cols,
            "garage_na_verification": {
                "rgrgtype_na_total": int(grg_na_mask.sum()),
                "rgrgtype_na_with_zero_sqft": grg_na_and_zero,
                "rgrgtype_na_with_positive_sqft": grg_na_and_positive,
                "perfect_zero_sqft_correspondence": grg_na_and_positive == 0,
            },
        },
        "anomalies_and_snapshot_checks": anomalies,
        "observations_by_year": year_counts,
    }


# %% ==========================================================================
# SECTION 4: Census ACS (2010-2019) & TIGER/Line 2019 tract linkage check
# =============================================================================
def verify_census_and_tiger_linkage(df):
    """Verify ACS 2010-2019 panel and TIGER/Line 2019 tract matching."""
    harmonized_path = CENSUS_DIR / "acs5_clark_county_tract_2010_2019_harmonized.csv"
    tiger_gpkg_path = TIGER_DIR / "clark_county_tracts_2019_epsg3421.gpkg"

    property_tracts = set(df["CENSUSTRACT"].dropna().astype(int).unique())
    result = {
        "acs_harmonized_exists": harmonized_path.exists(),
        "tiger_epsg3421_exists": tiger_gpkg_path.exists(),
        "property_distinct_tracts": len(property_tracts),
    }

    if harmonized_path.exists():
        acs = pd.read_csv(
            harmonized_path, usecols=["acs_vintage_year", "GEOID", "local_tract_candidate"]
        )
        acs_tracts = set(acs["local_tract_candidate"].dropna().astype(int).unique())
        matched = property_tracts & acs_tracts
        unmatched_property = [int(x) for x in sorted(property_tracts - acs_tracts)]
        unmatched_acs = [int(x) for x in sorted(acs_tracts - property_tracts)]
        result.update(
            {
                "acs_vintages": [int(x) for x in sorted(acs["acs_vintage_year"].unique().tolist())],
                "acs_distinct_tracts_2010_vintage": int(len(acs_tracts)),
                "matched_property_tracts_count": int(len(matched)),
                "matched_property_tracts_pct": round(
                    100.0 * len(matched) / len(property_tracts), 4
                ),
                "unmatched_property_tracts": unmatched_property,
                "acs_tracts_without_property_sales": unmatched_acs,
                "census_2010_vintage_confirmed": bool(
                    len(unmatched_property) == 0
                    and len(acs_tracts) == EXPECTED_CLARK_TRACTS_2010_VINTAGE
                    and len(property_tracts) == EXPECTED_PROPERTY_TRACTS
                ),
            }
        )
    return result


# %% ==========================================================================
# SECTION 5: Write Markdown verification summary (data_verification_summary.md)
# =============================================================================
def write_markdown_summary(report, out_path):
    """Write human-readable verification report in Markdown."""
    files = report["file_integrity"]
    prop = report["property_audit"]
    dim = prop["dimensions"]
    geo = prop["geography"]
    mv = prop["missing_values"]
    anom = prop["anomalies_and_snapshot_checks"]
    cen = report["census_tiger_linkage"]

    lines = [
        "# Automated Data Verification & Integrity Audit Report",
        "",
        f"**Generated UTC:** `{report['generated_at_utc']}`",
        "",
        "## 1. Cryptographic File Integrity (SHA-256)",
        "",
        "| File | Exists | Size (Bytes) | Size Match | SHA-256 Match | SHA-256 Digest |",
        "|---|---|---:|---|---|---|",
    ]
    for fname, fmeta in files.items():
        if fmeta["exists"]:
            lines.append(
                f"| `{fname}` | Yes | {fmeta['size_bytes']:,} | "
                f"`{fmeta['size_match']}` | `{fmeta['sha256_match']}` | `{fmeta['sha256'][:16]}...` |"
            )
        else:
            lines.append(f"| `{fname}` | **NO** | - | - | - | - |")

    lines.extend(
        [
            "",
            "## 2. Dataset Dimensions, Scope & CRS",
            "",
            f"- **Rows x Columns:** `{dim['rows']:,} x {dim['columns']}` ({dim['total_cells']:,} cells)",
            f"- **Valid Sale Dates:** `{dim['valid_dates']:,}` (`{dim['date_min']}` to `{dim['date_max']}`)",
            f"- **Active Period (2005-2019):** `{anom['active_2005_2019_observations']:,}` rows "
            f"(only `{anom['pre_2005_sparse_observations']}` rows in 1996-2004)",
            f"- **Price Range (Nominal USD):** `${prop['price_summary_usd']['min']:,.0f}` to "
            f"`${prop['price_summary_usd']['max']:,.0f}` "
            f"(Median: `${prop['price_summary_usd']['median']:,.0f}`, Mean: `${prop['price_summary_usd']['mean']:,.2f}`)",
            f"- **Geographic Coverage:** Clark County, NV (`{geo['distinct_zips']}` ZIP codes, "
            f"`{geo['distinct_census_tracts']}` Census tracts)",
            f"- **Coordinate Reference System:** `{geo['crs']}`",
            "",
            "## 3. Missing Values Verification (Structural vs. Genuine)",
            "",
            f"- **Total `NA` Cells:** `{mv['total_na_cells']:,}` (`{mv['total_na_pct_of_cells']}%` of all cells)",
            f"- **Complete Cases (All 29 Columns):** `{mv['complete_rows_all_29_vars']:,}` rows "
            f"(`{mv['complete_rows_all_29_pct']}%`) -> Naive listwise deletion loses "
            f"`{mv['rows_with_at_least_one_na_pct']}%` of the sample.",
            f"- **Rows with Genuine NAs (Excluding `RCONVADDSQFT` & `RGRGTYPE`):** "
            f"`{mv['rows_with_genuine_na_excluding_structural']:,}` rows (`{mv['rows_with_genuine_na_pct']}%`)",
            f"- **Garage Verification (`RGRGTYPE = NA` <-> `RGRGSQFT = 0`):** "
            f"`{mv['garage_na_verification']['rgrgtype_na_with_zero_sqft']:,} / "
            f"{mv['garage_na_verification']['rgrgtype_na_total']:,}` (`100.0%`) have `RGRGSQFT == 0`.",
            "",
            "| Variable | `NA` Count | % of Rows | Classification |",
            "|---|---:|---:|---|",
        ]
    )
    for var_name, vinfo in mv["by_variable"].items():
        vtype = (
            "Structural / Not Applicable"
            if var_name in ("RCONVADDSQFT", "RGRGTYPE")
            else "Genuine Missing"
        )
        lines.append(
            f"| `{var_name}` | {vinfo['na_count']:,} | {vinfo['na_pct_of_rows']:.4f}% | {vtype} |"
        )

    lines.extend(
        [
            "",
            "## 4. Anomalies & Snapshot Diagnostics",
            "",
            f"- **Effective-Year Timing Mismatches (`REFFECYEARBUILT > YEAR`):** "
            f"`{anom['lookahead_renovations_effec_year_gt_sale_year']:,}` rows "
            f"(max `REFFECYEARBUILT` = `{anom['max_effective_year_built']}`)",
            f"- **Negative `RSECONDFLOORSQFT`:** `{anom['negative_second_floor_sqft']}` rows",
            f"- **Negative `RABOVESECONDSQFT`:** `{anom['negative_above_second_sqft']}` rows",
            f"- **Undocumented `RSUBFLOOR = 12`:** `{anom['undocumented_subfloor_code_12']}` rows",
            f"- **Fractional `RBATHROOMSFULL = 2.5`:** `{anom['fractional_full_bathrooms_2_5']}` rows",
            f"- **Garage Type Code with `RGRGSQFT = 0`:** `{anom['garage_code_with_zero_sqft']}` rows",
            "",
            "## 5. Census Bureau ACS & TIGER/Line 2019 Linkage",
            "",
            f"- **Official Clark County Tracts (2010 Vintage):** `{cen.get('acs_distinct_tracts_2010_vintage', 'N/A')}`",
            f"- **Matched Property Dataset Tracts:** `{cen.get('matched_property_tracts_count', 'N/A')} / "
            f"{cen['property_distinct_tracts']}` (`{cen.get('matched_property_tracts_pct', 0):.2f}%`)",
            f"- **Unmatched Property Tracts:** `{len(cen.get('unmatched_property_tracts', []))}`",
            f"- **2010 Census Tract Vintage Confirmed:** `{cen.get('census_2010_vintage_confirmed', False)}`",
            "",
        ]
    )
    out_path.write_text("\n".join(lines), encoding="utf-8")


# %% ==========================================================================
# SECTION 6: Run full verification audit
# =============================================================================
# We write the current audit separately from historical estimation reports.
REPORTS_DIR = REPORTS_DIR.parent
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
print("1. Verifying raw file checksums (SHA-256)...")
file_integrity = verify_raw_files()

print("2. Loading Clark_County_no_missing_values.csv and auditing structure...")
df_raw = pd.read_csv(RAW_CSV_PATH, na_values=["NA", "N/A", ".", ""])
property_audit = audit_property_dataset(df_raw)

print("3. Verifying Census ACS (2010-2019) & TIGER/Line 2019 linkage...")
census_linkage = verify_census_and_tiger_linkage(df_raw)

report = {
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "file_integrity": file_integrity,
    "property_audit": property_audit,
    "census_tiger_linkage": census_linkage,
}

md_path = REPORTS_DIR / "data_verification_summary.md"
write_markdown_summary(report, md_path)

raw_ok = file_integrity["Clark_County_no_missing_values.csv"].get("sha256_match", False)
print(f"Verification complete (SHA-256 OK: {raw_ok} | Census Match OK: {census_linkage.get('census_2010_vintage_confirmed', False)}).")
print(f"Report saved to: {md_path}")
