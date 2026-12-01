"""Download 2005-2019 LEHD/LODES7 RAC and WAC data for Clark County, NV (FIPS 32003).

We aggregate residence- and workplace-area job counts to the common tract geography.
"""

# %% 1. Setup and configuration
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd

from config import DATA_MGMT_DIR as ROOT_DIR, LODES_DIR, ACS_CSV
RAW_DIR = ROOT_DIR / "data" / "raw" / "lodes"
LODES_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://lehd.ces.census.gov/data/lodes/LODES7/nv"
CLARK_COUNTY_FIPS = "32003"
YEARS = range(2005, 2020)

CORE_COLS = [
    "C000",
    "CA01", "CA02", "CA03",
    "CE01", "CE02", "CE03",
    *[f"CNS{i:02d}" for i in range(1, 21)],
]
# Race, ethnicity, education, and sex columns in LODES7 RAC/WAC are populated starting in 2009.
POST2009_DEMO_COLS = [
    "CR01", "CR02", "CR03", "CR04", "CR05", "CR07",
    "CT01", "CT02",
    "CD01", "CD02", "CD03", "CD04",
    "CS01", "CS02",
]


def download_and_aggregate_year(kind: str, year: int) -> pd.DataFrame:
    """Download one LODES7 state block file, filter to Clark County, and aggregate to 2010 tracts."""
    geo_col = "h_geocode" if kind == "rac" else "w_geocode"
    fname = f"nv_{kind}_S000_JT00_{year}.csv.gz"
    raw_path = RAW_DIR / fname
    if not raw_path.exists():
        url = f"{BASE_URL}/{kind}/{fname}"
        urlretrieve(url, raw_path)

    df = pd.read_csv(raw_path, dtype={geo_col: str})
    df = df.loc[df[geo_col].str.startswith(CLARK_COUNTY_FIPS)].copy()
    df["GEOID"] = df[geo_col].str.slice(0, 11)
    df["local_tract_candidate"] = df[geo_col].str.slice(5, 11).astype(int)

    sum_cols = CORE_COLS + POST2009_DEMO_COLS
    tract_df = (
        df.groupby(["GEOID", "local_tract_candidate"], as_index=False)[sum_cols]
        .sum()
    )
    if year < 2009:
        tract_df[POST2009_DEMO_COLS] = np.nan

    tract_df["year"] = year
    rename_map = {c: f"{kind}_{c}" for c in sum_cols}
    return tract_df.rename(columns=rename_map)


# %% 2. Download 2005-2019 RAC and WAC files and aggregate to Clark County 2010 tracts
RAW_DIR.mkdir(parents=True, exist_ok=True)
rac_frames, wac_frames = [], []

for year in YEARS:
    rac_yr = download_and_aggregate_year("rac", year)
    wac_yr = download_and_aggregate_year("wac", year)
    rac_frames.append(rac_yr)
    wac_frames.append(wac_yr)
    print(f"[LODES7 {year}] RAC tracts={len(rac_yr)} jobs={int(rac_yr['rac_C000'].sum()):,} | WAC tracts={len(wac_yr)} jobs={int(wac_yr['wac_C000'].sum()):,}")

rac_all = pd.concat(rac_frames, ignore_index=True)
wac_all = pd.concat(wac_frames, ignore_index=True)

# %% 3. Merge RAC + WAC onto full Clark County 2010 tract grid (487 tracts x 15 years)
# Use the official 487 Clark County 2010-vintage tracts from harmonized ACS when present.
acs_ref_path = ACS_CSV
if acs_ref_path.exists():
    acs_ref = pd.read_csv(acs_ref_path, dtype={"GEOID": str})[["GEOID", "local_tract_candidate"]].drop_duplicates()
    grid = (
        acs_ref.assign(_k=1)
        .merge(pd.DataFrame({"year": list(YEARS), "_k": 1}), on="_k")
        .drop(columns="_k")
    )
else:
    all_tracts = pd.concat([
        rac_all[["GEOID", "local_tract_candidate"]],
        wac_all[["GEOID", "local_tract_candidate"]],
    ]).drop_duplicates()
    grid = (
        all_tracts.assign(_k=1)
        .merge(pd.DataFrame({"year": list(YEARS), "_k": 1}), on="_k")
        .drop(columns="_k")
    )

