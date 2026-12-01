# Clark County Spatial Price Diffusion

Mehdi Hosseinkouchack, Gabriele Matteo Antonini, Sebastian Kripfganz and Jan Mutl.

This repository contains the data preparation and replication notebooks for spatial house-price diffusion in Clark County, Nevada. The empirical sample has 440 connected census tracts, 1,415 Queen-contiguity edges and 326,348 transactions over 2012–2019. Seven annual transitions give 3,080 tract-year transitions.

## Replication notebooks

| Analysis | Location |
|---|---|
| Laplacian patterns, Figure 1 | [Network illustration](replication_package/figure_1/figure_1.ipynb) |
| Cross-sectional models, Table 6 | [OLS, SAR, SEM and CAR](replication_package/empirical_analysis/cross_section/) |
| Dynamic panel models, Table 7 | [Euler OLS, exact NLS and split-sample GMM](replication_package/empirical_analysis/panel_table_7/) |
| Shock heteroskedasticity, E12 | [Spatially patterned shock variances](replication_package/monte_carlo/spatially_patterned_shock_variances.ipynb) |

The [empirical analysis guide](replication_package/empirical_analysis/README.md) lists the five covariate specifications. Cross-sectional indices pool 2015–2019 sales. The panel covers 2012–2019 and reports specification, instrument and spectral diagnostics. E12 uses synthetic networks and can run independently of the empirical data.

## Data

| Source | Coverage and documentation |
|---|---|
| Clark County Assessor | [Residential sales, building characteristics and parcel coordinates](data/raw/assessor/README.md) |
| American Community Survey and TIGER/Line | [Tract covariates and geometry](data/clean/acs/README.md) |
| LEHD Origin-Destination Employment Statistics | [LODES7 residence and workplace employment](data/clean/lodes/README.md) |

The cleaning pipeline retains 549,594 transactions from 2005–2019. The annual sales threshold identifies 443 eligible tracts, of which 440 belong to the largest Queen component. Harmonized public covariates are included. Original downloads and transaction-level files are supplied locally.

## Reproduction

Install the Python dependencies from [requirements.txt](requirements.txt) or create the environment from [environment.yml](environment.yml). Run commands from the repository root.

Place the source transaction file at *data/raw/assessor/Clark\_County\_no\_missing\_values.csv*. Download missing public inputs as needed.

~~~bash
python data/scripts/download_census_acs.py
python data/scripts/download_census_tiger.py
python data/scripts/download_lodes7.py
~~~

The ACS downloader reads *CENSUS\_API\_KEY* from a local *.env.census* file, excluded from version control. Prepare the analysis inputs with

~~~bash
python data/scripts/prepare_clean_data.py
python data/scripts/merge_covariates.py
~~~

[Preliminary analysis](data/analysis/preliminary_analysis_and_multicollinearity.ipynb) constructs the connected-sample transition covariates and checks the design matrices. The replication notebooks then construct their indices and estimate the models.

## Data management

[Prepared-data notes](data/clean/README.md) describe the generated files. [Verification notes](data/reports/code_review.md) document cleaning, variable definitions and interpretation limits. [Structural variable selection](data/analysis/structural_variable_selection.ipynb) records the feature-screening analysis. Earlier workflows and outputs are retained in [the archive](data/analysis/archive/) and [legacy data](data/clean/legacy/).
