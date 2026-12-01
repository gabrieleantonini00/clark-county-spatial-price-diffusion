# Preliminary Data Analysis

[Preliminary analysis and multicollinearity](preliminary_analysis_and_multicollinearity.ipynb) constructs the connected tract sample, checks structural and ACS/LODES covariates, and exports the starting-year transition table used by the panel notebooks.

[Structural variable selection](structural_variable_selection.ipynb) documents the feature-screening exercise with tract and year-month effects. Its transaction export is stored in *data/clean/legacy/*. The [variable-selection notes](variable_selection_notes.md) explain the specification choices.

The [replication notebooks](../../replication_package/empirical_analysis/README.md) estimate the empirical models. Earlier estimation and mapping workflows are retained in [the archive](archive/).
