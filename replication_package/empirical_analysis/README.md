# Empirical Analysis

The notebooks estimate the cross-sectional and dynamic panel models in Section 7 on the same connected Queen network of 440 Clark County tracts. Each notebook contains its equations, variable definitions and diagnostics.

## Specifications

| Specification | Cross-section, Table 6 | Panel, Table 7 |
|---|---|---|
| Housing | [Housing controls](cross_section/01_cross_section_housing_only.ipynb) | [Housing sale composition](panel_table_7/01_panel_housing_only.ipynb) |
| ACS income | [Six ACS controls](cross_section/02_cross_section_acs_income.ipynb) | [Six ACS fundamentals](panel_table_7/02_panel_acs_income.ipynb) |
| ACS poverty | [Income replaced by poverty](cross_section/03_cross_section_acs_poverty.ipynb) | [Income replaced by poverty](panel_table_7/03_panel_acs_poverty.ipynb) |
| LODES baseline | [Three employment controls](cross_section/04_cross_section_lodes_baseline.ipynb) | [Three employment fundamentals](panel_table_7/04_panel_lodes_baseline.ipynb) |
| LODES extended | [Seven LODES controls](cross_section/05_cross_section_lodes_extended.ipynb) | [Seven LODES fundamentals](panel_table_7/05_panel_lodes_extended.ipynb) |

## Cross-sectional models

The dependent variable is the log median of 2015–2019 sales after normalization to the 2019 annual-median price scale. All specifications include 13 tract-level housing controls. External covariates are averaged over 2015–2019 and standardized across tracts.

OLS, SAR and SEM use row-standardized Queen weights for their spatial diagnostics or model specification. CAR uses the binary graph Laplacian. Outputs include coefficient estimates, standard errors, log-likelihood, consistently counted AIC, LM tests and permutation Moran diagnostics. Section 3.2 and Proposition 2 provide the stationary interpretation of the CAR ratio $r=\kappa/\psi$.

## Dynamic panel models

The panel spans 2012–2019, with seven transitions and 3,080 tract-year observations.

| Table 7 column | Estimator and inputs |
|---|---|
| (1) | Euler OLS on tract log medians |
| (2) | Exact NLS on tract log medians |
| (3) | Exact split-sample GMM on tract log medians |
| (4) | Exact split-sample GMM on constant-quality hedonic indices |
| (5) | Hedonic GMM with the specified starting-year fundamentals |

Hedonic indices use 16 structural regressors with tract-year effects and separate fits on the full sample and random halves. The housing-only panel uses seven sale-composition fundamentals in Column (5). ACS and LODES fundamentals are standardized within starting year.

GMM follows eq. (9)–(10). Standard errors use the binned estimator of eq. (11) for $\kappa$ and location clustering in eq. (13) for $\psi$. Outputs also include R1/R2, first-stage and rank diagnostics, noise estimates, conditional bootstrap checks and the spectral analysis in Appendix B.1.

## Inputs

The notebooks use the [prepared transactions and covariates](../../data/clean/README.md) and projected tract geometry described in the [data documentation](../../data/clean/acs/README.md). Local transaction data and geometry must be available before estimation. The [repository guide](../../README.md) gives preparation commands.
