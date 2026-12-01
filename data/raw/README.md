# Original inputs

We keep the original source files in the following local subdirectories:

- `assessor/`: the original Clark County transaction CSV; provenance and its checksum are documented in the accompanying README.
- `acs/`: annual Census API extracts.
- `lodes/`: compressed block-level RAC and WAC files.
- `tiger/`: the downloaded shapefile and projected tract geometry.

We do not commit these large input files. The scripts in `../scripts` create the download directories as needed. Harmonized public tables are available in `../clean/acs` and `../clean/lodes`; the original Assessor input must be supplied locally.
