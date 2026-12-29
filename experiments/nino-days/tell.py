"""python3 tell.py    how many series of other years do as well as the right one? From other-years.csv. A series is of another year if it is moved by two years or more"""

import pandas as pd

d = pd.read_csv("other-years.csv")
SAY = {
    "planned": "as planned, the steps of the paper",
    "alone": "without the other index",
    "worth": "averaging that joins no two recorders, nothing screened out",
    "places": "the same, with a level of its own for each of the two places",
}
RELEASE = {"Hawaii": 5, "Manawai": 7}  # models with the right years by the values of the release, mended.txt
for site, release in RELEASE.items():
    for how, name in SAY.items():
        g = d[(d.site == site) & (d.how == how)]
        if len(g):
            right, other = g[g.years_moved == 0].iloc[0], g[g.years_moved.abs() > 1]
            n = right.models_that_keep_it
            print(f"{site}, {right['index'].upper()}, {name}: the right years {n} of 7 models, {(other.models_that_keep_it >= n).sum()} of {len(other)} other years as many.", end=" ")
            print(f"AICc saved {right.aicc_saved:.0f}, others {other.aicc_saved.median():.0f} in the middle, {(other.aicc_saved >= right.aicc_saved).sum()} of {len(other)} as much")
            if how == "planned" and n != release:
                print(f"   with the values of the release the right years {release}, {(other.models_that_keep_it >= release).sum()} of {len(other)} other years as many")