panel = (
    grid.merge(rac_all, on=["GEOID", "local_tract_candidate", "year"], how="left")
    .merge(wac_all, on=["GEOID", "local_tract_candidate", "year"], how="left")
)

# Fill unobserved core tract-year job counts with 0 (while keeping pre-2009 demographic cols as NaN)
for prefix in ("rac", "wac"):
    core_prefixed = [f"{prefix}_{c}" for c in CORE_COLS]
    panel[core_prefixed] = panel[core_prefixed].fillna(0).astype(int)

# %% 4. Construct clean analytical rates and shares
derived = {}
for prefix in ("rac", "wac"):
    tot = panel[f"{prefix}_C000"].replace(0, np.nan)
    derived[f"{prefix}_total_jobs"] = panel[f"{prefix}_C000"]
    derived[f"{prefix}_log_total_jobs"] = np.log1p(panel[f"{prefix}_C000"])

    # Age composition (available 2005-2019)
    derived[f"{prefix}_age_under30_share"] = 100.0 * panel[f"{prefix}_CA01"] / tot
    derived[f"{prefix}_age_30_54_share"] = 100.0 * panel[f"{prefix}_CA02"] / tot
    derived[f"{prefix}_age_55plus_share"] = 100.0 * panel[f"{prefix}_CA03"] / tot

    # Monthly earnings tiers: <=$1,250 (CE01), $1,251-$3,333 (CE02), >$3,333 (CE03) (available 2005-2019)
    derived[f"{prefix}_earn_low_share"] = 100.0 * panel[f"{prefix}_CE01"] / tot
    derived[f"{prefix}_earn_mid_share"] = 100.0 * panel[f"{prefix}_CE02"] / tot
    derived[f"{prefix}_earn_high_share"] = 100.0 * panel[f"{prefix}_CE03"] / tot

    # Key Las Vegas NAICS sector shares (available 2005-2019)
    derived[f"{prefix}_construction_share"] = 100.0 * panel[f"{prefix}_CNS04"] / tot
    derived[f"{prefix}_retail_share"] = 100.0 * panel[f"{prefix}_CNS07"] / tot
    derived[f"{prefix}_finance_re_share"] = 100.0 * (panel[f"{prefix}_CNS10"] + panel[f"{prefix}_CNS11"]) / tot
    derived[f"{prefix}_prof_services_share"] = 100.0 * (panel[f"{prefix}_CNS12"] + panel[f"{prefix}_CNS13"] + panel[f"{prefix}_CNS14"]) / tot
    derived[f"{prefix}_edu_health_share"] = 100.0 * (panel[f"{prefix}_CNS15"] + panel[f"{prefix}_CNS16"]) / tot
    derived[f"{prefix}_hospitality_share"] = 100.0 * (panel[f"{prefix}_CNS17"] + panel[f"{prefix}_CNS18"]) / tot
    derived[f"{prefix}_public_admin_share"] = 100.0 * panel[f"{prefix}_CNS20"] / tot

    # We use the age-30+ education universe, not jobs across all ages (LODES 7.5, p. 7).
    education_total = panel[[f"{prefix}_CD{i:02d}" for i in range(1, 5)]].sum(axis=1, min_count=4).replace(0, np.nan)
    derived[f"{prefix}_bachelors_or_higher_share"] = 100.0 * panel[f"{prefix}_CD04"] / education_total

# Workplace-to-resident jobs ratio (employment center vs. bedroom community)
derived["wac_to_rac_jobs_ratio"] = panel["wac_C000"] / panel["rac_C000"].replace(0, np.nan)
panel = pd.concat([panel, pd.DataFrame(derived, index=panel.index)], axis=1)

panel = panel.sort_values(["GEOID", "year"]).reset_index(drop=True)
out_path = LODES_DIR / "lodes7_clark_county_tract_2005_2019.csv"
panel.to_csv(out_path, index=False)
print(f"\nSaved {len(panel):,} tract-year rows ({panel['GEOID'].nunique()} tracts x {panel['year'].nunique()} years, {panel.shape[1]} cols) to {out_path.name}")
