# U.S. Census Bureau ACS 5-Year & TIGER/Line Tract Data

## 1. American Community Survey (ACS) 5-Year Detailed Tables (2010–2019)

Retrieved programmatically via *data/scripts/download_census_acs.py* from the [U.S. Census Bureau Data API](https://www.census.gov/data/developers/data-sets/acs-5year.html) for Clark County, Nevada (state FIPS *32*, county FIPS *003*) and saved directly to *data/clean/acs/acs5_clark_county_tract_2010_2019_harmonized.csv* (with annual files in *data/raw/acs/*). Authentication uses a local key stored in *.env.census* (excluded from version control).

### Vintage Alignment with Property Tracts
- **2010–2019 Vintages (2010 Census Boundaries):** Cover 487 official Census tracts in Clark County. All 478 distinct *CENSUSTRACT* codes observed in the residential property dataset match the 2010-vintage Census tract codes (100.0% match). The 9 tracts without residential sales (*2207, 2302, 2303, 2603, 2605, 2810, 2995, 6700, 7800*) correspond to commercial corridors, industrial zones, and military installations.

### Extracted ACS Tables and Derived Rates

| Census Table ID | Variable Alias | Description |
| :--- | :--- | :--- |
| *B01003_001* | *total_population_estimate* | Total population |
| *B19013_001* | *median_household_income_estimate* | Median household income (nominal USD) |
| *B23025_003, 005* | *unemployment_rate* | Civilian unemployment rate (%) |
| *B17001_001–002* | *poverty_rate* | Share of population below poverty level (%) |
| *B15003_001, 022–025* | *bachelors_or_higher_share* | Share of population aged 25+ with a bachelor's degree or higher (%) |
| *B25001_001, B25002_003* | *vacancy_rate* | Housing unit vacancy rate (%) |
| *B25003_002–003* | *owner_occupancy_rate* | Owner-occupied share of occupied housing units (%) |
| *B25064_001* | *median_gross_rent_estimate* | Median gross rent (nominal USD) |
| *B25077_001* | *median_home_value_estimate* | Median owner-occupied housing value (nominal USD) |

---

## 2. TIGER/Line Census Tract Geometries (2019)

Retrieved and processed via *data/scripts/download_census_tiger.py* from the [2019 U.S. Census TIGER/Line Shapefile Archive](https://www2.census.gov/geo/tiger/TIGER2019/TRACT/tl_2019_32_tract.zip) into *data/raw/tiger/*:
- **clark_county_tracts_2019_nad83.gpkg:** 487 Clark County tract polygons in native geographic coordinates (EPSG:4269).
- **clark_county_tracts_2019_epsg3421.gpkg:** Reprojected to NAD83 State Plane Nevada East (EPSG:3421, US survey feet) for direct alignment with *POINT_X* and *POINT_Y* in the property dataset, polygon contiguity matrices, and choropleth maps.
