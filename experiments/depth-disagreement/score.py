"""T-1692. Compare opposite forecasts on two pinned ADEON tables. Python 3.9+."""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

ADEON = Path(__file__).resolve().parents[1] / "adeon"
PINS = {
    "vertical-forecasts.csv": "2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003",
    "test-files.csv": "ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e",
    "season-dives.csv": "eb491f956eee8dcbdaaa1a94429d2b60926bd0796557384926c95cad6ae99df8",
    "season-files.csv": "45f06b655841253882d47c0efbb6ab65ad8ced90699f3ea620237b3ebb818cda",
}


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[path.name]:
        raise ValueError(f"Unexpected bytes in {path.name}")
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def inventory(rows, files, separate):
    """Match one 4-channel file or all four single channels to each recording."""
    channels = defaultdict(set)
    digests = set()
    for f in files:
        name = Path(f["file"]).name
        if separate:
            unit, channel, stamp, suffix = name.split(".")
            name = ".".join((unit, stamp, suffix))
        else:
            channel = "all"
        channels[name].add(channel)
        digests.add(f["sha256"])
    expected = set("1234") if separate else {"all"}
    keys = set()
    for r in rows:
        rec = r["recording"]
        if channels[rec] != expected or rec.split(".")[1][:8] != r["station_day"][-8:]:
            raise ValueError(f"Check file or date for {rec}")
        if not separate:
            key = rec, r["second"], r["whale"]
            if key in keys:
                raise ValueError(f"Duplicate forecast {key}")
            keys.add(key)
    dates = {r["station_day"][-8:] for r in rows}
    print(len(rows), "rows,", len({r["recording"] for r in rows}), "recordings,",
          len(dates), "dates,", len(files), "files in manifest")
    return dates, digests


def forecasts(row, reference):
    """No outcome is read here. Rates positive down, depths in metres."""
    v, u, d, a, o = (float(row[k] or "nan") for k in
                     ("last_rate", "rate_before", "depth_m", "neighbours_depth_m", reference))
    if not all(map(math.isfinite, (v, u, d, a, o))):
        return None
    x = d / 500
    p = .29 + .332*v + .189*u - .125*x - .087*min(d, 300)/300 - .066*x*x
    near, old = a - d, o - d
    s = (near > 0) - (near < 0)
    step = .128 * min(abs(near), abs(old)) / 500
    return p, near, old, s, step, v


def cases(table, reference):
    counts, opposing, complete = Counter(), [], []
    for line, row in enumerate(table, 2):
        f = forecasts(row, reference)
        if f is None:
            counts["missing depth or history"] += 1
            continue
        y = float(row["next_rate"] or "nan")
        if not math.isfinite(y):
            counts["missing outcome"] += 1
            continue
        p, near, old, s, step, v = f
        rec = row["recording"]
        r = dict(day=row["station_day"][-8:], rec=rec, site=row["station_day"][:3],
                 line=line, own=(p-y)**2, current=(p+.128*near/500-y)**2,
                 older=(p+.128*old/500-y)**2)
        complete.append(r)
        if near == 0 or old == 0:
            counts["depth tie"] += 1
        elif near * old > 0:
            counts["agreement"] += 1
        else:
            counts["opposite"] += 1
            opposing.append(dict(r, current=(p+s*step-y)**2, older=(p-s*step-y)**2,
                                 side=s, already=v*s > 0, toward=y*s > 0, step2=step**2))
    print("screen", dict(counts))
    return opposing, complete


def groups(rows, key):
    out = defaultdict(list)
    for r in rows:
        out[r[key]].append(r)
    return out


def losses(rows, by=None):
    """Within a date, optionally give each recording or direction equal weight."""
    blocks = list(groups(rows, by).values()) if by else [rows]
    return [fmean(fmean(r[k] for r in b) for b in blocks) for k in ("own", "current", "older")]


