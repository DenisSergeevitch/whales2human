"""Audit which search runs qualify under a pressure clock. See plan.md."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "known-stop"))
import audit as old

DAYS = {d: g for d, g in old.GROUPS.items() if d.startswith(("sw14", "sw15"))}
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def inputs(folder, wear):
    old.verify(wear, WEAR)
    with wear.open() as stream:
        limits = {
            r["tag"][-4:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
            for r in csv.DictReader(stream)
        }
    pins = {}
    for name in ("inputs.sha256", "last-ascent.sha256"):
        for line in (ROOT / name).read_text().splitlines():
            if line and not line.startswith("#"):
                digest, path = line.split(maxsplit=1)
                pins[path] = digest
    tracks = {}
    tags = {t for groups in DAYS.values() for g in groups for t in g}
    for t in sorted(tags - {"sw15_078d"}):
        file = f"S06/{t}prh10.mat"
        old.verify(folder / file, pins[file])
        mat = loadmat(folder / file, squeeze_me=True, variable_names=["p", "fs"])
        if mat["fs"] != 10:
            raise ValueError(t)
        p = mat["p"]
        first, stop = limits[t[-4:]]
        stop = min(
            stop,
            len(p) // 10 - 30,
            old.FLAGS.get(t[-4:], np.inf),
            16316 if t.endswith("078c") else np.inf,
        )
        tracks[t] = (p, first * 10, stop * 10)
    path = folder / "clall.txt"
    old.verify(path, old.cs.SHA256)
    raw = defaultdict(dict)
    with path.open() as stream:
        next(stream)
        for line in stream:
            _, time, tag, z = line.split()
            tag = tag.strip('"')
            if tag in tags:
                raw[tag].setdefault(float(time), float(z) if z != "NA" else np.nan)
    return {t: np.array(sorted(r.items())).T for t, r in raw.items()}, tracks


def crossings(run, tracks):
    if run.tag not in tracks:
        return "absent"
    p, low, high = tracks[run.tag]
    t = np.arange(len(p)) / 10
    seam = run.tag.endswith("091a")
    if seam:
        t[64324:] += 11.23
    mid = t.searchsorted(run.start + run.length / 2, side="right") - 1
    if not low <= mid < high or p[mid] < 100:
        return "midpoint"
    shallow = np.flatnonzero(p[low : mid + 1] <= 10)
    if not shallow.size:
        return "surface"
    start = low + int(shallow[-1])
    if (seam and start < 64324 <= mid) or not np.isfinite(p[start : mid + 1]).all():
        return "gap"
    return (start, *(t[start + np.argmax(p[start : mid + 1] >= d)] for d in (30, 100)))


def matched(runs, tracks, matcher):
    out = {}
    for same in runs.values():
        hits = {r: matcher(r, tracks) for r in same}
        freq = Counter(h[0] for h in hits.values() if isinstance(h, tuple))
        for r, v in hits.items():
            out[r] = v if isinstance(v, str) or freq[v[0]] == 1 else "repeat"
    return out


def eligible(d):
    return 180 <= d < 900


def compare(rows, col=1, shift=0):
    left = [r for r in rows if eligible(r[0])]
    right = [r for r in rows if eligible(r[col] + shift)]
    n = sum(eligible(r[0]) for r in right)

    def ends(s):
        return (
            len(s),
            len({r[4] for r in s}),
            sum(-600 <= r[5] < 0 for r in s),
            sum(0 <= r[5] < 600 for r in s),
        )

    union = len(left) + len(right) - n
    return ends(left), ends(right), n, round(n / union, 4) if union else None


def run(folder, wear, matcher=crossings):
    clicks, tracks = inputs(folder, wear)
    rows = []
    missing = Counter()
    for day, groups in DAYS.items():
        runs = old.retained(day, groups, clicks, {})
        hits = matched(runs, tracks, matcher)
        print(day, Counter(v if isinstance(v, str) else "covered" for v in hits.values()))
        for a, b, lag in old.links(day, groups, runs, -np.inf, np.inf):
            x, y = hits[a], hits[b]
            if isinstance(x, str) or isinstance(y, str):
                missing["click link" if eligible(lag) else "other"] += 1
                if eligible(lag):
                    print("uncovered", day, a.label(), b.label(), x if isinstance(x, str) else y)
                continue
            offset = lag - b.start + a.start
            d30, d100 = (y[i] - x[i] + offset for i in (1, 2))
            end = lag + b.length - a.length
            rows.append((lag, d30, d100, a, b, end))
            if any(map(eligible, (lag, d30, d100))):
                print(
                    day, a.label(), b.label(), *(round(float(v), 2) for v in (lag, d30, d100, end))
                )
    print("covered ordered pairs", len(rows), "missing", missing)
    if compare(rows)[0][0] + missing["click link"] != 9:
        raise ValueError("Check original link count")
    for col in (1, 2):
        print("depth", col, compare(rows, col))
        print("strict", compare([r for r in rows if not (r[3].flags or r[4].flags)], col))
        for shift in (-3, 3):
            print("shift", shift, compare(rows, col, shift))
        for d in DAYS:
            print("without", d, compare([r for r in rows if r[3].tag[:-1] != d], col))
    return rows


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
