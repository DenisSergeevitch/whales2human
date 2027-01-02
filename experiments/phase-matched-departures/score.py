"""Score the frozen T-2544 audit on the pinned T-2405 manifest."""
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
import csv
import hashlib
import json
import subprocess
import sys


BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
BLOB = "experiments/up-together/dives.csv"
DIGEST = "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6"
HEADER = ("whale", "leaves", "turns", "back", "deepest_m")


def utc(mark):
    return int(datetime.fromisoformat(mark.replace("Z", "+00:00")).timestamp())


PANELS = {
    "close": (
        ("4400837", "4405841", "4405843", "4405963"),
        utc("2007-03-27T21:50:00Z"), utc("2007-03-30T00:00:00Z"),
    ),
    "decoy": (
        ("4400829", "4405883", "4405910", "4405922"),
        utc("2007-04-03T01:41:00Z"), utc("2007-04-10T06:00:00Z"),
    ),
}
FLAGGED = {"4405841", "4405963"}


def load():
    data = subprocess.check_output(["git", "show", f"{BASE}:{BLOB}"])
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("the pinned manifest digest differs")
    reader = csv.DictReader(data.decode().splitlines())
    if tuple(reader.fieldnames) != HEADER:
        raise ValueError("the manifest header differs")
    dives = defaultdict(list)
    for row in reader:
        start, turn, end = (utc(row[key]) for key in HEADER[1:4])
        depth = float(row["deepest_m"])
        if not start <= turn < end or not 200 <= depth < float("inf"):
            raise ValueError("invalid dive in manifest")
        dives[row["whale"]].append((start, end))
    if sum(map(len, dives.values())) != 2106:
        raise ValueError("the manifest row count differs")
    gaps = {}
    for tag, rows in dives.items():
        rows.sort()
        if any(p[0] >= q[0] or p[1] > q[0] for p, q in zip(rows, rows[1:])):
            raise ValueError("duplicate start or overlapping dives")
        gaps[tag] = [(p[1], q[0], i) for i, (p, q) in enumerate(zip(rows, rows[1:]), 2)
                     if p[1] < q[0]]
    return gaps


class Intervals:
    def __init__(self, gaps):
        self.gaps = gaps
        self.starts = [start for start, _, _ in gaps]

    def containing(self, moment):
        index = bisect_right(self.starts, moment) - 1
        if index >= 0:
            start, end, row = self.gaps[index]
            if start < moment < end:
                return start, end, row
        return None


def select(gaps, panel, stagger=True, omit=None, omit_pair=False, shift=None):
    tags, lo, hi = panel
    active = [tag for tag in tags if tag != omit]
    offsets = {shift[0]: shift[1]} if shift else {}
    banks = {}
    for tag in active:
        offset = offsets.get(tag, 0)
        banks[tag] = Intervals([(left + offset, right + offset, row)
                                for left, right, row in gaps[tag]])

    def covered(time):
        return lo <= time <= hi - 120

    counts = Counter()
    selected = {}
    for a in active:
        for al, t, a_row in banks[a].gaps:
            for b in active:
                if a == b or (omit_pair and {a, b} == FLAGGED):
                    continue
                counts["oriented"] += 1
                if not covered(t):
                    counts["outside"] += 1
                    continue
                bgap = banks[b].containing(t)
                if bgap is None:
                    counts["b_not_interior"] += 1
                    continue
                bl, br, b_row = bgap
                if stagger and abs(al - bl) <= 300:
                    counts["not_staggered"] += 1
                    continue
                counts["eligible"] += 1
                key = b, b_row
                value = t, a, a_row, al, bl, br
                if key not in selected or value < selected[key]:
                    selected[key] = value
    counts["deduplicated"] = counts["eligible"] - len(selected)

    cases = {}
    for (b, b_row), (t, a, a_row, al, bl, br) in sorted(selected.items()):
        control_rows = []
        for bcl, bcr, bc_row in banks[b].gaps:
            if bc_row == b_row:
                continue
            u = bcl + t - bl
            if not covered(u) or not bcl < u < bcr:
                continue
            if abs(u - t) > 86400 or u % 86400 // 21600 != t % 86400 // 21600:
                continue
            agap = banks[a].containing(u)
            if agap is None:
                continue
            acl, acr, ac_row = agap
            if stagger and abs(acl - bcl) <= 300:
                continue
            tight = abs((t - al) - (u - acl)) <= 120
            control_rows.append((bc_row, ac_row, int(bcr - u <= 120), int(acr - u <= 120), int(tight)))
        cases[(b, b_row)] = (a, a_row, int(br - t <= 120), tuple(control_rows))
    return dict(sorted(counts.items())), cases


