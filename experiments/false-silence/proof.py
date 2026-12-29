"""Do the eight runs hold no label at all, and do the counts that were moved stand at hours with a label? With the files of this folder alone, nothing is fetched.

  python3 proof.py

label-times.csv.gz has the start of every label in the 328 files behind the table, by deployment and class, in universal time to the second. They are Morgan Ziegenhorn's, doi 10.5061/dryad.8pk0p2npb, CC0.
Class 11 is noise of ships and echo sounders, and sperm whales. label-files.csv has the SHA-256 of these files, labels.py takes the times out of them."""

import pathlib
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LETTERS = {"Hawaii": "H", "Kauai": "A", "Manawai": "P"}
CLASS = {"Pc": "3", "Sb": "4", "Gm": "5_6", "Tt_Pe": "9", "Md": "1", "Zc": "2", "St": "7_8", "Ko": "10"}

labels = pd.read_csv(HERE / "label-times.csv.gz", parse_dates=["start"], dtype={"class": str})
hours = pd.read_csv(HERE / "hawaii-hours.csv.gz", parse_dates=["utc"])
hours["name"] = hours.site.map(LETTERS) + hours.deployment.map("{:02d}".format)
print(f"{len(labels):,} labels of {labels.deployment.nunique()} deployments and {labels['class'].nunique()} classes, {(labels['class'] == '11').sum():,} of class 11")

print("\nThe eight runs")
runs = pd.read_csv(HERE / "silences.csv", parse_dates=["first_utc", "last_utc"])
rows = found = 0
for r in runs[runs.source == "S2808H"].itertuples():
    name = f"{LETTERS[r.site]}{int(r.deployment):02d}"
    x = labels[labels.deployment == name].sort_values("start")
    end = r.last_utc + pd.Timedelta("1h")
    inside = x[(x.start >= r.first_utc) & (x.start < end)]
    n = int(((hours.name == name) & hours.utc.between(r.first_utc, r.last_utc)).sum())
    rows, found = rows + n, found + len(inside)
    before, after = x[x.start < r.first_utc].iloc[-1], x[x.start >= end]
    after = f"the next {after.start.iloc[0]}, class {after['class'].iloc[0]}" if len(after) else "none after it"
    print(f"{r.site} {int(r.deployment)}, {r.first_utc:%Y-%m-%d %H} h to {r.last_utc:%Y-%m-%d %H} h, {n} rows: {len(inside)} labels. The last before it {before.start}, class {before['class']}, {after}. {len(x):,} labels in the deployment")
print(f"together {rows:,} rows, {found} labels. {(hours.effort == 'no labels').sum():,} rows are marked so in the mended table")

print("\nHours with a count, by column")
for site in LETTERS:
    h = hours[hours.site == site]
    for kind, c in CLASS.items():
        have = labels[labels["class"] == c]
        have = set(zip(have.deployment, have.start.dt.floor("h")))
        label = pd.Series([k in have for k in zip(h.name, h.utc)], index=h.index)
        now = h[kind] > 0
        was = h[f"{kind}_as_released"] > 0 if f"{kind}_as_released" in h else now
        line = f"{site} {kind}: as released {was.sum():,} hours with a count, {(was & ~label).sum()} of them without a label"
        print(line + (f". Moved back {now.sum():,}, {(now & ~label).sum()} without a label, and {(label & ~now).sum()} hours with a label have no count" if (was != now).any() else f", {(label & ~now).sum()} hours with a label have no count"))
