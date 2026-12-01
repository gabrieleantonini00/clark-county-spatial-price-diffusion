# Prepared data

We generate `transactions_2005_2019.csv` with `python data/scripts/prepare_clean_data.py`. It contains 549,594 rows and the 24 selected columns. We preserve the cleaning rules of the original preliminary notebook, including centering age over the complete 2005–2019 clean sample. The transaction file remains local; its checksum, schema and attrition are in `../reports`.

We generate `tract_covariates_2012_2019.csv` with `python data/scripts/merge_covariates.py`. It retains the full 487-tract county support, including missing rates where a denominator is zero. We generate `transition_covariates_2012_2018.csv` in the preliminary notebook after restricting to the 440-tract connected sample and checking completeness. These are covariate tables, not estimated price-index panels.

We retain earlier products in `legacy/`. They have different provenance and are used only by the structural-screening and archived workflows. The active Figure 1 and preliminary notebook always read `transactions_2005_2019.csv`.
