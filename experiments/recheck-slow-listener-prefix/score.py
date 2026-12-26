"""Audit direction eligibility on the pinned T-2038 tables."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import io
import json
from math import ceil, floor
import random
import re
import subprocess

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
SEASONS = (2022, 2023, 2024)
PRIMARY = (2022, 2024)
CLASSES = ("certified", "impossible", "indeterminate")


def blob(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"])


def tables():
    plan = blob("experiments/slow-two-ways/plan.md").decode()
    hashes = {name: digest for digest, name in re.findall(
        r"^([a-f0-9]{64})  (\d{4}-(?:bouts|listeners|recordings)\.csv)$", plan, re.M
    )}
    if len(hashes) != 9:
        raise ValueError("Expected nine published hashes")
    answer = {}
    for season in SEASONS:
        for kind in ("bouts", "listeners", "recordings"):
            name = f"{season}-{kind}.csv"
            data = blob(f"experiments/slow-listeners/{name}")
            if hashlib.sha256(data).hexdigest() != hashes[name]:
                raise ValueError(f"SHA-256 mismatch for {name}")
            answer[season, kind] = list(csv.DictReader(io.StringIO(data.decode())))
    return answer


def centiseconds(value):
    seconds, fractional = value.split(".")
    if len(fractional) != 2:
        raise ValueError(f"Unexpected timestamp precision: {value}")
    return int(seconds) * 100 + int(fractional)


def certificate(counts, pace, begin_ms, guard_ms=5):
    lower = begin_ms - guard_ms
    upper = begin_ms + guard_ms
    clicks_lower = sum(counts[:lower // 5000])
    gaps_lower = 3 * sum(value > 0 for value in pace[:lower // 10000])
    possible = counts[:(upper + 4999) // 5000]
    clicks_upper = None if 35 in possible else sum(possible)
    certified = clicks_lower >= 30 and gaps_lower >= 20
    impossible = clicks_upper is not None and clicks_upper < 30
    if certified and impossible:
        raise ValueError("Contradictory certificates")
    category = "certified" if certified else "impossible" if impossible else "indeterminate"
    return category, clicks_lower, gaps_lower, clicks_upper


EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


@dataclass(frozen=True)
class Case:
    season: int
    recording: str
    bout: int
    row: int
    week: int
    date: str
    onset_minute: int
    length: str
    group: str
    unguarded: str
    clicks_lower: int
    gaps_lower: int
    clicks_upper: int | None
    earlier: int
    before: int
    after: int

    @property
    def post(self):
        return abs(self.after - self.before)

    @property
    def pre(self):
        return abs(self.before - self.earlier)

    def audit_row(self):
        return [self.season, self.recording, self.bout, self.row, self.week,
                self.group, self.unguarded, self.clicks_lower, self.gaps_lower,
                self.clicks_upper, self.earlier, self.before, self.after]


def select(data):
    seen_recordings = set()
    inventories, cases = {}, []
    for season in SEASONS:
        durations = {}
        for row in data[season, "recordings"]:
            rec = row["recording"]
            if rec in seen_recordings:
                raise ValueError(f"Duplicate recording {rec}")
            seen_recordings.add(rec)
            durations[rec] = int(row["seconds"])
        bouts, listeners = defaultdict(list), defaultdict(list)
        for index, row in enumerate(data[season, "bouts"]):
            rec = row["recording"]
            if rec not in durations:
                raise ValueError(f"Bout without recording: {rec}")
            bouts[rec].append((centiseconds(row["begin"]), centiseconds(row["end"]), index))
        for index, row in enumerate(data[season, "listeners"]):
            rec = row["recording"]
            if rec not in durations:
                raise ValueError(f"Direction without recording: {rec}")
            if row["who"] == "listener":
                listeners[rec].append((index, row))
        inventory = Counter(recordings=len(durations))
        inventory["eligible"] = inventory["empty"] = 0
        supported = []
        for rec, intervals in bouts.items():
            seconds = durations[rec]
            token = re.search(r"\d{8}T\d{6}", rec).group()
            stamp = datetime.strptime(token[:13], "%Y%m%dT%H%M").replace(tzinfo=timezone.utc)
            week = (stamp - EPOCH).days // 7
            date = stamp.date().isoformat()
            length = "short" if seconds < 400 else "long"
            intervals.sort()
            for position, (begin, end, bout_id) in enumerate(intervals):
                inventory["bouts"] += 1
                if position and begin - intervals[position - 1][0] <= 9000:
                    inventory["separation"] += 1
                    continue
                if not 6000 <= begin <= seconds * 100 - 6000:
                    inventory["edges"] += 1
                    continue
                i = begin // 500
                if i < 37 or 5 * (i + 13) > seconds:
                    inventory["coverage"] += 1
                    continue
                if any(other_id != bout_id and other_begin // 500 <= i - 1
                       and other_end // 500 >= i - 37
                       for other_begin, other_end, other_id in intervals):
                    inventory["prior_bout"] += 1
                    continue
                inventory["eligible"] += 1
                inventory["empty"] += not listeners[rec]
                supported.append((rec, date, week, begin // 6000, length))
                for row_id, row in listeners[rec]:
                    counts = [int(value, 36) for value in row["clicks_in_5s"]]
                    pace = [int(value) for value in row["pace_in_10s_ms"].split()]
                    if len(counts) != ceil(seconds / 5) or len(pace) != ceil(seconds / 10):
                        raise ValueError(f"Unexpected bin coverage in {rec}")
                    group, lower, gaps, upper = certificate(counts, pace, begin * 10)
                    alternative = certificate(counts, pace, begin * 10, guard_ms=0)[0]
                    active = [value >= 2 for value in counts]
                    cases.append(Case(
                        season, rec, bout_id, row_id, week, date, begin // 6000, length,
                        group, alternative, lower, gaps, upper,
                        sum(active[i - 25:i - 13]), sum(active[i - 12:i]),
                        sum(active[i + 1:i + 13]),
                    ))
        inventory["eligible_recordings"] = len({x[0] for x in supported})
        inventory["eligible_dates"] = len({x[1] for x in supported})
        inventory["eligible_weeks"] = len({x[2] for x in supported})
        inventories[season] = inventory
    return cases, inventories


def week_inventory(cases):
    grouped = defaultdict(list)
    for case in cases:
        grouped[case.season, case.week, case.group].append(case)
    return [
        [season, week, group, len(rows), sum(r.post - r.pre for r in rows),
         sum(r.after - r.before for r in rows)]
        for (season, week, group), rows in sorted(grouped.items())
    ]


def mean_by_class(cases):
    return (len(cases), sum(r.post - r.pre for r in cases),
            sum(r.group == "certified" for r in cases),
            sum(r.post - r.pre for r in cases if r.group == "certified"))


def leverage(parts):
    n, total, n_cert, total_cert = map(sum, zip(*parts))
    if n_cert:
        return (total_cert / n_cert - total / n) / 12
    return None


def primary(cases):
    by_week = defaultdict(list)
    for case in cases:
        by_week[case.season, case.week].append(case)
    weeks = {key: mean_by_class(rows) for key, rows in by_week.items()}
    strata = [[weeks[key] for key in sorted(weeks) if key[0] == season] for season in PRIMARY]
    n, _, n_cert, _ = map(sum, zip(*weeks.values()))
    point = leverage(weeks.values())
    if min(n, n_cert) < 30 or sum(w[2] > 0 for w in weeks.values()) < 10:
        return point, None, None, "coverage abstention"
    rng = random.Random(39)
    draws = [leverage([rng.choice(stratum) for stratum in strata for _ in stratum])
             for _ in range(10000)]
    leave_out = [leverage([w for key, w in weeks.items() if key != dropped])
                 for dropped in weeks]
    if None in draws or None in leave_out:
        return point, None, None, "empty certified replicate"
    draws.sort()
    lo, hi = draws[floor(0.025 * 9999)], draws[ceil(0.975 * 9999)]
    if -0.030 < lo and hi < 0.030:
        verdict = "material leverage contradicted"
    elif lo > 0.030 or hi < -0.030:
        verdict = "material leverage supported"
    else:
        verdict = "material leverage unresolved"
    return point, (lo, hi), (min(leave_out), max(leave_out)), verdict


def report_group(name, cases):
    if not cases:
        print(f"  {name:<13} n=0")
        return Fraction(0)
    n = len(cases)
    post, pre = sum(r.post for r in cases), sum(r.pre for r in cases)
    signed = sum(r.after - r.before for r in cases)
    b = sum(r.before for r in cases)
    counts = (len({r.recording for r in cases}), len({(r.season, r.bout) for r in cases}),
              len({r.date for r in cases}), len({r.week for r in cases}))
    print(f"  {name:<13} n={n} rec/onsets/dates/weeks={'/'.join(map(str, counts))} "
          f"prior active={b / (12*n):.6f} post={post / (12*n):.6f} pre={pre / (12*n):.6f} "
          f"absolute={(post-pre) / (12*n):+.6f} signed={signed / (12*n):+.6f} "
          f"numerators={post-pre},{signed}")
    return Fraction(post - pre)


def report(cases, inventories):
    for name, seasons in [*((str(season), (season,)) for season in SEASONS),
                          ("Primary 2022+2024", PRIMARY), ("All seasons", SEASONS)]:
        group = [c for c in cases if c.season in seasons]
        inventory = sum((inventories[s] for s in seasons), Counter())
        print(f"{name}: {dict(inventory)}")
        totals = report_group("all", group)
        if sum(report_group(cat, [r for r in group if r.group == cat]) for cat in CLASSES) != totals:
            raise ValueError("Class decomposition failed")
        print(f"  lower click gate={sum(r.clicks_lower >= 30 for r in group)} "
              f"lower gap gate={sum(r.gaps_lower >= 20 for r in group)} "
              f"rounding-class flips={sum(r.group != r.unguarded for r in group)}")
        print(f"  certified minus all={leverage([mean_by_class(group)])}")
        print("  minute [elapsed minute, recording length]: certified/impossible/indeterminate")
        cells = defaultdict(Counter)
        for r in group:
            cells[r.onset_minute, r.length][r.group] += 1
        for key, counts in sorted(cells.items()):
            print(f"    {key[0]} {key[1]}: {'/'.join(str(counts[cat]) for cat in CLASSES)}")
    print(f"Primary leverage point / interval / leave-one-week-out / verdict: "
          f"{primary([r for r in cases if r.season in PRIMARY])}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true", help="Print case inventory for local verification")
    options = parser.parse_args()
    cases, inventories = select(tables())
    if options.audit:
        print(json.dumps({"cases": sorted(c.audit_row() for c in cases),
                          "weeks": week_inventory(cases)}))
    else:
        report(cases, inventories)


if __name__ == "__main__":
    main()
