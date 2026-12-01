# Clark County Assessor Transactions

## Source and Coverage

The local source file *Clark\_County\_no\_missing\_values.csv* joins three administrative tables from the [Clark County Assessor](https://www.clarkcountynv.gov/government/assessor/datafiles) by parcel number, STRAP. The extract records qualified arm's-length residential sales.

| Table | Contents |
|---|---|
| AOSales | Residential sale dates and nominal transaction prices |
| AO_XY | Parcel coordinates, ZIP codes and Census tract identifiers |
| AORes | Building characteristics, effective year, quality, areas and room counts |

Coordinates use NAD83 State Plane Nevada East, EPSG:3421, in US survey feet. The residential extract covers 72 ZIP codes and 478 tract codes.

## Integrity

[Source verification](../../scripts/verify_and_audit_data.py) uses the following file properties.

| Property | Value |
|---|---|
| Size | 66,648,755 bytes |
| Dimensions | 549,704 rows and 29 columns |
| SHA-256 | *7cb0c070fccdcd2174a078e9b122ccc3c2246fa890b36caef77fbe9a2aeb2b03* |
| Sale dates | 6 September 1996 to 15 November 2019 |
| Rows in 2005–2019 | 549,670 |
| Earlier rows | 34 |

The [cleaning manifest](../../reports/clean_data_manifest.json) records the prepared transaction file and its checksum. Original transaction data are excluded from version control.

## Building Snapshot and Missing Values

Building characteristics come from a late-2019 administrative snapshot, while sale dates span earlier years. Attributes can therefore differ from their values at the sale date. In 20,248 source rows, recorded effective year exceeds sale year. The timing flag records this ordering and does not establish when a renovation occurred.

Most missing cells concern converted-addition area and garage type. Missing garage type coincides with zero garage area in the source audit. These structural missing values require different treatment from genuinely absent observations. Cleaning uses the selected analysis columns and documented rules rather than listwise deletion across all 29 source columns.
