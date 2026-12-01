"""Central configuration, file paths, codebooks, and expected checksums.

Defines paths, coordinate reference systems, and official Clark County Assessor
(`AORes`) codebooks for the data management and cleaning pipeline.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Directory structure
# ---------------------------------------------------------------------------
PACKAGE_DIR = Path(__file__).resolve().parent
DATA_MGMT_DIR = PACKAGE_DIR.parents[1]
PROJECT_ROOT = DATA_MGMT_DIR.parent

RAW_DATA_DIR = DATA_MGMT_DIR / "data" / "raw" / "assessor"
RAW_CSV_PATH = RAW_DATA_DIR / "Clark_County_no_missing_values.csv"

# We separate downloaded files from harmonized Census tables.
CENSUS_DIR = DATA_MGMT_DIR / "data" / "clean" / "acs"
CENSUS_RAW_DIR = DATA_MGMT_DIR / "data" / "raw" / "acs"
TIGER_DIR = DATA_MGMT_DIR / "data" / "raw" / "tiger"

# We isolate earlier exploratory products from the current clean data.
OUTPUT_DIR = DATA_MGMT_DIR / "data"
CLEAN_DATA_DIR = OUTPUT_DIR / "clean" / "legacy"
REPORTS_DIR = OUTPUT_DIR / "reports" / "legacy"
TRANSACTIONS_CSV = OUTPUT_DIR / "clean" / "transactions_2005_2019.csv"
ACS_CSV = CENSUS_DIR / "acs5_clark_county_tract_2010_2019_harmonized.csv"
LODES_DIR = OUTPUT_DIR / "clean" / "lodes"
LODES_CSV = LODES_DIR / "lodes7_clark_county_tract_2005_2019.csv"

# ---------------------------------------------------------------------------
# File verification constants
# ---------------------------------------------------------------------------
EXPECTED_FILES = {
    "Clark_County_no_missing_values.csv": {
        "path": RAW_CSV_PATH,
        "rel_path": "data/raw/assessor/Clark_County_no_missing_values.csv",
        "size_bytes": 66_648_755,
        "sha256": "7CB0C070FCCDCD2174A078E9B122CCC3C2246FA890B36CAEF77FBE9A2AEB2B03",
        "expected_rows": 549_704,
        "expected_cols": 29,
    },
}

# ---------------------------------------------------------------------------
# Geographic & CRS constants
# ---------------------------------------------------------------------------
STATE_FIPS = "32"               # Nevada
COUNTY_FIPS = "003"             # Clark County
PROPERTY_CRS = "EPSG:3421"      # NAD83 State Plane Nevada East (FIPS 2701, US Survey Feet)
TIGER_NATIVE_CRS = "EPSG:4269"  # NAD83 geographic coordinates
EXPECTED_CLARK_TRACTS_2010_VINTAGE = 487
EXPECTED_PROPERTY_TRACTS = 478
EXPECTED_PROPERTY_ZIPS = 72

# ---------------------------------------------------------------------------
# Official Clark County Assessor Codebooks (AORes)
# ---------------------------------------------------------------------------
QUALITY_CLASS_MAP = {
    10: "Low",
    15: "Low-Fair",
    20: "Fair",
    25: "Fair-Average",
    30: "Average",
    35: "Average-Good",
    40: "Good",
    45: "Good-Very Good",
    50: "Very Good",
    55: "Very Good-Excellent",
    60: "Excellent",
    65: "Excellent Plus",
    71: "Exceptional/Low",
    72: "Exceptional/Fair",
    73: "Exceptional/Average",
    74: "Exceptional/Good",
    75: "Exceptional/Very Good",
    76: "Exceptional/Excellent",
}

TYPE_STORIES_MAP = {
    1: "One Story",
    2: "Two Story",
    3: "Three Story",
    4: "Split Level",
    5: "1.5 Story (Finished 2nd)",
    6: "1.5 Story (Unfinished 2nd)",
    7: "One Story Duplex",
    8: "Two Story Duplex",
    9: "Triplex",
    10: "Fourplex",
    11: "Townhome / 1 Story Attached",
    12: "Townhome / 2 Story Attached",
    13: "Townhome / 3 Story Attached",
    14: "Condo / 1 Story Multi-Family",
    17: "Manufactured Housing",
}

# Consolidated structural story groups to prevent dummy proliferation in sparse cells
TYPE_STORIES_GROUP_MAP = {
    1: "one_story_detached",
    2: "two_plus_story_detached",
    3: "two_plus_story_detached",
    5: "two_plus_story_detached",
    6: "two_plus_story_detached",
    4: "split_level",
    7: "duplex_multifamily",
    8: "duplex_multifamily",
    9: "duplex_multifamily",
    10: "duplex_multifamily",
    14: "duplex_multifamily",
    11: "townhome_attached",
    12: "townhome_attached",
    13: "townhome_attached",
    17: "manufactured",
}

SUBFLOOR_MAP = {
    1: "Concrete Slab",
    2: "Wood Subfloor",
}

EXTERIOR_WALLS_MAP = {
    1: "Frame-Stucco",
    2: "Frame-Siding/Shingle",
    3: "Frame-Brick Veneer",
    4: "Masonry-Common Brick",
    5: "Masonry-Face Brick/Stone",
    6: "Masonry-CB/CBS, HV Stone",
    7: "Masonry-Stucco",
    8: "Masonry-Slump Block",
    9: "Ribbed Aluminum (Manufactured)",
    10: "Aluminum Siding (Manufactured)",
}

ROOF_MAP = {
    1: "Composition Shingle",
    2: "Built-Up",
    3: "Wood Shingle",
    4: "Wood Shake",
    5: "Concrete Tile",
    6: "Clay Tile/Slate",
    7: "Copper",
    8: "Metal",
    9: "Elastomeric/Rubber",
}

# Consolidated roof material groups
ROOF_GROUP_MAP = {
    1: "comp_shingle",
    2: "built_up_flat",
    3: "wood_metal_other",
    4: "wood_metal_other",
    5: "tile_slate",
    6: "tile_slate",
    7: "wood_metal_other",
    8: "wood_metal_other",
    9: "wood_metal_other",
}

HEATING_TYPE_MAP = {
    0: "None",
    1: "Forced Air",
    2: "Floor/Wall Furnace",
}

COOLING_TYPE_MAP = {
    0: "None",
    1: "Central AC",
    2: "Central Evaporative",
    3: "Miscellaneous / Specialty",
}

GARAGE_TYPE_MAP = {
    "BGS": "Basement Garage",
    "BSG": "Basement Garage",
    "GAB": "Attached Garage (Built-up/Comp Shingle)",
    "GAC": "Attached Garage (Clay Tile)",
    "GAM": "Attached Garage (Metal)",
    "GAT": "Attached Garage (Tile)",
    "GAW": "Attached Garage (Wood/Shingle)",
    "GBI": "Built-in Garage",
    "GDB": "Detached Garage (Built-up/Comp Shingle)",
    "GDM": "Detached Garage (Metal)",
    "GDT": "Detached Garage (Tile)",
    "GDW": "Detached Garage (Wood/Shingle)",
    "GMB": "Multiple Garages (Built-up/Comp Shingle)",
}
