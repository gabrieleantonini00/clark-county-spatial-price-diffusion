# Prepared Data

| File | Construction and contents |
|---|---|
| *transactions\_2005\_2019.csv* | [Cleaning script](../scripts/prepare_clean_data.py), 549,594 transactions and 24 selected columns |
| *tract\_covariates\_2012\_2019.csv* | [Covariate merge](../scripts/merge_covariates.py), 487-tract county support |
| *transition\_covariates\_2012\_2018.csv* | [Preliminary analysis](../analysis/preliminary_analysis_and_multicollinearity.ipynb), complete covariates on the 440 connected tracts |

The transaction file is generated locally. Its [manifest](../reports/clean_data_manifest.json) records the source and output checksums, schema and coverage. Age is centered over the full cleaned 2005–2019 sample.

The county table retains missing rates when denominators are zero. The transition table restricts covariates to the connected empirical sample. The replication notebooks construct their price indices directly from transactions.

[ACS](acs/README.md) and [LODES](lodes/README.md) notes describe the public inputs. Earlier panels in [legacy data](legacy/) support the feature-screening and archived workflows.
