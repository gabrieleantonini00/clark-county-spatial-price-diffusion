"""We validate and join ACS/LODES covariates on full GEOID and year keys.

Run this script to export all shared 2012-2019 tract-years. The preliminary
notebook separately exports the restricted seven-transition analysis sample.
"""
import numpy as np
import pandas as pd
from config import ACS_CSV, LODES_CSV, DATA_MGMT_DIR

def merge_controls(left, source, controls, label, *, cardinality, require_complete=True):
    merged = left.merge(source, on=["GEOID", "YEAR"], how="left", validate=cardinality, indicator=True)
    if len(merged) != len(left) or not merged["_merge"].eq("both").all():
        raise ValueError(f"{label}: unmatched geographical IDs or years.")
    if require_complete and not np.isfinite(merged[controls].to_numpy(dtype=float)).all():
        raise ValueError(f"{label}: missing or non-finite covariates.")
    return merged.drop(columns="_merge")


def main():
    acs = pd.read_csv(ACS_CSV, dtype={"GEOID": str}).rename(columns={"acs_vintage_year": "YEAR"})
    lodes = pd.read_csv(LODES_CSV, dtype={"GEOID": str}).rename(columns={"year": "YEAR"})
    acs = acs.loc[acs.YEAR.between(2012, 2019)].copy()
    acs["log_household_income"] = np.log(acs["median_household_income_estimate"].where(lambda x: x > 0))
    acs["log_population"] = np.log(acs["total_population_estimate"].where(lambda x: x > 0))
    acs_controls = ["log_household_income", "bachelors_or_higher_share", "owner_occupancy_rate", "unemployment_rate", "vacancy_rate", "log_population", "poverty_rate"]
    lodes_controls = ["rac_log_total_jobs", "rac_earn_high_share", "wac_log_total_jobs", "rac_earn_low_share", "rac_age_55plus_share", "rac_hospitality_share", "rac_construction_share", "rac_prof_services_share"]
    keys = ["GEOID", "YEAR"]
    # Some county tracts have no residential population or resident jobs.
    # We retain their missing rates here; the analysis validates its selected sample.
    panel = merge_controls(acs[keys + acs_controls], lodes[keys + lodes_controls],
                           lodes_controls, "County covariates", cardinality="1:1", require_complete=False)
    output = DATA_MGMT_DIR / "data" / "clean" / "tract_covariates_2012_2019.csv"
    panel.to_csv(output, index=False)
    print(f"Saved {len(panel):,} tract-years to {output.name}.")


if __name__ == "__main__":
    main()
