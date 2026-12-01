"""We prepare the selected transaction sample shared by diagnostics and Figure 1.

Run from the repository root: python data/scripts/prepare_clean_data.py
We filter only selected attributes; unused columns cannot remove a transaction.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from config import RAW_CSV_PATH, TRANSACTIONS_CSV, TYPE_STORIES_GROUP_MAP, DATA_MGMT_DIR


def prepare_transactions(raw_path: Path = RAW_CSV_PATH):
    """Return the 2005-2019 selected sample and sequential attrition table."""
    # 1. Load raw data keeping ONLY columns needed for the selected specification
    selected_raw_cols = [
        "DAY", "MONTH", "YEAR", "PRICE", "POINT_X", "POINT_Y", "ZIP", "CENSUSTRACT",
        "RFIRSTFLOORSQFT", "RSECONDFLOORSQFT", "RABOVESECONDSQFT",
        "REFFECYEARBUILT", "RQUALITYCLASS", "RTYPESTORIES",
        "RGRGSQFT", "RBATHROOMSFULL", "RBATHROOMSHALF", "RBEDROOMS",
    ]
    df_raw = pd.read_csv(raw_path, usecols=selected_raw_cols)
    n_raw = len(df_raw)
    df_sel = df_raw[selected_raw_cols].copy()

    # 2. Restrict to 2005-2019 (only 34 sparse transactions exist across 1996-2004)
    df_2005 = df_sel.loc[df_sel["YEAR"].between(2005, 2019)].copy()

    # 3. Clean anomalies strictly on selected structural columns
    df_floors = df_2005.loc[(df_2005["RSECONDFLOORSQFT"] >= 0) & (df_2005["RABOVESECONDSQFT"] >= 0)].copy()
    df_clean = df_floors.loc[(df_floors["RBATHROOMSFULL"] % 1) == 0].copy().reset_index(drop=True)

    attrition = pd.DataFrame([
        {"Step": 0, "Filter": "Raw input (Clark_County_no_missing_values.csv)", "Rows": n_raw, "Dropped": 0, "Pct_of_Raw": 100.0},
        {"Step": 1, "Filter": "Keep selected raw columns only", "Rows": len(df_sel), "Dropped": 0, "Pct_of_Raw": 100.0},
        {"Step": 2, "Filter": "Restrict to 2005-2019", "Rows": len(df_2005), "Dropped": len(df_sel) - len(df_2005), "Pct_of_Raw": 100.0 * len(df_2005) / n_raw},
        {"Step": 3, "Filter": "Drop negative upper-floor areas (RSECONDFLOORSQFT < 0, RABOVESECONDSQFT < 0)", "Rows": len(df_floors), "Dropped": len(df_2005) - len(df_floors), "Pct_of_Raw": 100.0 * len(df_floors) / n_raw},
        {"Step": 4, "Filter": "Drop coding anomalies on selected vars (fractional RBATHROOMSFULL)", "Rows": len(df_clean), "Dropped": len(df_floors) - len(df_clean), "Pct_of_Raw": 100.0 * len(df_clean) / n_raw},
    ])
    print("=== Transaction Data Cleaning Attrition ===")
    print(attrition.to_string(index=False))

    # We retain the original column name for compatibility: the flag is a timing mismatch,
    # not evidence of a documented renovation after sale.
    # 4. Construct derived features on the final 2005-2019 sample
    df_clean["year_month"] = df_clean["YEAR"].astype(int).astype(str) + "-" + df_clean["MONTH"].astype(int).astype(str).str.zfill(2)
    df_clean["log_price"] = np.log(df_clean["PRICE"])
    df_clean["effective_age"] = np.maximum(0, df_clean["YEAR"] - df_clean["REFFECYEARBUILT"])
    df_clean["effective_age_centered"] = df_clean["effective_age"] - df_clean["effective_age"].mean()
    df_clean["effective_age_centered_sq"] = df_clean["effective_age_centered"] ** 2
    df_clean["post_sale_renovated_flag"] = (df_clean["REFFECYEARBUILT"] > df_clean["YEAR"]).astype(int)
    df_clean["story_type_group"] = df_clean["RTYPESTORIES"].map(TYPE_STORIES_GROUP_MAP).fillna("other")

    final_cols = [
        "DAY", "MONTH", "YEAR", "year_month", "PRICE", "log_price",
        "POINT_X", "POINT_Y", "ZIP", "CENSUSTRACT",
        "RFIRSTFLOORSQFT", "RSECONDFLOORSQFT", "RABOVESECONDSQFT",
        "effective_age", "effective_age_centered", "effective_age_centered_sq", "post_sale_renovated_flag",
        "RQUALITYCLASS", "RTYPESTORIES", "story_type_group",
        "RGRGSQFT", "RBATHROOMSFULL", "RBATHROOMSHALF", "RBEDROOMS",
    ]
    df_clean = df_clean[final_cols]

    # Integrity checks
    assert int(df_clean.isna().sum().sum()) == 0, "Unexpected missing values in df_clean"
    assert (df_clean["PRICE"] > 0).all() and df_clean["MONTH"].between(1, 12).all()
    print(f"\nClean transaction dataset ready: {df_clean.shape[0]:,} rows x {df_clean.shape[1]} cols | 0 NAs")
    print(f"Distinct Census tracts: {df_clean['CENSUSTRACT'].nunique()} | Year range: {df_clean['YEAR'].min()}-{df_clean['YEAR'].max()}")
    print(f"post_sale_renovated_flag = 1: {int(df_clean['post_sale_renovated_flag'].sum()):,} rows ({100 * df_clean['post_sale_renovated_flag'].mean():.2f}%)")
    return df_clean, attrition


def main():
    frame, attrition = prepare_transactions()
    TRANSACTIONS_CSV.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(TRANSACTIONS_CSV, index=False)
    report_dir = DATA_MGMT_DIR / "data" / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    attrition.to_csv(report_dir / "transaction_attrition.csv", index=False)
    manifest = {
        "source": str(RAW_CSV_PATH.relative_to(DATA_MGMT_DIR)).replace("\\", "/"),
        "source_sha256": hashlib.sha256(RAW_CSV_PATH.read_bytes()).hexdigest(),
        "output": str(TRANSACTIONS_CSV.relative_to(DATA_MGMT_DIR)).replace("\\", "/"),
        "output_sha256": hashlib.sha256(TRANSACTIONS_CSV.read_bytes()).hexdigest(),
        "rows": len(frame), "columns": list(frame.columns),
        "years": [int(frame.YEAR.min()), int(frame.YEAR.max())],
        "tracts": int(frame.CENSUSTRACT.nunique()),
        "note": "post_sale_renovated_flag records effective year built > sale year; it does not establish renovation timing.",
    }
    (report_dir / "clean_data_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    print(f"Saved {TRANSACTIONS_CSV.name}; provenance and attrition are in data/reports.")


if __name__ == "__main__":
    main()
