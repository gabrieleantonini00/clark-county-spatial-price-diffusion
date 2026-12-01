# U.S. Census Bureau LEHD / LODES7 Tract Data (2005–2019)

## 1. Overview & Motivation

Annual block-level employment data from the **U.S. Census Bureau Longitudinal Employer-Household Dynamics (LEHD) Origin-Destination Employment Statistics (`LODES Version 7.5`)** for Nevada (`nv`), filtered to **Clark County** (state FIPS `32`, county FIPS `003`) and aggregated from 2010 Census blocks (`h_geocode` / `w_geocode`) to the **487 official 2010-vintage Census tracts**.

Unlike ACS 5-Year estimates (overlapping 5-year rolling averages starting in 2010/2012), **LODES7** provides:
- **True annual Q2 snapshots** across the full **`2005–2019`** housing cycle;
- **Exact 2010 Census tract alignment** (`487` tracts, `100%` matching the `478` residential tracts in the property dataset);
- **Both residence-side (`RAC`) and workplace-side (`WAC`)** employment structure (`S000` all segments, `JT00` all jobs).

Downloaded programmatically via [download_lodes7.py](../../scripts/download_lodes7.py) from `https://lehd.ces.census.gov/data/lodes/LODES7/nv/` (`raw/` compressed block files excluded via `.gitignore`), producing:
- **[lodes7_clark_county_tract_2005_2019.csv](lodes7_clark_county_tract_2005_2019.csv)** (`7,305` rows = `487` tracts × `15` years, `2005–2019`).

---

## 2. Schema & Period Availability

- **Keys:** `GEOID` (11-digit 2010 tract FIPS), `local_tract_candidate` (6-digit integer tract code matching `CENSUSTRACT`), `year` (`2005–2019`).
- **Core Variables (populated for ALL years `2005–2019`, both `rac_*` and `wac_*`):**
  - Total jobs: `*_total_jobs` (`C000`), `*_log_total_jobs`, `wac_to_rac_jobs_ratio`
  - Monthly earnings shares (%): `*_earn_low_share` ($\le \$1,250$), `*_earn_mid_share` ($\$1,251\text{--}\$3,333$), `*_earn_high_share` ($>\$3,333$)
  - Worker age shares (%): `*_age_under30_share` (`CA01`), `*_age_30_54_share` (`CA02`), `*_age_55plus_share` (`CA03`)
  - Key NAICS industry shares (%): `*_construction_share` (`CNS04`), `*_retail_share` (`CNS07`), `*_finance_re_share` (`CNS10+11`), `*_prof_services_share` (`CNS12+13+14`), `*_edu_health_share` (`CNS15+16`), `*_hospitality_share` (`CNS17+18`), `*_public_admin_share` (`CNS20`), plus all raw `CNS01..CNS20` counts.
- **Demographic & Education Breakdowns (`2009–2019` only):**
  - In official LODES7 files, race (`CR01..07`), ethnicity (`CT01..02`), sex (`CS01..02`), and education (`CD01..04`, including `*_bachelors_or_higher_share`) are **not reported prior to 2009** (coded as `0` in raw LODES7 for `2005–2008` and explicitly set to `NaN` in `lodes7_clark_county_tract_2005_2019.csv` for `2005–2008`).
- **2005–2010 vs. 2011–2019 Tract Coverage Note:**
  - From **`2011–2019`**, all **`487 / 487`** Clark County tracts have positive `RAC` and `WAC` job counts (`0` missing shares across all transactions).
  - Across **`2005–2010`**, `9–15` tracts per year (`8,898` transactions out of `549,594`) have `rac_total_jobs = 0` in LODES7 (`WAC` has `1–4` zero-job tracts in `2005–2008`, `1,196` transactions), causing percentage shares (`*_share`, `wac_to_rac_jobs_ratio`) in those specific tract-years to be `NaN`.


## Education denominator

We measure the bachelor-or-higher share among jobs held by workers aged 30 and older: `100 * CD04 / (CD01 + CD02 + CD03 + CD04)`. We retain missing values before 2009 and for zero education denominators. The current baseline and extended control sets do not use education. See the [LODES 7.5 documentation](https://lehd.ces.census.gov/data/lodes/LODES7/LODESTechDoc7.5.pdf).
