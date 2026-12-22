"""Independently verify the T-280 primary replay, including all printed cases."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from bisect import bisect_right
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np


ORIGIN = {"sw05_199a": 39947, "sw05_199b": 45795, "sw05_199c": 53832,
          "sw17_182a": 60953, "sw17_182b": 62236, "sw17_186a": 61431, "sw17_186b": 83338}
LIMIT = {"199": math.inf, "182": 108052, "186": 128792}
SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"


def timestamps(z, stem):
    with z.open(f"IsojunnoMiller_2018_{stem}.csv") as stream:
        for i, r in enumerate(csv.DictReader(io.TextIOWrapper(stream)), 2):
            tag = r["ind"]
            if tag in ORIGIN:
                start = ORIGIN[tag] + round(Decimal(r["sfromtot"]), 6)
                yield tag, start, start + round(Decimal(r["duration"]), 6), r, i


def rebuild(z):
    # Assign every bin to the last buzz begun on its tag. Verify disjoint marks.
    marks = defaultdict(list)
    by_id, bins = {}, defaultdict(list)
    for tag, start, end, r, _ in timestamps(z, "btab"):
        marks[tag].append((start, r[""]))
        by_id[r[""]] = (tag, start, end, r)
    for seq in marks.values():
        seq.sort()
        assert all(by_id[k][2] <= t for (_, k), (t, _) in zip(seq, seq[1:]))
    for tag, start, end, r, i in timestamps(z, "ltab"):
        j = bisect_right(marks[tag], start, key=lambda x: x[0]) - 1
        if j >= 0:
            onset, key = marks[tag][j]
            if start - onset <= Decimal(".5"):
                bins[key].append((start, end, i, r))
    opening = {}
    for key, seq in bins.items():
        _, t, stop, _ = by_id[key]
        for left, right, i, r in sorted(seq):
            if left != t or right - stop > Decimal(".01"):
                break
            if right - left == Decimal(".5"):
                if r["clickrate"] not in ("NA", ""):
                    opening[key] = (float(r["clickrate"]), i, right, r["filtBool1"] == "TRUE")
                break
            t = right

    def features(key):
        _, start, end, r = by_id[key]
        d = float(r["depth_mean"])
        return [math.log(float(end - start)), d, d*d, float(r["vspeed_mean"]),
                math.log1p(float(r["odba_rms"])), math.sqrt(float(r["pitch_var"])),
                int(opening[key][3])]

    examples = {}
    for tag, seq in marks.items():
        day = tag[5:8]
        others = sorted((end, k) for k, (src, _, end, _) in by_id.items()
                        if src[:-1] == tag[:-1] and src != tag)
        assert len({end for end, k in others}) == len(others)
        for (_, p), (start, b) in zip(seq, seq[1:]):
            t = by_id[p][2]
            j = bisect_right(others, t - 30, key=lambda x: x[0]) - 1
            if j < 0 or not 0 < start - t <= 600 or t - others[j][0] > 600:
                continue
            end, a = others[j]
            keys = (p, a, b)
            if not all(k in opening for k in keys):
                continue
            if opening[p][2] > t or opening[b][2] >= LIMIT[day]:
                continue
            own, other = features(p), features(a)
            x = [opening[p][0], *own, *other, abs(own[1] - other[1]), math.log(float(t-end))]
            rows = [opening[k][1] for k in keys]
            overrun = [k for k in keys if opening[k][2] > by_id[k][2]]
            examples[keys] = x, opening[a][0], opening[b][0], rows, overrun
    return examples


def verify(examples, log):
    keys = list(examples)
    x, rate, y, rows, overruns = zip(*examples.values())
    x, rate, y = map(np.asarray, (x, rate, y))
    train = np.array([b.startswith("sw05") for _, _, b in keys])

    def regress(cols, outcome):
        design = x[:, :cols]
        z = (design - design[train].mean(axis=0)) / design[train].std(axis=0)
        matrix = np.vstack([z[train], math.sqrt(10) * np.eye(cols)])
        center = outcome[train].mean()
        rhs = np.r_[outcome[train] - center, np.zeros(cols)]
        return center + z @ np.linalg.lstsq(matrix, rhs, rcond=None)[0]

    base = regress(17, y)
    cue = base + (rate - regress(17, rate)) / 4
    pred = np.column_stack([x[:, 0], regress(8, y), base, cue])
    loss = (pred - y[:, None])**2
    lines = [s.split() for s in log.read_text(encoding="utf-8-sig").splitlines()]
    printed = {tuple(r[1:4]): r[4:] for r in lines if r and r[0] == "case" and r[1] != "P"}
    assert printed.keys() == examples.keys(), printed.keys() ^ examples.keys()
    for i, key in enumerate(keys):
        fields = printed[key]
        assert list(map(int, fields[:3])) == rows[i]
        expected = [y[i], *pred[i], *loss[i, 2:]]
        np.testing.assert_allclose(np.array(fields[5:], float), expected, atol=1e-8, rtol=0)
    print("verified", len(keys), "triples, bin locators, predictions and errors")
    for day in LIMIT:
        selected = [i for i, (_, _, b) in enumerate(keys) if b[5:8] == day]
        tags = {keys[i][2].rsplit("_", 1)[0] for i in selected}
        for strict in (False, True):
            keep = [i for i in selected if not strict or not overruns[i]]
            mse = np.mean([loss[[i for i in keep if keys[i][2].startswith(tag)]].mean(axis=0)
                           for tag in sorted(tags)], axis=0)
            if not strict:
                label = "train" if day == "199" else day + "/0"
                summary = next(row for row in lines if row and row[0] == label)
                np.testing.assert_allclose(np.array(summary[3:7], float), mse, atol=1e-8, rtol=0)
            print(day, "strict" if strict else "all", len(keep), mse)
        print("overruns", sorted({k for i in selected for k in overruns[i]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("details", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S101B archive")
    with zipfile.ZipFile(args.archive) as source:
        verify(rebuild(source), args.details)