def summarise(cases, tight=False):
    actual = observed = unsupported_hits = 0
    expected = crossover = Fraction(0)
    control_use = Counter()
    by_tag = defaultdict(lambda: [0, 0, Fraction(0)])
    for (tag, row), (_, _, y, controls) in cases.items():
        eligible = [item for item in controls if not tight or item[-1]]
        if not eligible:
            unsupported_hits += y
            continue
        actual += 1
        observed += y
        mean = Fraction(sum(item[2] for item in eligible), len(eligible))
        expected += mean
        crossover += Fraction(sum(item[3] for item in eligible), len(eligible))
        control_use.update((tag, item[0]) for item in eligible)
        by_tag[tag][0] += 1
        by_tag[tag][1] += y
        by_tag[tag][2] += mean
    return {
        "actual": len(cases), "matched": actual, "unmatched_hits": unsupported_hits,
        "observed": observed, "expected": str(expected),
        "difference_pp": float(100 * (observed - expected) / actual) if actual else None,
        "crossovers_pct": float(100 * crossover / actual) if actual else None,
        "unique_control_gaps": len(control_use),
        "control_gaps_also_actual": len(control_use.keys() & cases.keys()),
        "control_gaps_reused": sum(n > 1 for n in control_use.values()),
        "by_b": {tag: [n, hits, str(exp)] for tag, (n, hits, exp) in sorted(by_tag.items())},
    }


def variants(panel):
    tags = panel[0]
    yield "primary", {}
    yield "all_return_separations", {"stagger": False}
    for tag in tags:
        yield f"without_{tag}", {"omit": tag}
    if FLAGGED <= set(tags):
        yield "without_flagged_pair", {"omit_pair": True}
    for tag in tags:
        for offset in (-120, 120):
            yield f"clock_{tag}_{offset:+}", {"shift": (tag, offset)}


def run(gaps):
    reports, rosters = {}, {}
    for name, panel in PANELS.items():
        reports[name], rosters[name] = {}, {}
        for label, settings in variants(panel):
            exclusions, cases = select(gaps, panel, **settings)
            cohort = reports[name][label] = {"screens": exclusions, **summarise(cases)}
            rosters[name][label] = cases
            if label == "primary":
                cohort["tight_a_age"] = summarise(cases, tight=True)
                subset = {key: case for key, case in cases.items() if any(c[-1] for c in case[-1])}
                cohort["primary_on_tight_subset"] = summarise(subset)
    return reports, rosters


def verdict(reports):
    close = reports["close"]["primary"]
    decoy = reports["decoy"]["primary"]
    if any(result["matched"] < 20 or len(result["by_b"]) < 3 for result in (close, decoy)):
        return "unsupported"
    effects = [result["difference_pp"] for key, result in reports["close"].items()
               if key.startswith(("without_", "clock_"))]
    minimum = close["difference_pp"]
    if (minimum >= 5 and all(effect is not None and effect > 0 for effect in effects)
            and decoy["difference_pp"] < min(minimum, 5)):
        return "robust on this manifest"
    return "material excess not established"


def main():
    reports, rosters = run(load())
    if sys.argv[1:] == ["--cases"]:
        for panel, modes in rosters.items():
            for mode, cases in modes.items():
                for key, case in cases.items():
                    print(json.dumps([panel, mode, key, case]))
    elif not sys.argv[1:]:
        print(json.dumps(reports, indent=2))
        print("VERDICT:", verdict(reports))
    else:
        raise SystemExit("usage: score.py [--cases]")


if __name__ == "__main__":
    main()
