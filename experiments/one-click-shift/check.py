"""Move a 48-mark window by one, with a moving or a shared reflection midpoint."""

from collections import defaultdict
import csv
import hashlib
from itertools import product
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "click-imprint"))
import order
from score import SHIFTS, reversed_gaps, vector

WEARERS = {
    "sw14_106a": 5720, "sw14_106b": 5719, "sw14_114a": 5979, "sw14_114b": 5987,
    "sw15_085a": 5151, "sw15_097a": 5759, "sw16_103a": None, "sw16_115b": 5712,
    "sw16_133a": 5987, "sw16_134a": 5981,
}
APRIL = {"sw15_100a": 5981, "sw15_100b": 5979}
NAMED = {"sw14_106a", "sw15_085a", "sw15_097a", "sw16_133a"}


def identities(path):
    order.check(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    names, ids = defaultdict(set), defaultdict(set)
    with path.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag = r["Tag"]
            names[tag].add(r["Name"])
            if r["IDN"] not in ("0", "9999"):
                ids[tag].add(int(r["IDN"]))
    for tag, who in (WEARERS | APRIL).items():
        key = "sw" + tag[5:]
        if who is None:
            ok = names[key] == {"UNID"} and not ids[key]
        else:
            ok = len(names[key]) == 1 and not names[key] & {"", "UNID"} and ids[key] == {who}
        if not ok:
            raise ValueError(("check wearer", tag))


def positions():
    folder = EXP / "behaviour-labels"
    data = (folder / "bouts.csv").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != (folder / "bouts.sha256").read_text().split()[0]:
        raise ValueError("check bouts.csv")
    clear = defaultdict(set)
    for r in csv.DictReader(data.decode().splitlines()):
        if r["tag_position"] == "ok" and r["tag"] in WEARERS:
            seconds = range(int(r["start_s"]), int(r["end_s"]))
            if not clear[r["tag"]].isdisjoint(seconds):
                raise ValueError("overlapping clear bouts")
            clear[r["tag"]].update(seconds)
    return clear


def pairs(times, bounds, clear):
    on, off = bounds
    if not len(times):
        return 0, 0, []
    gaps = np.diff(times)
    cuts = np.r_[0, np.flatnonzero((gaps < .25) | (gaps > 1.5)) + 1, len(times)]
    short = wear = 0
    kept = []
    for i, end in zip(cuts, cuts[1:]):
        if end - i < 49:
            short += 1
            continue
        t = times[i:i + 49]
        if t[0] < on + 48 or t[-1] > off - 48:
            wear += 1
            continue
        # Bout limits are integral, half-open seconds. Include the final instant.
        ok = clear.issuperset(range(int(t[0] - 17.4), int(t[-1] + 17.4) + 1))
        kept.append((int(i + 1), ok, t))
    return short, wear, kept


def scores(diff, rate, t):
    def trace(x):
        return np.square(vector(diff, x, rate)).sum(axis=1)

    # Reflect each window's own marks about the same midpoint for F.
    reflected = reversed_gaps(t)
    rows = []
    for x, fixed in ((t[:-1], reflected[1:]), (t[1:], reflected[:-1])):
        rows.append([*trace(x)[:3], trace(reversed_gaps(x))[0], trace(fixed)[0]])
    if not np.isfinite(rows).all():
        raise ValueError("nonfinite score")
    return np.array(rows)


def collect(root):
    assert SHIFTS[:3] == (0, -17, 17)
    identities(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    clear = positions()
    clicks, bounds, pins = order.inputs(root / "S429C/clall.txt")
    rows = []
    for tag in WEARERS:
        raw, rate, _, _ = order.record(tag, root / "S06", clicks, bounds, pins)
        short, wear, kept = pairs(clicks[tag], bounds[tag], clear[tag])
        n = sum(ok for _, ok, _ in kept)
        print(tag, "short, wear loss, position loss, clear", short, wear, len(kept) - n, n)
        diffs = {s: np.diff(raw[s].astype(float), 2, axis=0) for s in ("A", "M")}
        for rank, ok, t in kept:
            row = {s: scores(d, rate, t) for s, d in diffs.items()}
            rows.append(dict(tag=tag, rank=rank, ok=ok, **row))
    return rows


def metrics(x):
    """Columns X, -17, +17, R, F. Two starts per pair."""
    actual, minus, plus, rev, fixed = x.T
    beats_shifts = actual > np.maximum(minus, plus)
    a, b = beats_shifts & (actual > rev)
    c, d = beats_shifts & (actual > fixed)
    r, f = a != b, c != d
    return np.array([a, b, ~a & b, a & ~b, (rev[0] > actual[0]) & b,
                     a & (rev[1] > actual[1]), r, f, r & f, r & ~f, ~r & f, ~r & ~f,
                     *abs(x[1, [0, 3, 4]] - x[0, [0, 3, 4]])], dtype=float)


LABELS = "pass1 pass2 gain loss revGain revLoss separate common both onlyR onlyF neither absX absR absF".split()
NCOUNTS = LABELS.index("absX")


def grouped(tags, key):
    groups = defaultdict(list)
    for tag, values in tags.items():
        group = key(tag)
        if group is not None:
            groups[group].append(values)
    return {k: np.mean(v, axis=0) for k, v in groups.items()}


def contrast(groups, minimum):
    if len(groups) < 2:
        print("insufficient groups")
        return False
    x = np.array(list(groups.values()))
    diff = x[:, LABELS.index("separate")] - x[:, LABELS.index("common")]
    omit = (diff.sum() - diff) / (len(diff) - 1)
    signs = list(product((-1, 1), repeat=len(diff)))
    tail = np.mean(signs * diff, axis=1) >= diff.mean() - 1e-12
    positive = int((diff > 0).sum())
    print("mean", *np.round(x.mean(axis=0), 8))
    print("gap pp, positive, groups, omission pp, signs", round(100 * diff.mean(), 6),
          positive, len(diff), np.round(100 * np.array([omit.min(), omit.max()]), 6),
          int(tail.sum()), len(signs))
    return len(diff) >= minimum and positive * 2 > len(diff) and omit.min() > 0


def report(rows, sensor, clear_only):
    part = [r for r in rows if r["ok"] or not clear_only]
    print(sensor, "clear" if clear_only else "all wear", len(part), *LABELS)
    by_tag = defaultdict(list)
    examples = set()
    for row in part:
        v = metrics(row[sensor])
        by_tag[row["tag"]].append(v)
        for name in ("revGain", "revLoss"):
            if v[LABELS.index(name)] and name not in examples:
                print(name, row["tag"], "rank", row["rank"], np.round(row[sensor], 8))
                examples.add(name)
    tags = {}
    total = np.zeros(NCOUNTS, dtype=int)
    for tag, values in by_tag.items():
        counts = np.sum(values, axis=0)[:NCOUNTS].astype(int)
        print(tag, len(values), *counts)
        total += counts
        tags[tag] = np.mean(values, axis=0)
    print("pooled", len(part), *total)

    def wearer(t):
        return None if WEARERS[t] in APRIL.values() else WEARERS[t]

    def joined(t):
        return "May" if t in ("sw16_133a", "sw16_134a") else t[:-1]

    decisions = {}
    for name, key, minimum in (("date", lambda t: t[:-1], 5), ("wearer", wearer, 4),
                               ("joined", joined, 5), ("named", lambda t: wearer(t) if t in NAMED else None, 4)):
        groups = grouped(tags, key)
        print(name)
        for k, v in groups.items():
            print(k, *np.round(v, 8))
        decisions[name] = contrast(groups, minimum)
    if clear_only and sensor == "A":
        print("Primary prediction supported", decisions["date"] and decisions["wearer"])


if __name__ == "__main__":
    sample = collect(Path(sys.argv[1]))
    for channel in ("A", "M"):
        for primary in (True, False):
            report(sample, channel, primary)
