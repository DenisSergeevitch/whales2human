"""Sperm whales seen from seismic ships in the Gulf of Mexico: does the report join them with a record of the hydrophones? plan-ships.md

    python3 ships.py check FOLDER      ships.csv against the reports (PDF, by pdftotext -layout): the same rows as in their lists, and every quote on its page
    python3 ships.py score             from ships.csv
    python3 ships.py ideal FILES       from tags: does a whale that is up click within half an hour? FILES as for rules.py

The reports: https://www.fisheries.noaa.gov/marine-mammal-protection/issued-letters-authorization-oil-and-gas-industry-geophysical-survey . ships.csv was written by reading them, one row for each
sighting made while the source was active. Needs numpy and pandas"""

import pathlib
import re
import subprocess
import sys

import numpy as np
import pandas as pd

import silence as S

HERE = S.HERE
REPORTS = {"WGE5-2024": "WGE5-2024LOA-MonRep-OPR1", "TGSA4-2025": "TGSA4-2025LOA-MonRep-OPR1", "WGE7-2024": "WGE7-2024LOA-MonRep-OPR1", "ViridienLIII-2025": "ViridienLIII-2025LOA-MonRep-OPR1", "WGE8-2025": "westerngecoe8-2025loa-monrep-opr1",
           "TGSAW1-2026": "tgsaw1-2026loa-monrep-opr1", "WGE9-2026": "westerngecoe9-2026loa-monrep-opr1", "bpMadDog-2026": "bpmaddog-2026loa-monrep-opr1"}
SEEN = ("WGE5-2024", "WGE8-2025")  # we had looked into these before the plan
ROW = re.compile(r"^\s*(?:\d{1,2}/\d{1,2}/\d{4}\s+)?(\d{1,3})(?:\s*,\s*\d{1,3})?\s+(?:\d{1,2}/\d{1,2}/\d{4}\s+)?sperm whale", re.I)


def plain(s):
    return re.sub(r"[^a-z0-9#]+", " ", s.lower()).strip()


def check(folder):
    k = pd.read_csv(HERE / "ships.csv", dtype=str).fillna("")
    for name, stem in REPORTS.items():
        path = next(p for p in pathlib.Path(folder).iterdir() if p.name.endswith(stem + ".pdf"))
        pages = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, errors="replace", check=True).stdout.split("\f")
        listed, on = [], False
        for line in "\n".join(pages).split("\n"):
            cap = re.match(r"^\s*Table \d+\s*[.:]\s*(.*)", line)
            if cap and "...." not in line:
                on = cap[1].lower().startswith("visual") and "overview" in cap[1].lower() and "active source" in cap[1].lower()
            elif on and ROW.match(line):
                listed.append(int(ROW.match(line)[1]))
        mine, quoted = k[k.report == name], k[(k.report == name) & (k.quote != "")]
        found = [any(plain(r.quote) in plain(" ".join(pages[int(p) - 1 : int(p) + 1])) for p in re.findall(r"\d+", r.pages)) for r in quoted.itertuples()]
        print(f"{name}: {len(mine)} rows, {'the same' if sorted(listed) == sorted(mine.seen_no.astype(int)) else 'NOT THE SAME'} as in the list of the report. Quotes on their pages: {sum(found)} of {len(quoted)}")


def show(name, k, unit):
    """Share of the sightings that are joined with a record of the hydrophones. Whole ships drawn anew"""
    by = k.assign(yes=k.linked == "yes").groupby(unit).yes.agg(["sum", "size"]).to_numpy(float)
    s = np.random.default_rng(1).multinomial(len(by), np.full(len(by), 1 / len(by)), size=100_000) @ by
    low, high = np.percentile(s[:, 0] / s[:, 1], [2.5, 97.5])
    print(f"   {name:<86}{(k.linked == 'yes').sum():3d} of {len(k):3d} = {100 * (k.linked == 'yes').mean():3.0f}% ({100 * low:.0f} to {100 * high:.0f}), {len(by)} {'ships' if unit == 'hull' else 'ships in surveys'}")
    return low, high


def score():
    k = pd.read_csv(HERE / "ships.csv")
    new = k[~k.report.isin(SEEN)]
    print("GROUPS OF SPERM WHALES SEEN FROM SEISMIC SHIPS IN THE GULF OF MEXICO WHILE THE SOURCE WAS ACTIVE, and joined by the report with a record of the hydrophones. Ranges of 95%")
    low, high = show("the planned count: six reports not looked into before", new, "hull")
    print("ANSWER to the forecast that fewer than half are joined:", "yes" if high < 0.5 else "no" if low >= 0.5 else "cannot tell")
    show("   the same, each ship in each survey drawn alone", new, ["report", "hull"])
    show("all eight reports", k, "hull")
    print(f"   one of these links is disputed: without it {((k.linked == 'yes') & (k.disputed != 'yes')).sum()} of {len(k)}")
    print("NOT PLANNED")
    show("nearest to the source under 1,500 m", k[k.nearest_m < 1500], "hull")
    show("1,500 m and farther. For these the reports print the list alone, no story", k[k.nearest_m >= 1500], "hull")
    down = k[k.action == "shutdown"]
    show("the source was shut down for the whale", down, "hull")
    print("   of these with no record of the hydrophones named:", down[down.linked != "yes"].unheard.value_counts().to_dict())


def ideal(*files):
    """At the moments when a whale with a tag is above 2 m, so that it can be seen: does it click in the next 30 minutes?"""
    import rules as R

    listed, off = R.load(*files)
    print("FROM TAGS: of the moments at which the whale is above 2 m, the share with a click in the next 30 minutes, and in the 30 before")
    for name, tags in (("Dominica", R.pressure(files[5])), ("Norway", off)):
        rows, b = [], R.blocks({tag: name for tag in tags})
        for tag, x in tags.items():
            if name == "Dominica":
                t, holes, now, up = listed[tag]["t"], listed[tag]["holes"], np.arange(len(x), dtype=float), np.nan_to_num(x, nan=1e9) < 2
            else:
                t, holes, now, up = x["t"], x["holes"], x["u"], x["depth"] < 2
            now = now[up & (now >= t[0] + 3600) & (now < t[-1])]
            a, ok = R.ago(now, t, holes)
            after = (t[np.searchsorted(t, now, "right")] - now) / 60
            ok &= R.lost(now, now + 60 * np.minimum(after, 30), holes) <= R.OVER  # nor may a dive without listed clicks lie ahead
            rows.append((b[tag], ok.sum(), (after[ok] <= 30).sum(), (a[ok] < 30).sum()))
        R.line(f"{name}, {len(rows)} tags", pd.DataFrame(rows, columns=["block", "m", "next", "before"]), R.ratio("m", ["next", "before"]))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    todo = {("check", 1): check, ("score", 0): score, ("ideal", 7): ideal}.get((step, len(rest)))
    todo(*rest) if todo else sys.exit(__doc__)
