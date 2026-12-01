# Code review and reproducibility checks

## Scope

We check the current cleaning, geographical sample, ACS/LODES joins, diagnostic design and Figure 1. We preserve the numerical specification of the current graph and controls. We retain earlier models and outputs under explicitly separate legacy/archive paths; these are not a completed replication of the paper's dynamic estimates.

## Corrections and interpretation

- **LODES education denominator.** The earlier `*_bachelors_or_higher_share` divided `CD04` by all jobs (`C000`). Educational attainment in LODES7 is available only for workers aged 30 and older. We now compute `100 * CD04 / (CD01 + CD02 + CD03 + CD04)`, preserving missing values before 2009 and when the education denominator is zero. This changes only the two education-share columns in the harmonized table. Neither is used by the current three- or eight-control specifications or Figure 1. Source: [LODES 7.5 technical documentation, p. 7](https://lehd.ces.census.gov/data/lodes/LODES7/LODESTechDoc7.5.pdf).
- **Effective-year flag.** `post_sale_renovated_flag` is defined as `REFFECYEARBUILT > YEAR`. The name is retained for compatibility, but we interpret it as a recorded effective-year timing mismatch. It does not establish that a renovation occurred after the sale. The cleaning and current regressors are unchanged.
- **Fixed effects and earlier products.** Structural variable screening uses additive tract and year-month effects. The current preliminary notebook residualizes within tract × year, as proposed for the hedonic indices. The earlier tract panels were produced by a different cleaning/hedonic specification and remain in `data/clean/legacy`.
- **Story categories.** We correct the preliminary Markdown list to include `duplex_multifamily` rather than repeating the omitted `one_story_detached` category. The underlying mapping and reference category are unchanged.
- **Dependencies and portability.** We include the previously missing diagnostic and notebook dependencies, update all active paths, and separate current and archived outputs. Web Mercator aligns display layers with imagery; we do not describe it as distortion-free.

## Limits of the diagnostics

We interpret VIF and GVIF as design diagnostics, not evidence of instrument validity or causal identification. ACS observations are overlapping five-year period estimates. The dynamic GMM design, its instruments and the split-sample indices still require implementation and checks at estimation. We do not infer post-sale renovation dates from the Assessor effective year.

## Verified current results

We compared every row, column and ordering of the new clean transaction file with the original preliminary notebook (floating-point tolerance at numerical roundoff). All 549,594 observations match. The Queen graph has the same 440 ordered tracts, 1,415 edges, adjacency matrix, Laplacian and eigenvalues. The selected panel contains 326,348 sales and 3,080 transitions.

The re-executed preliminary notebook reproduces the original maximum VIFs: ACS income 5.0427, ACS poverty 2.8582, ACS joint comparison 5.7723, LODES baseline 1.0648, and LODES extended 6.2951. Reaggregation changes only the two corrected LODES education columns. The ACS CSV, five historical aggregate panels and two archived map PNGs are unchanged byte-for-byte. We also verified the raw Assessor checksum and all 478 residential tract links.

We executed the current Figure 1 notebook, checked the Laplacian identities and orthonormal eigenvectors, and visually reviewed the exported PDF. The archived estimation and map workflows were checked for syntax and relocated paths; they were not re-estimated as part of this reorganization.

We also executed the full structural variable-selection notebook successfully. Its selected export retains 549,594 rows and 24 columns; the historical additive-fixed-effect diagnostics remain separate from the current tract-by-year diagnostics.
