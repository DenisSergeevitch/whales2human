"""Replay the wide-pair shared-depth contrast and bound delay conversion error."""
import argparse
import csv
import hashlib
import io
import os
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
ROOT = Path(__file__).resolve().parents[2]
FILES = {
    "season-minutes.csv": "cd673aa9255b8342a3e1c40e25365f09e6313b23",
    "season-pairs.csv": "5780ffeb08721ac7688b14be0aa1877954cfb866",
    "vertical-minutes.csv": "66410e0e52ab5a5f1c1f25742ef88c5b2d5110b7",
    "heading-pairs.csv": "005a23a981c3627c53d7ec464b07e7dbd4d7c541",
    "corrected/season-minutes.csv": "9c74a7ffa75b37951199c2294f5cb76cac800de0",
    "corrected/vertical-minutes.csv": "c829462798c652e33979599bff3324fb660203d2",
}
SEASONS = (("2017–18", "season-minutes.csv", "season-pairs.csv"),
           ("2019–20", "vertical-minutes.csv", "heading-pairs.csv"))
FLOORS = dict(ble=868, sav=790, wil=460, chb=401, jax=317, hat=291, vac=212)
HEAVY = ("20180910", "20200615")


def read(name):
    data = subprocess.check_output(
        ["git", "show", f"{BASE}:experiments/adeon/{name}"], cwd=ROOT,
    )
    if hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != FILES[name]:
        raise ValueError(f"Unexpected bytes: {name}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))


def group_dates(records):
    parents = {}

    def root(date):
        while date in parents:
            date = parents[date]
        return date

    crossings = set()
    for row in records:
        start = datetime.strptime(row["recording"].split(".")[-2], "%Y%m%dT%H%M%SZ")
        date = start.strftime("%Y%m%d")
        if date != row["station_day"][3:]:
            raise ValueError(f"Inconsistent station-day: {row['recording']}")
        end = start + timedelta(minutes=int(row["minutes"]), microseconds=-1)
        date_after = end.strftime("%Y%m%d")
        if date_after != date:
            crossings.add((date, date_after))

    for start, end in sorted(crossings):
        parents[root(end)] = root(start)
    return root, crossings


class Minutes:
    def __init__(self, rows):
        self.rows = rows
        self.keys = {}
        self.tracks = defaultdict(dict)
        self.site = defaultdict(list)
        day = []
        track_day = {}
        for i, row in enumerate(rows):
            rec, track, minute, station_day = (
                row["recording"], row["whale"], int(row["minute"]), row["station_day"]
            )
            site = station_day[:3]
            if ((rec, track, minute) in self.keys or site not in FLOORS
                    or track_day.setdefault(rec, station_day) != station_day):
                raise ValueError(f"Inconsistent minute key/site/day: {rec}/{track}/{minute}")
            self.keys[rec, track, minute] = i
            self.tracks[rec, track][minute] = i
            self.site[site].append(i)
            day.append(station_day)
        self.day = np.asarray(day)
        self.depth = np.array([float(r["depth"]) for r in rows])
        self.far = np.array([float(r["range"]) for r in rows])
        self.floor = np.array([FLOORS[d[:3]] for d in self.day])
        if not (np.isfinite(self.depth).all() and np.isfinite(self.far).all()
                and (self.far >= 0).all()):
            raise ValueError("Nonfinite depth or invalid horizontal range")
        self.mean, self.sd = np.empty_like(self.depth), np.empty_like(self.depth)
        for indices in self.site.values():
            values = self.depth[indices]
            if not values.std() > 0:
                raise ValueError("Degenerate site-season depth scale")
            self.mean[indices], self.sd[indices] = values.mean(), values.std()
        self.z = (self.depth - self.mean) / self.sd

    def control(self, i):
        indices = np.asarray(self.site[self.day[i][:3]])
        use = ((self.day[indices] != self.day[i])
               & (self.far[indices] >= self.far[i] * .9)
               & (self.far[indices] <= self.far[i] * 1.1))
        return indices[use]

    def pool(self, indices):
        pools = {}
        indices = sorted(set(indices))
        for i in indices:
            key = self.day[i], self.far[i]
            if key not in pools:
                pools[key] = self.control(i)
        return {i: pools[self.day[i], self.far[i]] for i in indices}

    def path(self, depth):
        return 4 * self.floor * depth / (
            np.hypot(self.far, self.floor + depth) + np.hypot(self.far, self.floor - depth)
        )

    def endpoint_z(self, width):
        ambiguous = (self.depth < 0) | (self.depth > self.floor)
        depth = np.clip(self.depth, 0, self.floor)
        length = self.path(depth)
        max_length = self.path(self.floor)

        def water_depth(path):
            half = path / 2
            denominator = (self.floor - half) * (self.floor + half)
            # At zero horizontal range, depth equals half the excess length.
            ratio = np.divide(self.far ** 2, denominator,
                              out=np.zeros_like(half), where=self.far != 0)
            return np.clip(half * np.sqrt(1 + ratio), 0, self.floor)

        lower = water_depth(length * (1 - width / 1500))
        upper = water_depth(np.minimum(length * (1 + width / 1500), max_length))
        lower[ambiguous], upper[ambiguous] = 0, self.floor[ambiguous]
        return (lower - self.mean) / self.sd, (upper - self.mean) / self.sd, ambiguous


def product_bounds(a, b):
    values = [x * y for x in a for y in b]
    return min(values), max(values)


def legacy_opportunities(legacy, pairs):
    candidates = []
    pair_keys = set()
    for row in pairs:
        if float(row["degrees_apart"]) < 20:
            continue
        rec, a, b = row["recording"], row["whale_a"], row["whale_b"]
        key = rec, *sorted((a, b))
        if key in pair_keys:
            raise ValueError(f"Duplicate wide pair: {key}")
        pair_keys.add(key)
        left, right = legacy.tracks[rec, a], legacy.tracks[rec, b]
        for minute in sorted(left.keys() & right.keys()):
            i, j = left[minute], right[minute]
            candidates.append((rec, a, b, minute, i, j))
    pools = legacy.pool(i for *_, a, b in candidates for i in (a, b))
    return candidates, [x for x in candidates if min(len(pools[i]) for i in x[-2:]) >= 20], pools


def prepare(name, minute_name, pair_name, cases):
    legacy = Minutes(read(minute_name))
    corrected = Minutes(read("corrected/" + minute_name))
    candidates, supported, legacy_pools = legacy_opportunities(legacy, read(pair_name))
    joined = []
    for rec, a, b, minute, _, _ in supported:
        i, j = [corrected.keys.get((rec, track, minute)) for track in (a, b)]
        if i is None or j is None:
            cases.append((name, rec, a, b, minute, "missing corrected row"))
        else:
            joined.append((rec, a, b, minute, i, j))
    donors = corrected.pool(i for *_, a, b in joined for i in (a, b))
    eligible = []
    for rec, a, b, minute, i, j in joined:
        if min(len(donors[k]) for k in (i, j)) < 20:
            cases.append((name, rec, a, b, minute, "fewer than 20 corrected donor minutes"))
        else:
            eligible.append((rec, a, b, minute, i, j))
    for rec, a, b, minute, i, j in candidates:
        if min(len(legacy_pools[k]) for k in (i, j)) < 20:
            cases.append((name, rec, a, b, minute, "fewer than 20 legacy donor minutes"))
    legacy_values = [
        (legacy.day[i], legacy.z[i] * legacy.z[j],
         legacy.z[legacy_pools[i]].mean() * legacy.z[legacy_pools[j]].mean())
        for *_, i, j in supported
    ]
    print(f"{name}: {len(candidates)} complete wide pair-minutes, "
          f"{len(supported)} legacy-supported, {len(joined)} corrected joins, "
          f"{len(eligible)} with corrected control support")
    return legacy_values, (name, corrected, donors, eligible)


def evaluate(season, width, date_group, cases=None):
    name, corrected, donors, eligible = season
    lower, upper, ambiguous = corrected.endpoint_z(width)
    indices = {i for *_, a, b in eligible for i in (a, b)}
    pools = {
        i: (corrected.z[donors[i]].mean(), lower[donors[i]].mean(),
            upper[donors[i]].mean(), int(ambiguous[donors[i]].sum()))
        for i in indices
    }
    results = []
    for rec, a, b, minute, i, j in eligible:
        control_a, low_a, high_a, ambiguous_a = pools[i]
        control_b, low_b, high_b, ambiguous_b = pools[j]
        real = corrected.z[i] * corrected.z[j]
        control = control_a * control_b
        real_low, real_high = product_bounds((lower[i], upper[i]), (lower[j], upper[j]))
        control_low, control_high = product_bounds((low_a, high_a), (low_b, high_b))
        day = corrected.day[i]
        result = (real, control, real - control, real_low - control_high, real_high - control_low)
        results.append((name, day, date_group(day[3:]), result))
        if cases is not None and (ambiguous[i] or ambiguous[j] or ambiguous_a or ambiguous_b):
            cases.append((name, rec, a, b, minute, f"ambiguous depth: real "
                          f"{int(ambiguous[i]) + int(ambiguous[j])}, donors {ambiguous_a}+{ambiguous_b}"))
    return results


def summary(rows):
    groups = defaultdict(list)
    for _, _, date, values in rows:
        groups[date].append(values)
    grouped = [np.asarray(groups[d]) for d in sorted(groups)]
    sums = np.array([x.sum(axis=0) for x in grouped])
    counts = np.array([len(x) for x in grouped])
    sample = np.random.default_rng(2370).integers(len(grouped), size=(10000, len(grouped)))
    draws = sums[sample].sum(axis=1) / counts[sample].sum(axis=1)[:, None]
    percentiles = np.quantile(draws, (.025, .975), axis=0, method="linear")
    return sums.sum(axis=0) / counts.sum(), percentiles


def show(label, rows):
    value, ci = summary(rows)
    print(f"{label}: {len(rows)} pair-minutes, {len({r[1] for r in rows})} station-days, "
          f"{len({r[2] for r in rows})} date groups; "
          f"real {value[0]:+.6f}, control {value[1]:+.6f}, nominal {value[2]:+.6f} "
          f"[{ci[0, 2]:+.6f}, {ci[1, 2]:+.6f}], envelope [{value[3]:+.6f}, {value[4]:+.6f}], "
          f"lower endpoint CI [{ci[0, 3]:+.6f}, {ci[1, 3]:+.6f}]")
    return value, ci


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    cases = []
    legacy, seasons = [], []
    for spec in SEASONS:
        baseline, season = prepare(*spec, cases)
        legacy.extend(baseline)
        seasons.append(season)
    old_dates = {r[0] for r in legacy}
    old_real = np.mean([r[1] for r in legacy])
    old_control = np.mean([r[2] for r in legacy])
    print(f"Legacy: {len(legacy)} pair-minutes on {len(old_dates)} station-days; "
          f"real {old_real:+.6f}, control {old_control:+.6f}, excess {old_real - old_control:+.6f}")
    if (len(legacy), len(old_dates), round(old_real - old_control, 2)) != (2361, 35, .19):
        raise ValueError("Legacy replay does not match T-2370")

    date_group, crossings = group_dates(r for _, season, _, _ in seasons for r in season.rows)
    print("Midnight links:", ", ".join(f"{a}/{b}" for a, b in sorted(crossings)) or "none")
    rows = [r for season in seasons for r in evaluate(season, 30, date_group, cases)]
    retained_days = {r[1] for r in rows}
    print(f"Retained: {len(rows)}/{len(legacy)} pair-minutes, "
          f"{len(retained_days)}/{len(old_dates)} station-days; "
          f"{sum('ambiguous depth:' in case[-1] for case in cases)} scored cases with geometric ambiguity")
    if min(len(rows) / len(legacy), len(retained_days) / len(old_dates)) < .95:
        raise ValueError("Corrected coverage below 95% of legacy")
    pooled, pooled_ci = show("Corrected pooled at ±30 m/s", rows)
    for name, *_ in seasons:
        show(name, [r for r in rows if r[0] == name])
    for removed in ((HEAVY[0],), (HEAVY[1],), HEAVY):
        omit = {date_group(day) for day in removed}
        _, delete_ci = show("Without " + " and ".join(removed), [r for r in rows if r[2] not in omit])
    deleted = [
        (float(np.mean([r[3][3] for r in rows if r[2] != date])), date)
        for date in sorted({r[2] for r in rows})
    ]
    print(f"Leave-one-group-out lower bounds: {min(deleted)[0]:+.6f} without {min(deleted)[1]} "
          f"to {max(deleted)[0]:+.6f} without {max(deleted)[1]}")
    # Each admissible interval grows with width, so the lower bound is nonincreasing.
    if pooled[3] > 0:
        tipping = ">30"
    else:
        lo, hi = -1, 30
        while hi - lo > 1:
            width = (lo + hi) // 2
            lower = np.mean([r[3][3] for season in seasons for r in evaluate(season, width, date_group)])
            if lower <= 0:
                hi = width
            else:
                lo = width
        tipping = str(hi)
    print(f"First grid half-width including zero in lower bound: {tipping} m/s")
    print("Pooled fixed-sample exclusion:", "yes" if pooled[3] > 0 else "unresolved")
    print("Exclusion robust to date intervals and both deletions:",
          "yes" if min(pooled_ci[0, 3], delete_ci[0, 3]) > 0 else "unresolved")
    if args.cases:
        writer = csv.writer(sys.stdout)
        writer.writerow(("season", "recording", "track_a", "track_b", "minute", "reason"))
        writer.writerows(cases)


if __name__ == "__main__":
    main()
