"""How far can a changing choice beat every fixed one? Standard library only."""
import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"


def best_gain(forecast, alternatives, target=None, switches=0):
    """Minimum excess absolute loss over the candidate, summed over a block.

    alternatives[t][j] is choice j's forecast at t. All positions have the
    same weight here. Return the sharp ceiling if no targets are supplied.
    At most 'switches' changes between rules are allowed in time order.
    """
    if target is None:
        target = forecast
    if not forecast or switches < 0 or not alternatives or not alternatives[0]:
        raise ValueError("need a nonempty block, alternatives and switches >= 0")
    n = len(alternatives[0])
    best = [[0] * n for _ in range(switches + 1)]
    for f, options, y in zip(forecast, alternatives, target, strict=True):
        if len(options) != n:
            raise ValueError("ragged alternatives")
        delta = [abs(u-y) - abs(f-y) for u in options]
        for k in reversed(range(switches + 1)):
            change = min(best[k-1]) if k else float("inf")
            best[k] = [d + min(keep, change) for keep, d in zip(best[k], delta)]
    return min(best[-1])


class Case(NamedTuple):
    run: str
    recorder: str
    stamp: str
    minute: int
    b: int
    x: int
    y: int
    motion: int
    angle10: int
    kind: str
    h: int
    fx: int
    fy: int
    fast_id: int
    f: int
    slow: int
    status: str
    target: int | None


def verify():
    lines = (HERE / "inputs.sha256").read_text().splitlines()
    if len(lines) != 97:
        raise ValueError("incomplete manifest")
    for line in lines:
        digest, path = line.split()
        if hashlib.sha256((DATA / path).read_bytes()).hexdigest() != digest:
            raise ValueError(path)


def rows(folder, rec):
    with gzip.open(DATA / folder / (rec + ".csv.gz"), "rt") as file:
        yield from csv.DictReader(file)


def predict(minutes, m, b, eligible):
    """Make the decision with whole-track screening already fixed."""
    now = minutes[m]
    good = sorted(i for i, r in now.items() if i in eligible and
                  r["depth"] and r["bearing"] and r["interval"])
    if b not in good:
        return "track or current measurement"
    prior = minutes.get(m-1, {}).get(b, {}).get("depth")
    if not prior:
        return "no focal history"
    good.remove(b)
    if len(good) < 2:
        return "too few companions"

    def angle(pair):
        bearings = [round(float(now[i]["bearing"]) * 10) for i in (b, *pair)]
        return min(abs((i-j+1800) % 3600-1800) for i, j in combinations(bearings, 2))

    x, y = max(combinations(good, 2), key=angle)
    gap = angle((x, y))
    if gap < 200:
        return "bearing"
    ix, iy = (float(now[i]["interval"]) for i in (x, y))
    if ix == iy:
        return "equal pace"
    d = int(now[b]["depth"])
    h = 2*d - int(prior)
    fx, fy = (min(h+10, max(h-10, int(now[i]["depth"]))) for i in (x, y))
    fast_id, f, slow = (x, fx, fy) if ix < iy else (y, fy, fx)
    motion = (d > int(prior)) - (d < int(prior))
    return x, y, motion, gap, h, fx, fy, fast_id, f, slow


