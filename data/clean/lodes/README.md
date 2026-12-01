# LODES7 Employment Covariates

The [LODES downloader](../../scripts/download_lodes7.py) retrieves Nevada LODES Version 7.5 block data from the [Census LEHD archive](https://lehd.ces.census.gov/data/lodes/LODES7/nv/) and aggregates them to 2010-vintage Clark County tracts.

The [harmonized table](lodes7_clark_county_tract_2005_2019.csv) contains 7,305 rows covering 487 tracts and 15 years, 2005–2019. It uses all segments, S000, and all jobs, JT00. RAC records jobs by worker residence and WAC by workplace.

## Variables

Keys are *GEOID*, *local\_tract\_candidate* and *year*. Residence and workplace variables use the prefixes *rac\_* and *wac\_*.

| Group | Contents |
|---|---|
| Employment | Total jobs, log jobs and workplace-to-residence job ratio |
| Monthly earnings | Shares at or below USD 1,250, USD 1,251–3,333 and above USD 3,333 |
| Age | Shares under 30, aged 30–54 and aged 55 or older |
| Industry | Construction, retail, finance and real estate, professional services, education and health, hospitality, and public administration |
| Demographics | Race, ethnicity, sex and education breakdowns where available |

Shares are percentages. The file also retains the underlying industry counts. The empirical baseline uses three controls and the extended specification uses seven, as listed in the [empirical guide](../../../replication_package/empirical_analysis/README.md).

## Availability and Denominators

Core employment, age, earnings and industry measures cover 2005–2019. Unavailable demographic and education measures are stored as missing in 2005–2008. Rates with zero denominators also remain missing. All 487 tracts have positive residence and workplace job counts from 2011 onward.

The bachelor's-or-higher share uses workers aged 30 and older,

$$
100\,\frac{CD04}{CD01+CD02+CD03+CD04}.
$$

Zero education denominators remain missing. The empirical control sets omit education. Definitions follow the [LODES 7.5 technical documentation](https://lehd.ces.census.gov/data/lodes/LODES7/LODESTechDoc7.5.pdf). Compressed block downloads remain in *data/raw/lodes/*.