def summary(label, rows, by=None):
    daily = groups(rows, "day")
    if by == "side":
        daily = {k: v for k, v in daily.items() if len(groups(v, "side")) == 2}
    if not daily:
        print(label, "no cases")
        return
    scores = [losses(daily[k], by) for k in sorted(daily)]
    own, current, older = map(fmean, zip(*scores))
    print(f"{label} n={sum(map(len, daily.values()))} dates={len(scores)} "
          f"own {own:.9f} current {current:.9f} older {older:.9f} "
          f"gains {older-current:+.9f} {own-current:+.9f}")
    return scores


def wins(rows):
    return sum(r["current"] < r["older"] for r in rows)


def assess(rows):
    dates = groups(rows, "day")
    side_dates = [len({r["day"] for r in rows if r["side"] == s}) for s in (-1, 1)]
    print("dates current shallower/deeper", *side_dates)
    if not dates:
        print("inconclusive")
        return
    print("date files n shallower deeper wins misses ties toward already gains(old,own)")
    for day, rr in sorted(dates.items()):
        own, current, older = losses(rr)
        ties = sum(r["current"] == r["older"] for r in rr)
        down = sum(r["side"] > 0 for r in rr)
        print(day, len(groups(rr, "rec")), len(rr), len(rr)-down, down, wins(rr),
              len(rr)-wins(rr)-ties, ties, sum(r["toward"] for r in rr),
              sum(r["already"] for r in rr), f"{older-current:+.7f} {own-current:+.7f}")
    print("wins, ties, toward", wins(rows), sum(r["current"] == r["older"] for r in rows),
          sum(r["toward"] for r in rows))
    for label, key in [("largest miss", min), ("largest win", max)]:
        r = key(rows, key=lambda x: x["older"] - x["current"])
        print(label, "line", r["line"], r["rec"], "older-current", r["older"]-r["current"])
    scores = summary("primary", rows)
    daily = [(o-c, b-c) for b, c, o in scores]
    n = len(daily)
    rng = random.Random(1257)
    draws = [tuple(map(fmean, zip(*rng.choices(daily, k=n)))) for _ in range(20000)]
    clear, failed = True, False
    for i, label in enumerate(("older", "own")):
        v = [pair[i] for pair in daily]
        boot = sorted(x[i] for x in draws)
        omit = [fmean(v[:j]+v[j+1:]) for j in range(n)] if n > 1 else [0.]
        print(label, "positive dates", sum(x > 0 for x in v), "CI", boot[499], boot[19499],
              "omit range", min(omit), max(omit))
        failed |= fmean(v) <= 0
        clear &= boot[499] > 0 and min(omit) > 0
    adequate = len(rows) >= 30 and n >= 10 and min(side_dates) >= 5
    print("verdict", "inconclusive" if not adequate else "failed" if failed
          else "passed" if clear else "unresolved")
    # Gain(k) = k * (older - current)/2 - k^2 mean(step^2).
    slope = fmean(pair[0] for pair in daily)/2
    cost = fmean(fmean(r["step2"] for r in rr) for rr in dates.values())
    print("slope, cost, ceiling", slope, cost, max(slope, 0)**2/(4*cost))
    summary("recording", rows, "rec")
    summary("balanced", rows, "side")
    summary("not already", [r for r in rows if not r["already"]])
    summary("BLE", [r for r in rows if r["site"] == "ble"])
    summary("omit 20200615", [r for r in rows if r["day"] != "20200615"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory with the two #1522 CSV files")
    folder = parser.parse_args().folder
    recent = read(ADEON / "vertical-forecasts.csv")
    early = read(folder / "season-dives.csv")
    d1, h1 = inventory(recent, read(ADEON / "test-files.csv"), False)
    d2, h2 = inventory(early, read(folder / "season-files.csv"), True)
    if d1 & d2 or h1 & h2:
        raise ValueError("Shared dates or audio hashes")
    for season, table, column in [("2019-20", recent, "earlier_depth_m"),
                                  ("2017-18", early, "older_depth_m")]:
        print(season)
        opposing, complete = cases(table, column)
        assess(opposing)
        summary("all complete untrimmed", complete)
