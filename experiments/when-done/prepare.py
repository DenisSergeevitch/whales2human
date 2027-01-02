"""Build local inputs for the endpoint benchmark. Never export the gap file."""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import itertools
import json
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline import load_forecast

U = 10**22
INPUTS = {
    "S02": (
        "pacific_coda_data.csv",
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    ),
    "S03": (
        "codasp.galapagos.20260423.csv",
        "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    ),
    "S05": (
        "Haifa_annotations.csv",
        "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
    ),
}


def records(bench, data, *, labels_only=False):
    cu, may, oc = load_forecast(bench, data)
    groups, _, _ = cu.cohorts(may, oc, data)
    train = groups["S19A"]
    tags = oc.tag_dates(train[0])
    dates = {w["date"] for w in train[2] if w["event"]}
    assert len(dates) == 14 and oc.U == U
    for cohort in ("S19A", "S04"):
        for name, c in groups[cohort][4].items():
            date = tags[name] if cohort == "S19A" else may.DATES[name]
            if cohort == "S19A" and date not in dates:
                continue
            group = cohort if cohort == "S19A" else "S04-" + date[-2:]
            for r in c["group"]:
                if r["focal"] == 0 and r["complete"]:
                    gaps = tuple(b - a for a, b in itertools.pairwise(r["clicks"]))
                    assert gaps and min(gaps) > 0
                    yield group, date, "valid", gaps
    if labels_only:
        return
    for domain, (filename, digest) in INPUTS.items():
        f = data / domain / filename
        assert hashlib.sha256(f.read_bytes()).hexdigest() == digest
        with f.open(encoding="utf-8-sig", newline="") as src:
            for r in csv.DictReader(src):
                day = r.get("date", "2023-07-08")
                keys = [k for k in r if k.startswith("ICI")]
                assert keys == ["ICI" + str(k + 1) for k in range(len(keys))]
                raw = [Decimal(r[k] or "0") * U for k in keys]
                assert all(x == int(x) for x in raw)
                while raw and not raw[-1]:
                    raw.pop()
                gaps = tuple(map(int, raw))
                state = "edge" if len(gaps) == len(keys) else "valid"
                if not gaps or any(g <= 0 for g in gaps):
                    state = "bad_gap"
                if domain == "S02":
                    if len(day) != 10:
                        state = "short_date"
                    elif day[:4] != r["year"]:
                        state = "year_conflict"
                    elif len(gaps) + 1 != int(r["nclicks"]):
                        state = "length_conflict"
                if state in ("valid", "edge"):
                    day = datetime.date.fromisoformat(day).isoformat()
                yield domain, day, state, gaps


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ["bench", "data", "out"]:
        cli.add_argument(name, type=Path)
    cli.add_argument("--labels-only", action="store_true")
    args = cli.parse_args()
    counts = Counter()
    days = {}
    with args.out.open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("domain", "day", "edge", "ticks"))
        for domain, day, state, gaps in records(
            args.bench.resolve(), args.data, labels_only=args.labels_only
        ):
            counts[domain + "-" + state] += 1
            if state in ("valid", "edge"):
                writer.writerow(
                    (domain, day, int(state == "edge"), " ".join(map(str, gaps)))
                )
                days.setdefault(domain, set()).add(day)
    print(
        json.dumps(
            {"counts": counts, "days": {k: len(d) for k, d in days.items()}}, indent=2
        )
    )


if __name__ == "__main__":
    main()
