#!/usr/bin/env python3
"""T-1215 audit: separate implementation, squared and absolute loss. See partner-loss-plan.md.

Usage: python3 -I experiments/partner-loss.py /path/to/sperm-whale-dialogues.csv [--dedup]
Requires NumPy. Reads the file only; writes nothing.
"""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from multiprocessing import get_context
from pathlib import Path

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
PENALTY, SHIFTS, SEED = 0.05, 999, 1215
# Tag dates as most scripts in experiments/ record them. closing.py covers only seven dates.
DATES = {
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26", "sw090a": "2015-03-31", "sw090b": "2015-03-31", "sw091a": "2015-04-01",
    "sw091b": "2015-04-01", "sw097a": "2015-04-07", "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw115b": "2016-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29", "sw133a": "2016-05-12",
    "sw133b": "2016-05-12", "sw134a": "2016-05-13"}


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise SystemExit("input checksum differs")
    recordings = defaultdict(list)
    with open(path, newline="") as stream:
        for row in csv.DictReader(stream):
            start = float(row["TsTo"])
            recordings[row["REC"]].append({
                "t": start, "end": start + float(row["Duration"]),
                "role": int(row["Whale"]), "n": int(row["nClicks"]),
                "open": float(row["ICI1"]), "tag": row["REC"][:6],
                "gaps": [float(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))]})
    return recordings


def second_views(rows, drift=None):
    """Split off targets already kept from another tag that day: equal length, gaps within 2 ms.

    The rule is the one in "Which recordings count". With `drift`, a match also has to sit within
    that many seconds of the tag pair's median clock offset, so that chance rhythm matches stay.
    """
    def same(row, k):
        a, b = row["call"], k["call"]
        return (row["date"] == k["date"] and a["tag"] != b["tag"] and len(a["gaps"]) == len(b["gaps"])
                and all(abs(x - y) < 0.002 for x, y in zip(a["gaps"], b["gaps"])))

    offsets = defaultdict(list)
    for row in rows:
        for k in rows:
            if same(row, k):
                offsets[row["call"]["tag"], k["call"]["tag"]].append(row["call"]["t"] - k["call"]["t"])
    typical = {pair: np.median(values) for pair, values in offsets.items()}
    kept, extra = [], []
    for row in rows:  # rows are in REC order, so the first tag's view is kept
        match = any(same(row, k) and (drift is None or abs(
            row["call"]["t"] - k["call"]["t"] - typical[row["call"]["tag"], k["call"]["tag"]]) <= drift)
            for k in kept)
        (extra if match else kept).append(row)
    return kept, extra


def build(recordings):
    rows, skipped = [], defaultdict(int)
    for rec, calls in sorted(recordings.items()):
        calls.sort(key=lambda c: c["t"])
        for new in calls:
            t, role = new["t"], new["role"]
            if role not in (1, 2):
                continue
            own = [c for c in calls if c["role"] == role and c["t"] < t]
            other = [c for c in calls if c["role"] == 3 - role and c["end"] <= t]
            if len(own) < 2 or len(other) < 2:
                skipped["short history"] += 1
                continue
            (b2, b1), (a2, a1) = own[-2:], other[-2:]
            used = (b2, b1, a2, a1)
            delay = t - a1["end"]
            if not (a1["t"] > b1["t"] and 0 <= delay <= 10):
                skipped["order or delay"] += 1
                continue
            since = min(a2["t"], b2["t"])
            window = [c for c in calls if since <= c["t"] <= t]
            if len({c["t"] for c in window}) != len(window):
                skipped["tied starts"] += 1
                continue
            if any(c["role"] not in (1, 2) for c in window):
                skipped["third role"] += 1
                continue
            pause_b, pause_a = t - b1["end"], a1["t"] - a2["end"]
            if pause_a <= 0 or pause_b <= 0:
                skipped["non-positive pause"] += 1
                continue
            if new["n"] < 2 or any(c["n"] < 2 or c["open"] <= 0 for c in used) or new["open"] <= 0:
                skipped["one click"] += 1
                continue
            recent = sum(1 for c in calls if t - 5 <= c["t"] < t)
            rows.append({
                "date": DATES[rec[:6]], "group": (rec, role),
                "y": math.log(new["open"] / b1["open"]),
                "own": [math.log(b1["open"]), math.log(b1["open"] / b2["open"]),
                        math.log(pause_b), recent, math.log(max(delay, 0.001))],
                "partner": [math.log(a1["open"] / a2["open"]), math.log(pause_a)],
                "match": math.log(a1["open"] / b1["open"]), "call": new})
    return rows, dict(skipped)


def fit_predict(x, y, weight, test, absolute):
    mean = weight @ x
    scale = np.sqrt(weight @ (x - mean) ** 2)
    scale[scale == 0] = 1
    z = np.column_stack([np.ones(len(x)), np.clip((x - mean) / scale, -5, 5)])
    zt = np.column_stack([np.ones(len(test)), np.clip((test - mean) / scale, -5, 5)])
    ridge = np.eye(z.shape[1]) * PENALTY
    ridge[0, 0] = 0

    def solve(w):
        return np.linalg.solve((z * w[:, None]).T @ z + ridge, (z * w[:, None]).T @ y)

    beta = solve(weight)
    if absolute:  # iteratively reweighted least squares for weighted |error| + ridge
        for _ in range(200):
            new = solve(weight / (2 * np.maximum(np.abs(y - z @ beta), 1e-5)))
            done = np.max(np.abs(new - beta)) < 1e-7
            beta = new
            if done:
                break
    return zt @ beta