def replay(ble, count):
    with (DATA / "days.csv").open() as file:
        kinds = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(file)
                 if r["recorder"].startswith("BLE") == ble}
    runs, last = {}, None
    for d in sorted({d for _, d in kinds}):
        current = datetime.strptime(d, "%Y%m%d")
        if last is None or (current-last).days > 1:
            start = d
        runs[d], last = start, current
    for rec in sorted({rec for rec, _ in kinds}):
        files = {r["recording"]: r for r in rows("recordings", rec)}
        allowed = defaultdict(set)
        for r in rows("whales", rec):
            if int(r["steady"] or 0) >= 60 and .5 <= float(r["uneven"] or 0) < 10:
                allowed[r["recording"]].add(int(r["whale"]))
        tables = defaultdict(lambda: defaultdict(dict))
        for r in rows("minutes", rec):
            table = tables[r["recording"]][int(r["minute"])]
            i = int(r["whale"])
            assert i not in table
            table[i] = r
        for stamp, minutes in sorted(tables.items()):
            kind = kinds[rec, stamp[:8]]
            seconds = int(files[stamp]["seconds"])
            prefix = {}
            for m, now in sorted(minutes.items()):
                prefix[m] = now
                if (kind == "other" or seconds < 60*(m+1) or
                        float(files[stamp]["fit"] or 0) < 70):
                    count["file, day or short minute"] += len(now)
                    continue
                for b in sorted(now):
                    result = predict(prefix, m, b, allowed[stamp])
                    assert result == predict(minutes, m, b, allowed[stamp])
                    if isinstance(result, str):
                        count[result] += 1
                        continue
                    target = minutes.get(m+2, {}).get(b, {}).get("depth")
                    status = ("short" if seconds < 60*(m+3) else
                              "missing" if not target else "scored")
                    count[status] += 1
                    yield Case(runs[stamp[:8]], rec, stamp, m, b, *result[:4],
                               kind, *result[4:], status,
                               int(target) if status == "scored" else None)


def group(data, key):
    bins = defaultdict(list)
    for row in data:
        bins[key(row)].append(row)
    return dict(sorted(bins.items()))


def block_id(c, motion=False):
    return c.recorder, c.stamp, c.b, c.x, c.y, c.motion if motion else None


def block(rows):
    """Chronological order. Targets are fixed when observed."""
    forecasts = [c.f for c in rows]
    options = [(c.fx, c.fy, min(c.fx, c.fy), max(c.fx, c.fy)) for c in rows]
    low = [c.slow if c.target is None else c.target for c in rows]
    high = [c.f if c.target is None else c.target for c in rows]
    assert all(0 <= a <= 1500 and 0 <= b <= 1500 or a == b
               for a, b, _, _ in options)
    return dict(
        track=best_gain(forecasts, [r[:2] for r in options]),
        depth=best_gain(forecasts, [r[2:] for r in options]),
        cap=best_gain(forecasts, options),
        one=best_gain(forecasts, options, switches=1),
        lower=best_gain(forecasts, options, low),
        upper=best_gain(forecasts, options, high),
        lower1=best_gain(forecasts, options, low, 1),
        upper1=best_gain(forecasts, options, high, 1),
    )


def average(values):
    return {k: mean(r[k] for r in values) for k in values[0]}


def show(label, values):
    print(label, *(f"{k}={v:.6f}" for k, v in values.items()))


