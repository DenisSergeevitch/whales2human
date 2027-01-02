"""Re-enumerate the forecasts and sensor checks. Reuse fitted probabilities only."""

import csv
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import itertools

import audit

EXP = HERE.parent


def load(root):
    with open(EXP / "behaviour-labels/deployments.csv") as f:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    segments, times = {}, {}
    for folder in ("next-move", "next-move-again"):
        for line in (EXP / folder / "inputs.sha256").read_text().splitlines():
            if not line.endswith(".mat"):
                continue
            path = root / line.split()[1]
            k = path.name[:9]
            m = loadmat(path, variable_names=["p", "fs"])
            fs, z = m["fs"].item(), m["p"].ravel()
            a, b = wear[k]
            b = min(b, int((len(z) - 1) / fs), 16346 if k.endswith("078c") else len(z))
            cuts = [a, 6433, b] if k.endswith("091a") else [a, b]
            for i, j in itertools.pairwise(cuts):
                segments[k, i] = np.array([float(z[round(s * fs)]) for s in range(i, j)])
                times.setdefault(k, {}).update(enumerate(segments[k, i], i))
    return segments, times


def recount(root, segments):
    with open(root / "retag.csv") as f:
        calls = list(csv.DictReader(f))
    labels, runs = {}, {}
    exclusive_ticks = Counter()
    for (tag, lo), z in segments.items():
        if tag.endswith("061c"):
            continue
        ends = [
            (float(r["TsTo"]) - lo + float(r["Duration"] or "nan"), r["Focal"])
            for r in calls
            if r["Tag"] == "sw" + tag[-4:]
        ]
        wet = z >= 10
        starts = np.where(wet & ~np.r_[False, wet[:-1]])[0]
        stops = np.where(wet & ~np.r_[wet[1:], False])[0] + 1
        deep = [(a, b) for a, b in zip(starts, stops) if a > 60 and b < len(z) and max(z[a:b]) >= 200]
        for (_, b), limit in zip(deep, [v for _, v in deep[1:]] + [len(z) + 1]):
            for t in range(b + 60, min(limit + 1, b + 2401, len(z)), 10):
                if t < 300 or wet[t - 1]:
                    continue
                key = tag, t + lo
                recent = [who for end, who in ends if t - 61 < end <= t - 1]
                hit = [(a, j) for a, j in zip(starts, stops) if t <= a < t + 10]
                outcome = (
                    -1
                    if t + 609 >= len(z)
                    else 2
                    if any(max(z[a : min(j, a + 601)]) >= 200 for a, j in hit)
                    else int(bool(hit))
                )
                labels[key] = (bool(recent), outcome)
                if recent and all(float(v or "nan") == 0 for v in recent):
                    exclusive_ticks[outcome] += 1
                if outcome == 1:
                    for a, j in hit:
                        runs[tag, t + lo, a + lo] = (
                            min(j, t + 10) + lo,
                            b + lo,
                            bool(recent) and all(float(v or "nan") == 0 for v in recent),
                        )
                    if recent:
                        print(
                            "post hoc run lengths and peaks",
                            tag,
                            t + lo,
                            [(int(j - a), round(float(max(z[a:j])), 2)) for a, j in hit],
                        )
    print("non-focal-only labels by outcome", exclusive_ticks)
    return labels, runs


def pitch(a, fs, stays, tag, c):
    for row in stays:
        if row["tag"] == tag and float(row["from_s"]) <= c - 3 and c <= float(row["to_s"]):
            nose = [float(row["forward_" + axis]) for axis in "xyz"]
            values = []
            for s in range(c - 3, c):
                block = a[math.ceil(s * fs) : math.ceil((s + 1) * fs)]
                values.append(
                    median(
                        math.degrees(
                            math.asin(
                                max(
                                    -1,
                                    min(1, math.fsum(float(v) * w for v, w in zip(u, nose)) / math.hypot(*u)),
                                )
                            )
                        )
                        for u in block
                    )
                )
            return max(values)
    return math.nan


def confirm(root, events, times, runs):
    with open(EXP / "nose-axis/stays.csv") as f:
        stays = list(csv.DictReader(f))
    # Only dates with H-only outcomes. All 091a samples used are after the skip.
    offsets = {
        "119a": 0,
        "119b": 1870,
        "061b": 0,
        "061c": 3834,
        "090a": 0,
        "090b": 1450,
        "091a": 11,
        "091b": 2011,
        "133a": 0,
        "133b": 109,
    }
    checks, missing = {}, {}
    for tag, rows in events.groupby("tag"):
        m = loadmat(next((root / "S06").glob(tag + "prh*.mat")), variable_names=["A", "fs"])
        for x in rows.itertuples():
            j, b, exclusive = runs.pop((tag, x.t, x.c))
            assert (b, exclusive) == (x.b, x.exclusive)
            angle = pitch(m["A"], m["fs"].item(), stays, tag, x.c)
            assert np.isclose(angle, x.angle, equal_nan=True)
            result = -1
            reason = "no clock"
            for other in times:
                if other == tag or other[:-1] != tag[:-1] or tag[-4:] not in offsets:
                    continue
                shift = offsets[tag[-4:]] - offsets[other[-4:]]
                try:
                    r = {i: times[other][i + shift] for i in range(x.t - 1, x.t + 10)}
                except KeyError:
                    reason = "no coverage"
                    continue
                reason = "depth"
                if r[x.t - 1] < 10 and max(r.values()) < 20:
                    peak = max(times[tag][i] - max(0, r[i] - r[x.t - 1]) for i in range(x.c, j))
                    assert np.isclose(peak, x.residual)
                    result = int(peak >= 10)
            assert result == x.p0
            if result == -1:
                missing[tag, x.t] = reason
            status = 0 if angle > -5 or result == 0 else -1 if math.isnan(angle) else result
            checks.setdefault((tag, x.t), []).append(status)
    assert not runs
    print("missing references by bin", Counter(missing.values()))
    return {key: 1 if 1 in v else 0 if not any(v) else -1 for key, v in checks.items()}


