"""One source, three retrospective caller comparisons. Python 3.10+ standard library."""

import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S01 DominicaCodas.csv at 7228c8e")
    with path.open(encoding="utf-8-sig", newline="") as src:
        rows = [r for r in csv.DictReader(src) if 1 <= int(r["codaNUM2018"]) <= 4930]

    def key(r):
        return r["Date"], tuple(Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))

    repeats = Counter(map(key, rows))
    selected = []
    totals = Counter()
    for r in rows:
        who, kind = r["IDN"], r["CodaType"]
        if r["Clan"] != "EC1":
            totals["other_clan"] += 1
        elif "NOISE" in kind.upper():
            totals["unclassified"] += 1
        elif len(who) != 4 or not who.isdigit() or who in {"0000", "9999"}:
            totals["no_unambiguous_id"] += 1
        else:
            day, gaps = key(r)
            selected.append(
                (r["Unit"], who, day, kind, int(r["codaNUM2018"]), gaps, repeats[day, gaps] > 1)
            )
    totals["selected"] = len(selected)
    assert sum(totals.values()) == 4930
    return totals, selected


def analyze(rows):
    by_day = defaultdict(list)
    calls = defaultdict(list)
    lengths = {}
    timing = runpy.run_path(str(HERE / "tempo.py"))
    for unit, who, day, kind, n, gaps, _ in rows:
        if lengths.setdefault(kind, len(gaps) + 1) != len(gaps) + 1:
            raise ValueError(f"Inconsistent click count for {kind}")
        by_day[unit, who, datetime.strptime(day, "%d/%m/%Y").date()].append(kind)
        if kind in timing["TYPES"]:
            ticks = tuple(x * 10000 for x in gaps)
            assert len(ticks) == 4 and all(v == int(v) > 0 for v in ticks)
            values = tuple(map(int, ticks))
            calls[kind, unit, who, day].append((n, sum(values), values))
    assert len({i for g, i, d in by_day}) == len({(g, i) for g, i, d in by_day})
    profiles = {k: Counter(v) for k, v in by_day.items() if len(v) >= 3}
    years = runpy.run_path(str(HERE / "years.py"))["run"](profiles, lengths)
    company = runpy.run_path(str(HERE / "company.py"))["analyze"](by_day)
    tempo = {
        t: {
            f"{g}/{m}": timing["run"](calls, t, g, m)
            for g, m in [(105, 102), (110, 102), (105, 101)]
        }
        for t in timing["TYPES"]
    }
    a, b = [tempo[t]["105/102"]["animals"] for t in timing["TYPES"]]
    tempo["shared"] = {k: [a[k], b[k]] for k in sorted(a.keys() & b.keys())}
    return dict(years=years, company=company, tempo=tempo, common_band=timing["common_band"](calls))


if __name__ == "__main__":
    totals, rows = load(Path(sys.argv[1]))
    unique = [row for row in rows if not row[-1]]
    out = dict(
        eligibility=totals,
        duplicates_excluded=len(rows) - len(unique),
        all_rows=analyze(rows),
        without_repeats=analyze(unique),
    )
    print(json.dumps(out, indent=2, allow_nan=False))
