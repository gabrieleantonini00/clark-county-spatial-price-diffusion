# Source Inputs

| Local directory | Contents |
|---|---|
| *assessor/* | Clark County residential transaction extract |
| *acs/* | Annual Census API extracts |
| *lodes/* | Compressed RAC and WAC block files |
| *tiger/* | Downloaded tract shapefile and projected geometry |

The [Assessor source notes](assessor/README.md) record provenance and file integrity. Download scripts in [data/scripts](../scripts/) create the public-source directories as needed. Harmonized [ACS](../clean/acs/README.md) and [LODES](../clean/lodes/README.md) tables are included in the repository.

Original downloads and transaction-level data are stored locally. The source Assessor extract must be supplied before running the cleaning pipeline.