def check_overlap(root, events):
    """Find the last surface second before 50 m, working back from depth."""
    for tag, rows in events.groupby("tag"):
        if tag.endswith("133b"):
            continue
        (path,) = (root / "S06").glob(tag + "prh*.mat")
        data = audit.s06.loadmat(path, variable_names=["p", "fs"], repair=("faults", "end"))
        fs = data["fs"].item()
        raw = data["p"].ravel()
        cuts = np.ceil(np.arange(int(len(raw) / fs) + 1) * fs).astype(int)
        p = np.add.reduceat(raw[: cuts[-1]].astype(float), cuts[:-1]) / np.diff(cuts)
        exits = {}
        for j in np.flatnonzero((p >= 50) & (np.roll(p, 1) < 50)):
            k = j - 1
            while k >= 0 and 10 < p[k] < 50:
                k -= 1
            if k >= 0 and p[k] <= 10:
                exits[k + 1] = j
        for x in rows.drop_duplicates("t").itertuples():
            reached = [j for i, j in exits.items() if x.t <= i < x.t + 10]
            assert len(reached) == len(x.hits)
            for j, (s, exposed) in zip(reached, x.hits):
                still = np.where((p[:j] <= 10) & (p[:j] - np.roll(p, 10)[:j] < 1))[0]
                assert still[-1] == s
                with open(root / "retag.csv") as f:
                    ends = [
                        float(r["TsTo"]) + float(r["Duration"] or 0)
                        for r in csv.DictReader(f)
                        if r["Tag"] == "sw" + tag[-4:] and float(r["Focal"]) == 0
                    ]
                assert any(s - 120 <= end < s for end in ends) == exposed
                print("50 m overlap", tag, x.t, s, exposed)


def totals(frame, result, checks):
    groups = {r.group for r in frame.itertuples()}
    dates = frame.groupby("group").date.nunique()
    tags = frame.groupby("date").tag.nunique()
    n = Counter(frame.tag)
    terms = []
    for r in frame.itertuples():
        status = checks.get((r.tag, r.t), 1)
        w = 1000 / (len(groups) * dates[r.group] * tags[r.date] * n[r.tag])

        def score(i, r=r):
            p, q = getattr(r, "h" + i), getattr(r, "r" + i)
            return [1 - p, p * (1 - q), p * q]

        ratios = [w * (math.log2(y) - math.log2(x)) for x, y in zip(score("0"), score("1"))]
        old = ratios[int(r.H + r.D)]
        revised = ratios[0] if status == 0 else old
        choices = [old, ratios[0]] if status == -1 else [revised]
        terms.append((old, revised, min(choices), max(choices)))
    calculated = list(map(math.fsum, zip(*terms)))
    np.testing.assert_allclose(calculated, result[["joint", "fixed", "low", "high"]], atol=1e-10, rtol=0)
    print("verified", len(frame), calculated)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    events, bins, q, full, strict = audit.run(root)
    segments, times = load(root)
    labels, runs = recount(root, segments)
    assert labels == {
        (r.tag, r.t): (r.cue, -1 if math.isnan(r.H) else int(r.H + r.D)) for r in q.itertuples()
    }
    checks = confirm(root, events, times, runs)
    check_overlap(root, events)
    assert checks == bins.joint0.to_dict()
    print("verified", len(labels), "issued", len(events), "crossings", Counter(checks.values()))
    for frame, result in (full, strict):
        totals(frame, result, checks)
        removal = frame.p0 == 0
        delta = np.log2((1 - frame.h1) / (1 - frame.h0)) - frame.joint
        assert np.allclose(frame.pressure, frame.joint + np.where(removal, delta, 0))
    for shift in (-1, 1, -60, 60):
        shared = bins[(bins.p0 >= 0) & (bins[f"p{shift}"] >= 0)]
        print(
            "shift",
            shift,
            len(shared),
            "pressure switches",
            sum(shared.p0 != shared[f"p{shift}"]),
            "joint changes including missing",
            sum(bins.joint0 != bins[f"joint{shift}"]),
        )
