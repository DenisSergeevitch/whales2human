"""Rebuild May 23 conditional log scores under simultaneous role and time changes.

Only aggregates and labels indexed within the public #1647 review are emitted.
The data, prefit coefficients and candidate cache are read-only. The evaluator
uses integer #3388 ticks. It imports none of the code that produced that PR.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools as it
import json
import math
from bisect import bisect_right
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np
import xlrd

U = 10**22
DATE = "2018-05-23"
TAG = "sw143a"
SAMPLE_RATE = 60000
LABELS = ("published", "strict", "both", "shift")
MODELS = ("all", "omit")
DIGEST = "833593add40193749bd833e2e81b1515386f3ec0962c323a46a73239499f8093"
OPTIONS = (".", "A", "B", "A-", "A+", "B-", "B+")


@dataclass(frozen=True)
class Row:
    name: str
    role: str
    clicks: tuple[int, ...]

    @property
    def start(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]


def read_data(data, private):
    if hashlib.sha256(private.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("unexpected #2015 candidate cache")
    existing, extras, accepted = {}, {}, set()
    for clip in range(1, 10):
        name = f"{TAG}_Coda_{clip}"
        book = xlrd.open_workbook(str(data / "S04" / (name + ".xls")))
        sheet = book.sheet_by_index(0)
        raw = []
        for r in range(1, sheet.nrows):
            role = {0.0: "A", 1.0: "B"}[sheet.cell_value(r, 1)]
            ticks = [
                round(Fraction(str(x)), 12) * U
                for x in sheet.row_values(r)[4:]
                if x != ""
            ]
            assert 2 <= len(ticks) <= 40 and all(t.denominator == 1 for t in ticks)
            assert all(x < y for x, y in it.pairwise(ticks))
            raw.append(Row(f"r{clip}.{r}", role, tuple(map(int, ticks))))
        assert max(r.end for r in raw) < 9000 * U
        existing[clip], extras[clip] = raw, []
    with private.open(newline="") as f:
        for r in csv.DictReader(f):
            if not r["record"].startswith(TAG + "_") or r["review"] == "meta":
                continue
            clip = int(r["record"].split("_")[-1])
            ticks = tuple(
                round(Fraction(int(s) * U, SAMPLE_RATE)) for s in r["samples"].split()
            )
            assert len(ticks) >= 4 and all(x < y for x, y in it.pairwise(ticks))
            assert (
                ticks[0] >= U // 50
                and ticks[-1] + U // 50 < int(r["frames"]) * U / SAMPLE_RATE
            )
            label = f"c{clip}.{len(extras[clip]) + 1}"
            extras[clip].append(Row(label, "?", ticks))
            if r["review"] in ("y", "p"):
                accepted.add(label)
    assert [len(x) for x in extras.values()] == [0, 3, 0, 0, 0, 0, 0, 1, 1]
    assert len(accepted) == 4
    return existing, extras, accepted


def apply(fixed, added, choices):
    rows = list(fixed)
    for row, code in zip(added, choices, strict=True):
        if code != ".":
            shift = {"": 0, "-": -U // 50, "+": U // 50}[code[1:]]
            rows.append(Row(row.name, code[0], tuple(t + shift for t in row.clicks)))
    return rows


def waits(rows):
    """One completely labelled clip. No cross-tag flags exist on this date."""
    groups = []
    for row in sorted(rows, key=lambda r: (r.start, r.name)):
        if not groups or row.start > groups[-1][0] + 30 * U:
            groups.append([row.end, []])
        groups[-1][0] = max(groups[-1][0], row.end)
        if row.role == "B":
            groups[-1][1].append(row)
    out = []
    for stop, wearers in groups:
        for k, r in enumerate(wearers):
            nxt = wearers[k + 1] if k + 1 < len(wearers) else None
            end = min(stop, r.end + 60 * U)
            event = nxt is not None and nxt.start <= end
            elapsed = (nxt.start if event else end) - r.end
            if elapsed > 0:
                out.append((r.end, elapsed, event))
    return out


def bands(ends, t, origin):
    last = max(ends, default=origin)
    age = t - last
    return (
        int(last > origin and age <= U // 4),
        int(last > origin and U // 4 < age <= 2 * U),
        int(last > origin and 2 * U < age <= 4 * U),
        int(last > origin and 4 * U < age <= 8 * U),
        int(any(t - 2 * U < x <= origin for x in ends)),
    )


def features(rows, origin, elapsed):
    """The published, strict, provisional and shifted regimes, in that order."""
    a = [r for r in rows if r.role == "A"]
    b = [r.end for r in rows if r.role == "B"]
    t0 = origin + elapsed

    def exact(t):
        ends = [r.end for r in a if t - 60 * U < r.end <= t]
        return bands(ends, t, origin) + (
            math.log1p(sum(x <= t - 2 * U for x in ends)),
            math.log1p(sum(t - 60 * U < x <= t for x in b)),
            int(any(r.start <= t < r.end for r in a)),
            int(any(t - U < r.start <= t for r in a)),
        )

    def prefix(t, e):
        visible = [r.clicks[bisect_right(r.clicks, t) - 1] for r in a if r.start <= t]
        ends = [x for x in visible if U // 4 < t - x < 60 * U]
        return (
            bands(ends, t, e),
            math.log1p(sum(t - x >= 2 * U for x in ends)),
            int(any(t - x <= U // 4 for x in visible)),
        )

    t = t0 - 1
    strict = exact(t)
    new, count, running = prefix(t, origin)
    shifted = prefix(t - 10 * U, origin - 10 * U)[0]
    baseline = (count, strict[6], running, strict[8])
    return exact(t0), strict, new + baseline, shifted + baseline


def coefficients(weights):
    return np.array(
        [
            [[[0.0] * 5 + base, full] for base, full in (weights[m][a] for a in LABELS)]
            for m in MODELS
        ]
    )


def scenarios(fixed, added, options):
    out = []
    for codes in it.product(options, repeat=len(added)):
        rows = apply(fixed, added, codes)
        out.append((codes, rows, waits(rows)))
    return out


def panels(variants, coeff):
    """At each possible event duration, pool risk weights, never clip log scores."""
    durations = sorted(
        {d for v in variants for _, _, group in v for _, d, ev in group if ev}
    )
    tables = []
    for clip in variants:
        n, k = len(clip), len(durations)
        counts = np.zeros((n, k), dtype=int)
        totals = np.zeros((n, k, *coeff.shape[:-1]))
        cases = np.zeros_like(totals)
        for i, (_, rows, group) in enumerate(clip):
            x, index, ev = [], [], []
            for o, elapsed, event in group:
                for j in range(bisect_right(durations, elapsed)):
                    d = durations[j]
                    x.append(features(rows, o, d))
                    index.append(j)
                    ev.append(event and d == elapsed)
            if not x:
                continue
            eta = np.einsum("nad,mafd->nmaf", np.array(x), coeff)
            np.add.at(totals[i], index, np.exp(eta))
            np.add.at(cases[i], np.array(index)[ev], eta[ev])
            np.add.at(counts[i], np.array(index)[ev], 1)
        tables.append((counts, totals, cases))
    return tables


def evaluate(existing, extras, weights, options=OPTIONS):
    variants = [scenarios(existing[c], extras[c], options) for c in sorted(existing)]
    tables = panels(variants, coefficients(weights))
    varying = [i for i, v in enumerate(variants) if len(v) > 1]
    main = [
        sum(t[j][0] for i, t in enumerate(tables) if i not in varying) for j in range(3)
    ]
    combos = it.product(*(range(len(variants[i])) for i in varying))
    results = {}
    while batch := list(it.islice(combos, 96)):
        columns = list(zip(*batch))
        n, denom, case = [
            z + sum(tables[i][j][list(col)] for i, col in zip(varying, columns))
            for j, z in enumerate(main)
        ]
        assert np.all(denom[n > 0] >= 0) and np.all(denom[n > 0] > 0)
        logp = case - n[..., None, None, None] * np.log(np.where(denom > 0, denom, 1.0))
        counts = n.sum(axis=1)
        gain = (logp[..., 1] - logp[..., 0]).sum(axis=1) / counts[:, None, None]
        for b, count, g in zip(batch, counts, gain):
            key = tuple(code for i, v in zip(varying, b) for code in variants[i][v][0])
            results[key] = (int(count), g)
    return results


def describe(results):
    size = len(results)
    assert size
    keys = list(results)
    counts = [results[k][0] for k in keys]
    g = np.array([results[k][1] for k in keys])
    out = {"states": size, "returns": [min(counts), max(counts)]}
    for i, model in enumerate(MODELS):
        values = {k: g[:, i, j] for j, k in enumerate(LABELS)}
        values["over_shift"] = values["both"] - values["shift"]
        values["margin"] = np.minimum(values["both"], values["over_shift"])
        values["lookahead_gap"] = values["strict"] - values["both"]
        out[model] = {k: [float(v.min()), float(v.max())] for k, v in values.items()}
        out[model]["wins"] = int((values["margin"] > 0).sum())
        for name in ["both", "margin"]:
            out[model][name + "_best_case"] = list(keys[int(np.argmax(values[name]))])
    return out


def summary(existing, extras, accepted, weights):
    names = [r.name for c in sorted(extras) for r in extras[c]]
    vals = evaluate(existing, extras, weights)
    assert len(vals) == 7**5
    groups = {
        "unchanged": lambda key: all(c == "." for c in key),
        "approved_optional": lambda key: all(
            r in accepted or c == "." for r, c in zip(names, key)
        ),
        "approved_present": lambda key: all(
            (r in accepted) == (c != ".") for r, c in zip(names, key)
        ),
        "nonwearer_only": lambda key: all(c[0] != "B" for c in key),
        "all": lambda key: True,
    }
    out = {"order": names, "accepted": sorted(accepted)}
    for label, pred in groups.items():
        pool = {k: v for k, v in vals.items() if pred(k)}
        out[label] = {
            "exact": describe(
                {k: v for k, v in pool.items() if all(len(c) == 1 for c in k)}
            ),
            "grid": describe(pool),
        }
    assert out["all"]["exact"]["states"] == 243
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("data", "private", "weights"):
        parser.add_argument(k, type=Path)
    args = parser.parse_args()
    details = summary(
        *read_data(args.data, args.private), json.loads(args.weights.read_text())
    )
    print(json.dumps(details, indent=2, allow_nan=False))
