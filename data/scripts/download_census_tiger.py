"""Download and reproject 2019 TIGER/Line Census tract geometries for Clark County, NV.

We retrieve tract boundaries and export the coordinate systems used in the analysis.
"""

# %% 1. Setup paths
import zipfile
from pathlib import Path
from urllib.request import urlretrieve

import geopandas as gpd

from config import TIGER_DIR
ZIP_PATH = TIGER_DIR / "tl_2019_32_tract.zip"
EXTRACT_DIR = TIGER_DIR / "tl_2019_32_tract"
TIGER_URL = "https://www2.census.gov/geo/tiger/TIGER2019/TRACT/tl_2019_32_tract.zip"

# %% 2. Download and extract Nevada shapefile
TIGER_DIR.mkdir(parents=True, exist_ok=True)
if not ZIP_PATH.exists():
    print("Downloading TIGER/Line shapefile...")
    urlretrieve(TIGER_URL, ZIP_PATH)

with zipfile.ZipFile(ZIP_PATH) as zf:
    zf.extractall(EXTRACT_DIR)

# %% 3. Filter Clark County (FIPS 003) and export in NAD83 and EPSG:3421
nevada = gpd.read_file(next(EXTRACT_DIR.glob("*.shp")))
clark = nevada[nevada["COUNTYFP"].astype(str).str.zfill(3) == "003"].copy()
assert len(clark) == 487, f"Expected 487 tracts, found {len(clark)}"

clark["local_tract_candidate"] = clark["TRACTCE"].astype(int)
clark = clark.sort_values("GEOID").reset_index(drop=True)

clark.to_file(TIGER_DIR / "clark_county_tracts_2019_nad83.gpkg", layer="tracts", driver="GPKG")
clark.to_crs("EPSG:3421").to_file(TIGER_DIR / "clark_county_tracts_2019_epsg3421.gpkg", layer="tracts", driver="GPKG")
print(f"[TIGER 2019] Saved {len(clark)} Clark County tracts (NAD83 and EPSG:3421).")
