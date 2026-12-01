# Raw Property Transactions — Clark County Assessor Data

## 1. Provenance and Construction

The primary residential transaction file (*Clark_County_no_missing_values.csv*, stored locally in this folder and excluded from Git) is constructed from three administrative tables published by the [Clark County Assessor's Office](https://www.clarkcountynv.gov/government/assessor/datafiles), linked by parcel number (*STRAP*):

- **AOSales:** Residential sale dates (*DAY*, *MONTH*, *YEAR*) and nominal transaction prices (*PRICE*). Restricted to qualified arm's-length residential sales (*STRAP_MATCH = 1*) with \$1,000 < *PRICE* < \$10,000,000, excluding foreclosures, non-arm's-length transfers, condominiums, and commercial parcels.
- **AO_XY:** Parcel point coordinates (*POINT_X*, *POINT_Y*) projected in NAD83 State Plane Nevada East (EPSG:3421, FIPS 2701, US survey feet), postal code (*ZIP*), and Census tract identifier (*CENSUSTRACT*).
- **AORes:** Structural and physical building attributes (*REFFECYEARBUILT*, *RQUALITYCLASS*, *RTYPESTORIES*, *RSUBFLOOR*, *REXTERIORWALLS*, *RROOF*, *RHEATINGTYPE*, *RCOOLINGTYPE*, floor square footages, room counts, and garage/carport areas).

> **Important Data Limitation (Late-2019 Snapshot Merge):** While *AOSales* records historical transactions from `2005–2019` (plus `34` earlier sales), the *AORes* building characteristics come from a **single administrative snapshot pulled in late 2019** and merged by parcel ID (*STRAP*). If a property was renovated, expanded, or modified *after* its sale date, the recorded structural attributes reflect its **2019 state** rather than its exact physical condition at the time of sale. This is directly visible in **`20,248` transactions** (`3.68%` of raw rows) where `REFFECYEARBUILT > YEAR` (up to `2020`).

---

## 2. File Integrity and Summary Diagnostics

 Verified automatically by *data/scripts/verify_and_audit_data.py*:

| Property | Value |
| :--- | :--- |
| File name | *Clark_County_no_missing_values.csv* |
| File size | 66,648,755 bytes |
| SHA-256 digest | *7CB0C070FCCDCD2174A078E9B122CCC3C2246FA890B36CAEF77FBE9A2AEB2B03* |
| Dimensions | 549,704 rows × 29 columns (15,941,416 cells) |
| Date range | 1996-09-06 to 2019-11-15 (549,670 rows in active window 2005–2019; 34 rows in 1996–2004) |
| Price range (USD) | \$2,400 to \$9,500,000 (Median: \$246,051; Mean: \$276,748.38) |
| Spatial coverage | Clark County, NV — 72 ZIP codes and 478 Census tracts (EPSG:3421) |

---

## 3. Missing-Value Structure

Out of 15,941,416 total cells, 565,906 cells (3.55%) are recorded as *NA*. Naive listwise deletion across all 29 columns would retain only 14,522 rows (2.64%), discarding 97.36% of the dataset.

| Variable | Missing (*NA*) Count | Share of Rows | Technical Classification |
| :--- | ---: | ---: | :--- |
| *RCONVADDSQFT* | 513,246 | 93.37% | **Structural NA:** no converted addition |
| *RGRGTYPE* | 50,940 | 9.27% | **Structural NA:** 100.0% (50,940 / 50,940) have *RGRGSQFT = 0* |
| *RHEATINGTYPE* | 1,182 | 0.22% | Genuine missing record |
| *RCOOLINGTYPE* | 402 | 0.07% | Genuine missing record |
| *RROOF* | 82 | 0.01% | Genuine missing record |
| *RSUBFLOOR* | 49 | 0.01% | Genuine missing record |
| *RTOTALROOMS* | 5 | <0.01% | Genuine missing record |

Nearly all missing values (99.69%) occur in two structural columns:
1. *RCONVADDSQFT* (converted addition square footage), which is missing whenever a dwelling has no converted addition (93.37% of properties).
2. *RGRGTYPE* (categorical garage type code), which is missing for 50,940 properties; every single one of these 50,940 records has continuous garage area *RGRGSQFT = 0*.

Dropping *RCONVADDSQFT* and *RGRGTYPE* while retaining continuous *RGRGSQFT* preserves 548,262 complete observations (99.74% of the raw dataset), with only 1,442 rows (0.26%) containing genuine missing values.
