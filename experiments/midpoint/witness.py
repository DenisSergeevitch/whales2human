"""Stress-test the assignments with other stations and with more permissive peaks."""

import csv
from collections import Counter
from pathlib import Path

import assign
import continuity
import flexible
import numpy as np
import paired
import predict
import tetra
from scipy import ndimage
from signals import HERE, verify


def paths(reference, times, limit, rate, tolerance):
    """Enumerate all increasing matches. Prune only by necessary pairwise bounds."""
    t = np.array([m.time - reference[-1].time for m in reference])
    x = t - t.mean()
    candidates = [times[abs(times - m.time) <= limit] for m in reference]
    groups = [()]
    for j, pos in enumerate(candidates):
        new = []
        for seq in groups:
            y = pos - reference[j].time
            valid = np.ones(len(pos), bool)
            for k, s in enumerate(seq):
                valid &= abs(y - (s - reference[k].time)) <= rate * abs(t[j] - t[k]) + 2 * tolerance
                valid &= pos > s
            new.extend((*seq, v) for v in pos[valid])
        groups = new
    for seq in groups:
        y = np.array(seq) - t - reference[-1].time
        slope = x @ y / (x @ x)
        if abs(slope) <= rate and np.max(abs(y - y.mean() - slope * x)) <= tolerance:
            yield seq


def extra_peaks(data):
    """Intentionally drop angular and multi-sensor requirements for the rival search."""
    x = np.convolve(data, tetra.FIR, mode="same").astype(float)
    power = ndimage.uniform_filter1d(x**2, 21)
    t = np.flatnonzero((power == ndimage.maximum_filter1d(power, 801)) & (power > 0))
    noise = np.r_[np.inf, np.median(power.reshape(-1, 10000), axis=1)]
    return t[power[t] > 8 * noise[t // 10000]] / tetra.RATE


def rivals(c, times, limit, link, station):
    b, a, end = link
    found = {}
    original = [m.time for m in a.marks + b.marks + (end,)]
    pool = np.unique(np.r_[times, original])
    for label, rate, tol in (("tight", 0.015, 0.002), ("wide", 0.030, 0.005)):
        ac = list(paths(c.a.marks, pool, limit, rate, tol))
        bc = list(paths(c.b.marks + (c.target,), pool, limit, rate, tol))
        gaps = [1000 * (y[-1] - x[-1]) for x in ac for y in bc if set(x).isdisjoint(y)]
        found.update(
            {
                label + "_a": len(ac),
                label + "_b": len(bc),
                label + "_pairs": len(gaps),
                label + "_nonnegative": sum(g >= 0 for g in gaps),
                label + "_max_gap_ms": max(gaps, default=""),
            }
        )
    if end.time - a.end.time < -0.010:
        found.update(continuity.neighbors(c, station, link, ac, bc, times))
    found.update(flexible.account(c, times, limit, station.end + 0.038))
    return found


def separate(c, station, paths, times, limit):
    """Also report one-train witnesses when a joint match fails."""
    a = paired.lookup(c.a, 0, paths, times, limit)
    b = paired.lookup(c.b, 0, paths, times, limit)
    target = None
    if len(b) == 1:
        hb, lag, slope = b[0]
        for m in station.marks[hb.index + 1 :]:
            d = predict.distance(m.feature, hb.end.feature)
            if d <= 0.18:
                dt = m.time - c.target.time
                if (
                    d <= 0.105
                    and m.corroboration is not None
                    and abs(dt) <= limit
                    and abs(dt - lag - slope * c.outcome) <= 0.005
                ):
                    target = m
                break
    label, link = paired.match(c, 0, paths, times, station, limit)
    return {
        "status": label,
        "links_a": len(a),
        "links_b": len(b),
        "anchor": b[0][0].end.locator if len(b) == 1 else "",
        "cue": a[0][0].end.locator if len(a) == 1 else "",
        "target": target.locator if target else "",
        "order_ms": 1000 * (link[2].time - link[1].end.time) if link else "",
    }


def run(folder, out):
    lines = (HERE / "witness.sha256").read_text().splitlines()
    extra = {Path(p).name: sha for sha, p in (line.split() for line in lines)}
    limits = {}
    for line in (HERE / "witness-limits.txt").read_text().splitlines():
        key, pair, v = line.split()
        limits[key, pair] = int(v) / 1000
    rows = []
    assignments = []
    for split in ("dev", "test"):
        inputs = {}
        for view in (False, True):
            inputs.update({p.name: p for p, _, _ in tetra.slices(folder, split, view)})
        for key in sorted({x[0] for x in limits}):
            name = key + "_B.f32"
            if name not in inputs:
                continue
            primary = tetra.read(inputs[name], key[:10], key, 0.4)
            cases = [c for c in next(predict.evaluate(primary))[1] if c.status == "scored"]
            pending = []
            for sensor in "CAD":
                file = key + "_" + sensor + ".f32"
                if sensor != "C":
                    if file not in extra:
                        continue
                    verify(folder / file, extra[file])
                r = tetra.read(folder / file, key[:10], key, 0.4)
                tracks = predict.histories(r, predict.BUOY, Counter(), 1e-10)
                times = [p.end.time for p in tracks]
                limit = limits[key, "".join(sorted("B" + sensor))]
                if sensor == "C":
                    tops = np.memmap(folder / file, dtype="<f4", mode="r").reshape(4, -1)[0]
                    peaks = extra_peaks(tops)
                    for c in cases:
                        _, link = paired.match(c, 0, tracks, times, r, limit)
                        if not link:
                            continue
                        row = {
                            "split": split,
                            "window": key,
                            "b": c.b.end.locator,
                            "lag_ms": 1000 * (link[2].time - link[1].end.time),
                        }
                        row.update(rivals(c, peaks, limit, link, r))
                        if row["lag_ms"] < -10:
                            row.update(assign.audit(c, link, peaks, limit, assignments))
                        rows.append(row)
                        pending.append((row, c))
                else:
                    for row, c in pending:
                        results = separate(c, r, tracks, times, limit)
                        row.update({sensor + "_" + k: v for k, v in results.items()})
    if out and assignments:
        with (out / "assignments.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(assignments[0]))
            writer.writeheader()
            writer.writerows(assignments)
    if out:
        with (out / "witness.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in rows for k in r))
            writer.writeheader()
            writer.writerows(rows)
    for label, rows0 in (
        ("dev", [r for r in rows if r["split"] == "dev"]),
        ("test", [r for r in rows if r["split"] == "test"]),
        ("reversed", [r for r in rows if r["lag_ms"] < -10]),
    ):
        print(label, len(rows0))
        for s in ("A", "D"):
            g = [r for r in rows0 if s + "_status" in r]
            print(
                "  ",
                s,
                "available",
                len(g),
                "cue",
                sum(bool(r[s + "_cue"]) for r in g),
                "return",
                sum(bool(r[s + "_target"]) for r in g),
                "joint",
                sum(r[s + "_status"] == "matched" for r in g),
            )
        for k in ("tight", "wide"):
            print(
                "  ",
                k,
                "any fit",
                sum(r[k + "_pairs"] > 0 for r in rows0),
                "possible positive order",
                sum(r[k + "_nonnegative"] > 0 for r in rows0),
            )
