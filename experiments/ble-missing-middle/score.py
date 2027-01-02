"""T-3326. Rebuild the comparison from the seven files in plan.md."""

import argparse
import csv
import gzip
import hashlib
import itertools
import math
import statistics
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "whale-minutes"
IDS = ("BLE2018-384", "BLE2019-705")
HZ = 16000
START = date(2019, 10, 28)
SHIFTS = (0, 120, -120)
flow = Counter()


class Mark(NamedTuple):
    t: int  # samples since start of common minute
    b: int  # bearing, tenths of degrees
    s: int  # level, tenths of a dB


class Triple(NamedTuple):
    w: int
    r: int
    i: int  # centre index in witness track in this minute
    mid: Mark
    left: Mark  # target flanks
    right: Mark
    pred: int
    bearing: float


def verify(folder):
    pins = (HERE / "plan.md").read_text().split("SHA-256\n\n")[1].splitlines()[1:-1]
    if len(pins) != 7:
        raise ValueError("expected seven pins")
    for line in pins:
        sha, name = line.split()
        path = (folder if name.endswith(".parquet") else HERE.parents[1]) / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(f"input changed: {name}")


def load(folder, serial):
    def rows(kind):
        with gzip.open(TABLES / kind / f"{serial}.csv.gz", "rt") as f:
            yield from csv.DictReader(f)

    with (TABLES / "days.csv").open() as f:
        other = {r["day"] for r in csv.DictReader(f) if r["recorder"] == serial and r["kind"] == "other"}
    rec = {}
    for r in rows("recordings"):
        name = r["recording"]
        if not "20191028" <= name[:8] < "20191117":
            continue
        flow[serial + " recordings"] += 1
        if float(r["fit"] or 0) >= 70 and name[:8] not in other:
            start = datetime.strptime(name, "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)
            rec[name] = (int(start.timestamp()) - (51 if serial == IDS[0] else 0), float(r["seconds"]))
    flow[serial + " kept"] = len(rec)
    good = {
        (r["recording"], int(r["whale"]))
        for r in rows("whales")
        if float(r["steady"] or 0) >= 60 and 0.5 <= float(r["uneven"] or 0) < 10
    }
    data = defaultdict(list)
    cols = ["recording", "second", "bearing", "loud", "whale", "echo"]
    table = pq.read_table(folder / f"{serial}.parquet", columns=cols, filters=[("recording", "in", list(rec))])
    for name, t, b, s, w, echo in zip(*(table[c].to_pylist() for c in cols), strict=True):
        if not math.isfinite(b):
            continue
        known = w >= 0 and not echo and (name, w) in good and math.isfinite(s)
        data[name].append((round(t * HZ), round(b * 10), round(s * 10) if known else 0, w if known else -1))
    for values in data.values():
        values.sort()
    return rec, data


def minute(values, start):
    lo = bisect_left(values, (start,))
    hi = bisect_left(values, (start + 60 * HZ,))
    tracks, all_marks = defaultdict(list), []
    for t, b, s, w in values[lo:hi]:
        m = Mark(t - start, b, s)
        all_marks.append(m)
        if w >= 0:
            if tracks[w] and tracks[w][-1].t == m.t:
                raise ValueError("duplicate time")
            tracks[w].append(m)
    flow["all marks"] += len(all_marks)
    flow["screened marks"] += sum(map(len, tracks.values()))
    return tracks, all_marks


def clock(w, r):
    """Dominant 30 ms peak, then one-to-one matching in order."""
    d = (r[:, None] - w).ravel()
    d = np.sort(d[np.abs(d) < 2 * HZ])
    if len(d) < 12:
        return None
    n = np.searchsorted(d, d + 480) - np.arange(len(d))
    k = n.argmax()
    if n[k] < 12 or n[k] < 2 * n[np.abs(d - d[k]) > 1600].max(initial=0):
        return None
    lo = int(d[k])
    i = j = 0
    hits = []
    while i < len(w) and j < len(r):
        gap = int(r[j] - w[i])
        if gap < lo:
            j += 1
        elif gap >= lo + 480:
            i += 1
        else:
            hits.append(gap)
            i += 1
            j += 1
    return statistics.median(hits) if len(hits) >= 12 else None


def links(w, r, start):
    def outside(tracks):
        return {
            k: np.array([m.t for m in v if not start - 40000 <= m.t < start + 200000], dtype=np.int64)
            for k, v in tracks.items()
        }

    edges = []
    for (x, a), (y, b) in itertools.product(outside(w).items(), outside(r).items()):
        if min(len(a), len(b)) >= 12 and (lag := clock(a, b)) is not None:
            edges.append((x, y, lag))
    wx = Counter(x for x, _, _ in edges)
    ry = Counter(y for _, y, _ in edges)
    return [(x, y, lag) for x, y, lag in edges if wx[x] == ry[y] == 1]


def angle(x, y):
    return (x - y + 1800) % 3600 - 1800


def triples(x, y, lag, w, r, start):
    def anchor(t):
        j = bisect_left(r, (t + lag - 480,))
        k = bisect_left(r, (t + lag + 480, math.inf))
        return r[j] if k == j + 1 else None

    for i, mid in enumerate(w):
        if not start <= mid.t < start + 10 * HZ:
            continue
        flow["linked middles in blocks with two or more links"] += 1
        if not 0 < i < len(w) - 1:
            continue
        a, b = w[i - 1].t, w[i + 1].t
        g, h = mid.t - a, b - mid.t
        if not (5600 <= min(g, h) and max(g, h) <= 32000 and 5 * abs(h - g) < g):
            continue
        flow["regular triples"] += 1
        lft, rgt = anchor(a), anchor(b)
        if lft is None or rgt is None:
            continue
        flow["both flanks unique"] += 1
        if abs((rgt.t - b) - (lft.t - a)) > 64 or abs(angle(rgt.b, lft.b)) == 1800:
            continue
        pred = round((h * lft.t + g * rgt.t) / (g + h))
        bearing = lft.b + angle(rgt.b, lft.b) / 2
        flow["stable triples"] += 1
        yield Triple(x, y, i, mid, lft, rgt, pred, bearing)


def candidates(w, r):
    groups = defaultdict(list)
    for start in range(0, 60 * HZ, 10 * HZ):
        linked = sorted(links(w, r, start))
        if len(linked) < 2:
            continue
        flow["oriented blocks with >=2 links"] += 1
        pool = [list(triples(x, y, lag, w[x], r[y], start)) for x, y, lag in linked]
        for first, second in itertools.combinations(pool, 2):
            for a, b in itertools.product(first, second):
                flow["triple pairs"] += 1
                if abs(a.mid.t - b.mid.t) < 384:
                    continue
                flow["apart on W"] += 1
                if min(abs(angle(a.mid.b, b.mid.b)), abs(angle(a.bearing, b.bearing))) < 200:
                    continue
                flow["directions apart"] += 1
                if any(abs(f.t - p) < 2400 for f in (a.left, a.right, b.left, b.right) for p in (a.pred, b.pred)):
                    continue
                flow["eligible pairs"] += 1
                groups[a.w, a.r, b.w, b.r].append((a, b))
    return groups


def match(events, shift):
    def key(pair):
        a, b = pair
        return a.mid.t + b.mid.t, a.mid.t

    close, controls = [], []
    for a, b in events:
        sep = abs(b.pred + shift * 16 - a.pred)
        if sep < 128:
            close.append((a, b))
        if 384 <= sep < 1280:
            controls.append((a, b))
    flow[f"{shift:+} ms close"] += len(close)
    flow[f"{shift:+} ms controls"] += len(controls)
    for event in sorted(close, key=key):
        if not controls:
            break
        t = key(event)[0]
        ctl = min(controls, key=lambda x: (abs(t - key(x)[0]), key(x)))
        controls.remove(ctl)
        yield event, ctl


def outcomes(pair, tracks, marks):
    """Bit 0/1 means the lower/higher witness ID has a gap."""
    gaps = missing = 0
    for bit, m in enumerate(pair):
        if not any(m.left.t < z.t < m.right.t for z in tracks[m.r]):
            gaps |= 1 << bit
        lo = bisect_left(marks, (m.pred - 192,))
        hi = bisect_left(marks, (m.pred + 192, math.inf))
        if not any(abs(angle(z.b, m.bearing)) <= 60 for z in marks[lo:hi]):
            missing |= 1 << bit
    return gaps, missing


def compare(folder):
    flow.clear()
    (ra, da), (rb, db) = [load(folder, name) for name in IDS]
    for a, (start, length) in sorted(ra.items()):
        for m in range(int(length // 60)):
            t = start + m * 60
            flow["full 384 minutes"] += 1
            targets = [k for k, (u, n) in rb.items() if u <= t and u + n >= t + 60]
            if len(targets) != 1:
                continue
            b = targets[0]
            day = datetime.fromtimestamp(t, UTC).date()
            flow[f"minutes {day}"] += 1
            flow["common minutes"] += 1
            flow["midnight splits"] += day != datetime.fromtimestamp(t + 59, UTC).date()
            views = [minute(da[a], m * 60 * HZ), minute(db[b], (t - rb[b][0]) * HZ)]
            for j, target in enumerate((384, 705)):
                w, _ = views[1 - j]
                r, marks = views[j]
                for ids, events in sorted(candidates(w, r).items()):
                    # Post hoc accounting only. The matching routine never sees these outcomes.
                    for x, y in events:
                        if abs(x.pred - y.pred) < 128:
                            flow["post hoc gaps in all close pairs"] += bool(outcomes((x, y), r, marks)[0])
                    for shift in SHIFTS:
                        for close, ctl in match(events, shift):
                            g, h = outcomes(close, r, marks)
                            u, v = outcomes(ctl, r, marks)
                            x, y = close
                            gap = x if g == 1 else y
                            present = y if g == 1 else x
                            yield {
                                "day": str(day),
                                "file384": a,
                                "minute": m,
                                "file705": b,
                                "target": target,
                                "ids": "/".join(map(str, ids)),
                                "shift": shift,
                                "close": f"{x.i}/{y.i}",
                                "control": f"{ctl[0].i}/{ctl[1].i}",
                                "sep": abs(x.pred - y.pred),
                                "refsep": abs(ctl[0].pred - ctl[1].pred),
                                "g": g,
                                "u": u,
                                "h": h,
                                "v": v,
                                "R": (gap.left.s + gap.right.s - present.left.s - present.right.s)
                                if g in (1, 2)
                                else "",
                                "W": gap.mid.s - present.mid.s if g in (1, 2) else "",
                            }


def summary(rows, label, keys="gu"):
    x, y = (Counter(r[k] for r in rows) for k in keys)
    n = len(rows)
    gain = 100 * (y[0] - x[0]) / n if n else math.nan
    print(
        f"{label:16} {n:5} {n - x[0]:5} {n - y[0]:5} {gain:+7.2f}",
        " ".join("/".join(str(c[i]) for i in range(4)) for c in (x, y)),
    )
    return gain


def report(rows):
    for k in sorted(flow):
        print(f"{k}: {flow[k]}")
    print("group                n close  ctrl   pp       counts 0/1/2/3 (close, control)")
    s = [r for r in rows if not r["shift"]]
    for shift in SHIFTS:
        summary([r for r in rows if r["shift"] == shift], f"{shift:+} ms")
    summary(s, "anonymous", "hv")
    if not s:
        return
    print("file pairs", len({(r["file384"], r["file705"]) for r in s}))
    for k in (384, 705):
        summary([r for r in s if r["target"] == k], f"target {k}")
    days = sorted({r["day"] for r in s})
    gains = [summary([r for r in s if r["day"] == day], day) for day in days]
    print(f"equal date {statistics.mean(gains):+.2f} pp")
    print(
        "paired counts (close gap?, control gap?)",
        sorted(Counter((int(bool(r["g"])), int(bool(r["u"]))) for r in s).items()),
    )
    for key in ("R", "W"):
        q = [r[key] for r in s if r[key] != ""]
        print(key, "missing fainter/tied/louder", sum(x < 0 for x in q), q.count(0), sum(x > 0 for x in q))
    days = np.array([(date.fromisoformat(r["day"]) - START).days for r in s])
    diff = np.array([int(bool(r["g"])) - int(bool(r["u"])) for r in s])
    if len(set(days)) > 1:
        omit = [100 * diff[days != d].mean() for d in set(days)]
        print(f"omit date {min(omit):+.2f} to {max(omit):+.2f} pp")
    first = max(range(18), key=lambda d: np.sum((days >= d) & (days < d + 3)))
    summary(
        [r for r, d in zip(s, days, strict=True) if not first <= d < first + 3],
        "omit " + str(START + timedelta(first)),
    )
    n = np.bincount(days // 3, minlength=7)
    d = np.bincount(days // 3, weights=diff, minlength=7)
    print("block n", n.tolist(), "net gaps", d.astype(int).tolist())
    ix = np.random.default_rng(384705).integers(7, size=(20000, 7))
    ok = n[ix].sum(axis=1) > 0
    est = 100 * d[ix[ok]].sum(axis=1) / n[ix[ok]].sum(axis=1)
    lo, hi = np.quantile(est, [0.025, 0.975])
    print(f"block range {lo:+.2f} to {hi:+.2f} pp, {(~ok).sum()} empty")
    total = flow["+0 ms close"]
    lost = total - len(s)
    x = flow["post hoc gaps in all close pairs"] - sum(bool(r["g"]) for r in s)
    best = diff.sum() + x
    print(
        f"post hoc unmatched gaps {x}/{lost}, envelope {100 * (best - lost) / total:+.2f} to {100 * best / total:+.2f} pp"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    verify(args.folder)
    cases = list(compare(args.folder))
    report(cases)
    if args.cases and cases:
        with args.cases.open("w", newline="") as out:
            writer = csv.DictWriter(out, list(cases[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(cases)
