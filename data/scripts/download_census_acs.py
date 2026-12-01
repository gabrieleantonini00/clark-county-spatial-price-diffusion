"""Download 2010-2019 US Census ACS 5-Year tract data for Clark County, NV.

We retrieve annual ACS five-year vintages and construct tract-level rates.
"""

# %% 1. Setup and API configuration
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

from config import DATA_MGMT_DIR as ROOT_DIR, CENSUS_DIR, CENSUS_RAW_DIR as RAW_DIR
CENSUS_DIR.mkdir(parents=True, exist_ok=True)

# Read private API key from .env.census (never committed to Git)
key_file = next(p for p in [ROOT_DIR / ".env.census", ROOT_DIR.parent / ".env.census"] if p.exists())
API_KEY = dict(line.split("=", 1) for line in key_file.read_text().splitlines() if "=" in line)["CENSUS_API_KEY"].strip()

# Official Census variable code -> readable column name
VARIABLES = {
    "B01003_001E": "total_population_estimate",
    "B19013_001E": "median_household_income_estimate",
    "B23025_003E": "civilian_labor_force_estimate",
    "B23025_005E": "unemployed_estimate",
    "B17001_001E": "poverty_universe_estimate",
    "B17001_002E": "below_poverty_estimate",
    "B15003_001E": "education_population_25_plus_estimate",
    "B15003_022E": "bachelors_degree_estimate",
    "B15003_023E": "masters_degree_estimate",
    "B15003_024E": "professional_degree_estimate",
    "B15003_025E": "doctorate_degree_estimate",
    "B25001_001E": "housing_units_estimate",
    "B25002_003E": "vacant_housing_units_estimate",
    "B25003_002E": "owner_occupied_units_estimate",
    "B25003_003E": "renter_occupied_units_estimate",
    "B25064_001E": "median_gross_rent_estimate",
    "B25077_001E": "median_home_value_estimate",
}

# %% 2. Download ACS 5-year tables (2010-2019) from Census API
RAW_DIR.mkdir(parents=True, exist_ok=True)
tables = []

for year in range(2010, 2020):
    base = f"https://api.census.gov/data/{year}/acs/acs5"
    # Check which variables exist in this year (e.g., B15003 starts in 2012)
    available = json.load(urlopen(f"{base}/variables.json?key={API_KEY}", timeout=60))["variables"]
    cols = [c for c in VARIABLES if c in available]

    url = f"{base}?get=NAME,{','.join(cols)}&for=tract:*&in=state:32%20county:003&key={API_KEY}"
    rows = json.load(urlopen(url, timeout=60))
    df = pd.DataFrame(rows[1:], columns=rows[0]).rename(columns=VARIABLES)

    # Convert to numbers and replace negative Census missing codes (e.g. -666666666) with NaN
    for col in VARIABLES.values():
        df[col] = pd.to_numeric(df.get(col, np.nan), errors="coerce")
        df.loc[df[col] < 0, col] = np.nan

    df["acs_vintage_year"] = year
    df["GEOID"] = df["state"] + df["county"] + df["tract"]
    df["local_tract_candidate"] = df["tract"].astype(int)
    df = df.sort_values("GEOID").reset_index(drop=True)
    df.to_csv(RAW_DIR / f"acs5_{year}_clark_county_tract.csv", index=False)
    tables.append(df)
    print(f"[ACS {year}] Downloaded {len(df)} tracts")

# %% 3. Compute percentage rates and save harmonized 2010-2019 CSV
panel = pd.concat(tables, ignore_index=True)

panel["unemployment_rate"] = 100 * panel["unemployed_estimate"] / panel["civilian_labor_force_estimate"]
panel["poverty_rate"] = 100 * panel["below_poverty_estimate"] / panel["poverty_universe_estimate"]
deg = panel[["bachelors_degree_estimate", "masters_degree_estimate", "professional_degree_estimate", "doctorate_degree_estimate"]].sum(axis=1, min_count=4)
panel["bachelors_or_higher_share"] = 100 * deg / panel["education_population_25_plus_estimate"]
panel["vacancy_rate"] = 100 * panel["vacant_housing_units_estimate"] / panel["housing_units_estimate"]
occupied = panel["owner_occupied_units_estimate"] + panel["renter_occupied_units_estimate"]
panel["owner_occupancy_rate"] = 100 * panel["owner_occupied_units_estimate"] / occupied

out_path = CENSUS_DIR / "acs5_clark_county_tract_2010_2019_harmonized.csv"
panel.to_csv(out_path, index=False)
print(f"Saved {len(panel):,} rows ({panel['GEOID'].nunique()} tracts) to {out_path.name}")