def summarize(label, data, motion=False, detail=False):
    if not data:
        print(label, "empty")
        return
    blocks = group(data, lambda c: block_id(c, motion))
    scores = {k: block(rows) for k, rows in blocks.items()}
    runs = group(data, lambda c: c.run)
    files = group(data, lambda c: (c.recorder, c.stamp))
    print(label, "rows/files/dates/runs/blocks", len(data), len(files),
          len({c.stamp[:8] for c in data}), len(runs), len(blocks),
          "differing", sum(c.f != c.slow for c in data))
    for metric in ("cap", "one"):
        active = [k for k, s in scores.items() if s[metric] > 0]
        print(metric, "positive blocks/rows/runs", len(active),
              sum(len(blocks[k]) for k in active),
              len({blocks[k][0].run for k in active}))
    if detail:  # Post-score descriptions of the blocks supporting the ceiling
        diff = Counter(sum(c.f != c.slow for c in rows) for rows in blocks.values())
        print("blocks by number of differing decisions", sorted(diff.items()))
        print("singleton blocks", sum(len(rows)==1 for rows in blocks.values()))
        for metric, gain in [("cap","lower"), ("one","lower1")]:
            support = [k for k, s in scores.items() if s[metric] > 0]
            sign = Counter((scores[k][gain]>0) - (scores[k][gain]<0) for k in support)
            print(metric, "differing in support",
                  sum(c.f != c.slow for k in support for c in blocks[k]),
                  "won/tied/lost blocks", sign[1], sign[0], sign[-1])
        print("positive gain or positive single-change ceiling:",
              "recorder file B X Y cap gain cap1 gain1")
        for k, s in scores.items():
            if s["lower"]>0 or s["one"]>0:
                print(*k[:5], s["cap"], s["lower"], s["one"], s["lower1"])
    per_file = {}
    include_losses = all(c.target is not None for c in data)
    for key, rows in files.items():
        sums = Counter()
        for bid in {block_id(c, motion) for c in rows}:
            sums.update(scores[bid])
        values = {k: v/len(rows) for k, v in sorted(sums.items())}
        if include_losses:
            for pred in ("h", "f", "slow", "deep", "mid"):
                guesses = [(c.fx+c.fy)/2 if pred == "mid" else
                           max(c.fx, c.fy) if pred == "deep" else getattr(c, pred)
                           for c in rows]
                values[pred] = mean(abs(g-c.target) for g, c in zip(guesses, rows))
        per_file[key] = values
    per_run = {}
    for run, rows in runs.items():
        keys = sorted({(c.recorder, c.stamp) for c in rows})
        per_run[run] = average([per_file[key] for key in keys])
    show("panel", average(list(per_run.values())))
    if not detail:
        return
    show("flat", {k: sum(s[k] for s in scores.values())/len(data)
                  for k in next(iter(scores.values()))})
    print("dates", *sorted({c.stamp[:8] for c in data}))
    print("run n blocks+ cap gain cap1 gain1 cap_omit gain_omit")
    for run, values in per_run.items():
        omitted = average([v for k, v in per_run.items() if k != run]) if len(runs)>1 else {}
        npos = sum(s["cap"] > 0 and blocks[k][0].run == run for k, s in scores.items())
        print(run, len(runs[run]), npos,
              *(f"{values[k]:.6f}" for k in ("cap", "lower", "one", "lower1")),
              *(f"{omitted[k]:.6f}" for k in ("cap", "lower") if omitted))


def coverage():
    """Post-score audit: what prevents a three-depth comparison elsewhere?"""
    with (DATA / "days.csv").open() as file:
        kinds = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(file)
                 if not r["recorder"].startswith("BLE")}
    print("Outside BLE: recorder file minute depths kind min_gap_degrees prior_B_count")
    n = 0
    for rec in sorted({r for r, _ in kinds}):
        depths = defaultdict(dict)
        for r in rows("minutes", rec):
            if r["depth"]:
                depths[r["recording"], int(r["minute"])][r["whale"]] = r["bearing"]
                n += 1
        for (stamp, m), now in sorted(depths.items()):
            if len(now) >= 3:
                bearings = [round(10*float(v)) for v in now.values()]
                gap = min(abs((a-b+1800)%3600-1800) for a,b in combinations(bearings,2))
                prior = depths.get((stamp,m-1), {})
                print(rec, stamp, m, len(now), kinds[rec,stamp[:8]], gap/10,
                      len(now.keys() & prior.keys()))
    print("nonempty depth cells", n)


def main():
    verify()
    dump = "--cases" in sys.argv
    writer = csv.writer(sys.stdout)
    if dump:
        writer.writerow(Case._fields)
    for ble in [True, False]:
        counts = Counter()
        data = list(replay(ble, counts))
        if dump:
            writer.writerows(data)
            continue
        print("BLE" if ble else "Other deployments")
        print("screen", sum(counts.values()), dict(counts))
        scored = [c for c in data if c.target is not None]
        summarize("scored", scored, detail=True)
        summarize("motion", scored, motion=True)
        summarize("40 degrees", [c for c in scored if c.angle10 >= 400])
        summarize("sperm", [c for c in scored if c.kind == "sperm"])
        summarize("all issued", data)
    if not dump:
        coverage()


if __name__ == "__main__":
    main()
