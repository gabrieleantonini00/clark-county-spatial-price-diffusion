# Spatial Price Diffusion on Networks: Conservation, Slow Modes, and Inference with Noisy Local Price Indices

**Mehdi Hosseinkouchack**\*, **Gabriele Matteo Antonini**\*, **Sebastian Kripfganz**†, **Jan Mutl**\*

\* EBS University, EBS Business School, Rheingaustrasse 1, 65375 Oestrich-Winkel, Germany. E-mail addresses: *mehdi.hosseinkouchack@ebs.edu* (M. Hosseinkouchack), *gabriele.antonini@ebs.edu* (G. M. Antonini), *jan.mutl@ebs.edu* (J. Mutl). Corresponding author: Mehdi Hosseinkouchack, Tel.: +49-6723-9168221.  
† University of Exeter Business School, Department of Economics, Streatham Court, Rennes Drive, Exeter, EX4 4PU, UK. Tel.: +44-1392-722110; E-mail: *S.Kripfganz@exeter.ac.uk*.

---

## Data Sources

1. **Clark County Assessor's Office — Residential Property and Sales Records**
   - **Official Portal:** [Clark County Assessor Data Files](https://www.clarkcountynv.gov/government/assessor/datafiles)
   - **Content:** Administrative parcel-level records merging qualified arm's-length residential sales (*AOSales*), parcel point coordinates in NAD83 State Plane Nevada East, EPSG:3421 (*AO_XY*), and structural building attributes (*AORes*) across 549,704 transactions (72 ZIP codes, 478 Census tracts).
   - **Documentation:** [data/raw/assessor/README.md](data/raw/assessor/README.md)

2. **U.S. Census Bureau — American Community Survey (ACS) 5-Year Detailed Tables (2010–2019)**
   - **Official Portal:** [U.S. Census Bureau ACS 5-Year Data API](https://www.census.gov/data/developers/data-sets/acs-5year.html)
   - **Content:** Tract-level socio-demographic, labor market, educational attainment, income, and housing stock indicators for Clark County, Nevada (FIPS 32003; 487 Census tracts under the 2010 Census vintage).
   - **Documentation:** [data/clean/acs/README.md](data/clean/acs/README.md)

3. **U.S. Census Bureau — TIGER/Line Tract Shapefiles (2019)**
   - **Official Portal:** [U.S. Census Bureau TIGER/Line Shapefiles (2019)](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2019.html)
   - **Content:** Official 2010-vintage Census tract boundary polygons for Clark County, Nevada (487 tracts), projected to EPSG:3421 for spatial contiguity matrices and choropleth mapping.
   - **Documentation:** [data/clean/acs/README.md](data/clean/acs/README.md)

4. **U.S. Census Bureau — LEHD Origin-Destination Employment Statistics (`LODES Version 7.5`, 2005–2019)**
   - **Official Portal:** [U.S. Census Bureau LEHD LODES Data](https://lehd.ces.census.gov/data/)
   - **Content:** Annual Q2 residence-area (`RAC`) and workplace-area (`WAC`) employment, earnings, worker age, and NAICS sector counts aggregated from 2010 Census blocks to the 487 official 2010-vintage Clark County Census tracts (`2005–2019`).
   - **Documentation:** [data/clean/lodes/README.md](data/clean/lodes/README.md)

---

## Repository structure

```text
data/
  raw/                         # Original Assessor, ACS, LODES and TIGER inputs (local)
  scripts/                     # Download, audit, cleaning and validated merge scripts
  clean/                       # Current prepared transactions and tract covariates
    acs/                       # Harmonized ACS estimates and documentation
    lodes/                     # Harmonized LODES7 counts and rates
    legacy/                    # Earlier exploratory products, retained for traceability
  analysis/
    preliminary_analysis_and_multicollinearity.ipynb
    structural_variable_selection.ipynb
    archive/                   # Earlier scripts, maps and figure workflows
  reports/                     # Current attrition, provenance and verification notes
  documentation/               # Earlier methodological guide
replication_package/
  figure_1/
    figure_1.ipynb              # Current network illustration: k = 2, 3, 20, 360
    outputs/                   # Figure 1 PNG and local PDF
  empirical_analysis/          # Reserved for dynamic-model estimation
```

## Reproduction

We run the commands below from the repository root. We install the Python dependencies with `pip install -r requirements.txt`, or create the Conda environment from `environment.yml`.

1. We place the original Assessor file at `data/raw/assessor/Clark_County_no_missing_values.csv`. Its checksum is documented in the [source notes](data/raw/assessor/README.md). Original transaction data and large downloaded files remain local.
2. We obtain public inputs as needed:
   ```bash
   python data/scripts/download_census_acs.py
   python data/scripts/download_census_tiger.py
   python data/scripts/download_lodes7.py
   ```
   The ACS downloader reads `CENSUS_API_KEY` from a local `.env.census` file in the repository or its parent. The key is excluded from Git. Harmonized ACS and LODES tables are included in the repository, so we do not need to download them again for the current analysis.
3. We create the shared clean transactions and county covariate table:
   ```bash
   python data/scripts/prepare_clean_data.py
   python data/scripts/merge_covariates.py
   ```
4. We run [preliminary analysis and multicollinearity](data/analysis/preliminary_analysis_and_multicollinearity.ipynb) to validate the sample and compare controls. It exports the common transition covariates. [Structural variable selection](data/analysis/structural_variable_selection.ipynb) documents the earlier screening exercise and is optional for reproducing Figure 1.
5. We run [Figure 1](replication_package/figure_1/figure_1.ipynb), which loads the same clean transactions in one pandas call. Satellite imagery is optional; `USE_SATELLITE = False` enables offline plotting. The current notebook does not require LaTeX.

## Current sample and scope

We retain 549,594 cleaned transactions from 2005–2019. Requiring at least ten sales in every year from 2012 to 2019 gives 443 eligible tracts; the largest Queen component has 440 tracts, 1,415 edges and 326,348 sales. The seven annual transitions give 3,080 tract-year observations. Figure 1 uses the graph Laplacian $L=D-W$ and illustrates its eigenvectors; it does not estimate the dynamic model.

We use six ACS controls in the main diagnostic specification and replace income with poverty for robustness. The LODES baseline has three employment controls; the extended set has eight. We reserve `replication_package/empirical_analysis` for the subsequent index construction and model estimation. That directory currently contains only a Git placeholder.

We distinguish the current prepared data from earlier exploratory panels in `data/clean/legacy`. The [verification notes](data/reports/code_review.md) describe the review scope, the LODES education correction, and interpretation limits of the effective-year flag. Historical outputs in the archive are retained as originally produced.