def score(x, y, day, days, absolute):
    """Leave one date out. Returns mean absolute error for each date."""
    errors = []
    for held in days:
        train, test = day != held, day == held
        counts = {d: np.sum(day == d) for d in days}
        weight = np.array([1 / counts[d] for d in day[train]]) / (len(days) - 1)
        guess = fit_predict(x[train], y[train], weight, x[test], absolute)
        errors.append(np.mean(np.abs(y[test] - guess)))
    return np.array(errors)


def corrected_case(task):
    """One deduplicated refit: the four primary conditions, reported for both losses."""
    rows, label, wider, absolute = task
    y = np.array([r["y"] for r in rows])
    day = np.array([r["date"] for r in rows])
    days = sorted(set(day.tolist()))
    own = np.array([r["own"] for r in rows], float)
    partner = np.array([r["partner"] + ([r["match"]] if wider else []) for r in rows], float)
    base = score(own, y, day, days, absolute)
    full = score(np.column_stack([own, partner]), y, day, days, absolute)
    gain = base - full
    leave = [np.delete(gain, i).mean() for i in range(len(days))]
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        groups[row["group"]].append(index)
    rng = np.random.default_rng(SEED)
    above = fixed = 0
    for _ in range(SHIFTS):
        source = np.arange(len(rows))
        for index in groups.values():
            if len(index) > 1:
                source[index] = np.roll(index, rng.integers(1, len(index)))
        moved = partner[source]
        above += (base - score(np.column_stack([own, moved]), y, day, days, absolute)).mean() >= gain.mean()
        if wider:  # rotate only the partner's opening: the ratio keeps this turn's own opening, own[:, 0]
            moved[:, -1] += own[source, 0] - own[:, 0]
            fixed += (base - score(np.column_stack([own, moved]), y, day, days, absolute)).mean() >= gain.mean()
    p = (1 + above) / (1 + SHIFTS)
    partner_only = f" p_partner_only={(1 + fixed) / (1 + SHIFTS):.3f}" if wider else ""
    copy = np.mean([np.mean(np.abs(y[day == d])) for d in days])
    met = [gain.mean() > 0, (gain > 0).sum() * 3 >= 2 * len(days), min(leave) > 0, p <= 0.05]
    return (f"{label:22s} {'absolute' if absolute else 'squared ':8s} {'+opening' if wider else 'T-1215  '} "
            f"n={len(rows)} base={base.mean():.4f} partner={full.mean():.4f} copy={copy:.4f} gain={gain.mean():+.5f} "
            f"dates={int((gain > 0).sum())}/{len(days)} loo=[{min(leave):+.5f}, {max(leave):+.5f}] p={p:.3f} "
            f"conditions={''.join('Y' if m else 'n' for m in met)}{partner_only}")


def corrected(path):
    """Correction made after the first scores were seen: count each call once."""
    rows, _ = build(load(path))
    tasks = []
    for label, drift in (("repository rule", None), ("offset within 60 s", 60), ("offset within 1 s", 1)):
        kept, extra = second_views(rows, drift)
        print(f"{label}: {len(extra)} second views removed, {len(kept)} starts")
        tasks += [(kept, label, wider, absolute) for wider in (False, True) for absolute in (True, False)]
    with get_context("fork").Pool() as pool:
        print("conditions: gain>0, two thirds of dates, every leave-one-date-out>0, shift p<=.05")
        for line in pool.map(corrected_case, tasks):
            print(line)


def main(path):
    rows, skipped = build(load(path))
    y = np.array([r["y"] for r in rows])
    day = np.array([r["date"] for r in rows])
    days = sorted(set(day.tolist()))
    own = np.array([r["own"] for r in rows], float)
    partner = np.array([r["partner"] for r in rows], float)
    both = np.column_stack([own, partner])
    copy = np.array([np.mean(np.abs(y[day == d])) for d in days])
    print(f"rows={len(rows)} dates={len(days)} skipped={skipped}")
    print(f"copy  error={copy.mean():.4f}")

    groups = defaultdict(list)
    for index, row in enumerate(rows):
        groups[row["group"]].append(index)

    for name, absolute in (("squared", False), ("absolute", True)):
        base = score(own, y, day, days, absolute)
        full = score(both, y, day, days, absolute)
        gain = base - full
        leave = [np.delete(gain, i).mean() for i in range(len(days))]
        rng = np.random.default_rng(SEED)
        null = []
        for _ in range(SHIFTS):
            moved = partner.copy()
            for index in groups.values():
                if len(index) > 1:
                    moved[index] = partner[np.roll(index, rng.integers(1, len(index)))]
            null.append((base - score(np.column_stack([own, moved]), y, day, days, absolute)).mean())
        q95 = np.quantile(null, 0.95)
        print(f"\n[{name} loss] base={base.mean():.4f} partner={full.mean():.4f} gain={gain.mean():+.6f}")
        print(f"  dates improved={int((gain > 0).sum())}/{len(days)} leave-one-date-out=[{min(leave):+.6f}, {max(leave):+.6f}]")
        print(f"  shift null mean={np.mean(null):+.6f} q95={q95:+.6f} upper p={(1 + sum(v >= gain.mean() for v in null)) / (1 + SHIFTS):.3f}")
        print(f"  base minus copy={base.mean() - copy.mean():+.4f}")
        for d, b, f, c in zip(days, base, full, copy):
            print(f"  {d} n={int((day == d).sum()):4d} base={b:.4f} partner={f:.4f} copy={c:.4f}")
        if absolute:
            ok = gain.mean() > 0 and (gain > 0).sum() * 3 >= 2 * len(days) and min(leave) > 0 and gain.mean() > q95
            print("\nPRIMARY:", "partner terms pass" if ok else "T-1215 failure stands")


if __name__ == "__main__":
    (corrected if "--dedup" in sys.argv[2:] else main)(sys.argv[1])
