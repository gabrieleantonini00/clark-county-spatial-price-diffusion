# ACS Covariates and TIGER/Line Geometry

## American Community Survey

The [ACS downloader](../../scripts/download_census_acs.py) retrieves 2010–2019 ACS five-year detailed-table estimates from the [Census API](https://www.census.gov/data/developers/data-sets/acs-5year.html) for Clark County, Nevada, FIPS 32003.

The [harmonized table](acs5_clark_county_tract_2010_2019_harmonized.csv) uses 2010 Census tract geography. Its 487 official tracts include all 478 tract codes in the residential transaction source. Annual extracts remain in the local *data/raw/acs/* directory. The API key is read from *.env.census*, excluded from version control.

| ACS table | Measure |
|---|---|
| B01003 | Population |
| B19013 | Median household income |
| B23025 | Unemployment rate |
| B17001 | Poverty rate |
| B15003 | Bachelor's degree or higher share |
| B25001 and B25002 | Housing vacancy rate |
| B25003 | Owner-occupancy rate |
| B25064 | Median gross rent |
| B25077 | Median owner-occupied housing value |

Rates are expressed as percentages. Income, rent and housing values are nominal dollar estimates. ACS five-year estimates have overlapping reference periods.

## Tract Geometry

The [TIGER/Line downloader](../../scripts/download_census_tiger.py) filters the [2019 Nevada tract shapefile](https://www2.census.gov/geo/tiger/TIGER2019/TRACT/tl_2019_32_tract.zip) to Clark County and writes two local files.

| File in *data/raw/tiger/* | Coordinate system |
|---|---|
| *clark\_county\_tracts\_2019\_nad83.gpkg* | NAD83 geographic, EPSG:4269 |
| *clark\_county\_tracts\_2019\_epsg3421.gpkg* | NAD83 State Plane Nevada East, EPSG:3421, US survey feet |

The projected geometry matches the property coordinates and is used to construct Queen contiguity. Raw downloads and geometry files are generated locally.
