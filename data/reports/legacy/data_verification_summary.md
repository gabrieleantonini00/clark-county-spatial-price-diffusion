# Automated Data Verification & Integrity Audit Report

**Generated UTC:** `2026-11-13T22:41:57.152820+00:00`

## 1. Cryptographic File Integrity (SHA-256)

| File | Exists | Size (Bytes) | Size Match | SHA-256 Match | SHA-256 Digest |
|---|---|---:|---|---|---|
| `Clark_County_no_missing_values.csv` | Yes | 66,648,755 | `True` | `True` | `7CB0C070FCCDCD21...` |

## 2. Dataset Dimensions, Scope & CRS

- **Rows x Columns:** `549,704 x 29` (15,941,416 cells)
- **Valid Sale Dates:** `549,704` (`1996-09-06` to `2019-11-15`)
- **Active Period (2005-2019):** `549,670` rows (only `34` rows in 1996-2004)
- **Price Range (Nominal USD):** `$2,400` to `$9,500,000` (Median: `$246,051`, Mean: `$276,748.38`)
- **Geographic Coverage:** Clark County, NV (`72` ZIP codes, `478` Census tracts)
- **Coordinate Reference System:** `EPSG:3421 (NAD83 State Plane Nevada East, FIPS 2701, US Survey Feet)`

## 3. Missing Values Verification (Structural vs. Genuine)

- **Total `NA` Cells:** `565,906` (`3.5499%` of all cells)
- **Complete Cases (All 29 Columns):** `14,522` rows (`2.6418%`) -> Naive listwise deletion loses `97.3582%` of the sample.
- **Rows with Genuine NAs (Excluding `RCONVADDSQFT` & `RGRGTYPE`):** `1,442` rows (`0.2623%`)
- **Garage Verification (`RGRGTYPE = NA` <-> `RGRGSQFT = 0`):** `50,940 / 50,940` (`100.0%`) have `RGRGSQFT == 0`.

| Variable | `NA` Count | % of Rows | Classification |
|---|---:|---:|---|
| `RSUBFLOOR` | 49 | 0.0089% | Genuine Missing |
| `RROOF` | 82 | 0.0149% | Genuine Missing |
| `RHEATINGTYPE` | 1,182 | 0.2150% | Genuine Missing |
| `RCOOLINGTYPE` | 402 | 0.0731% | Genuine Missing |
| `RTOTALROOMS` | 5 | 0.0009% | Genuine Missing |
| `RCONVADDSQFT` | 513,246 | 93.3677% | Structural / Not Applicable |
| `RGRGTYPE` | 50,940 | 9.2668% | Structural / Not Applicable |

## 4. Anomalies & Snapshot Diagnostics

- **Post-Sale Renovation Snapshot Cases (`REFFECYEARBUILT > YEAR`):** `20,248` rows (max `REFFECYEARBUILT` = `2020`)
- **Negative `RSECONDFLOORSQFT`:** `7` rows
- **Negative `RABOVESECONDSQFT`:** `67` rows
- **Undocumented `RSUBFLOOR = 12`:** `31` rows
- **Fractional `RBATHROOMSFULL = 2.5`:** `2` rows
- **Garage Type Code with `RGRGSQFT = 0`:** `14` rows

## 5. Census Bureau ACS & TIGER/Line 2019 Linkage

- **Official Clark County Tracts (2010 Vintage):** `487`
- **Matched Property Dataset Tracts:** `478 / 478` (`100.00%`)
- **Unmatched Property Tracts:** `0`
- **2010 Census Tract Vintage Confirmed:** `True`
