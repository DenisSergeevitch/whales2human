"""Insert measured four-phone triples and run the original detector on both streams."""
import csv
import sys
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
GULF = HERE.parents[1] / "gulf-pace"
sys.path.insert(0, str(GULF))
import tracks
import vla

FS = int(vla.FS)
GAINS = (0, -3, 3)
METRICS = ("triples", "hits", "background", "complete")
BEFORE, AFTER = range(-6, -1), range(1, 6)
CUT = np.arange(-48, 49)[:, None]
TAPER = (1 + np.cos(np.pi * np.maximum(abs(CUT) - 24, 0) / 24)) / 2


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def observed(q):
    a, b = [[int(q[f"m{k:+}"]) for k in side if q[f"m{k:+}"]] for side in (BEFORE, AFTER)]
    if min(len(a), len(b)) < 3 or median(a) < 6:
        return "unclear"
    return "drop" if 3 * median(b) <= median(a) else "other"


def beam(d, sine):
    """Return original row order by time and the indices of every steady triple."""
    b = d[abs(tracks.sine(d) - sine) <= .03]
    b = b[b[:, 0].argsort()]
    t = b[:, 0].astype(float)
    keep, triples = [], []
    for i, time in enumerate(t):
        if keep and time - t[keep[-1]] < .1:
            continue
        keep.append(i)
        if len(keep) >= 3:
            u, v, w = keep[-3:]
            a, z = t[v] - t[u], t[w] - t[v]
            if .35 < a < 1.6 and .35 < z < 1.6 and abs(a - z) < .2 * z:
                triples.append((u, v, w))
    if len(triples) != (tracks.steady(t)[0] if len(t) > 2 else 0):
        raise ValueError("steady rule changed")
    return b, triples


def donors(x, b, triples):
    n = len(triples)
    if n < 3:
        return [], "few"
    out = []
    for j in (n // 6, n // 2, 5 * n // 6):
        group = []
        first = round(b[triples[j][0], 0] * FS)
        for i in triples[j]:
            t, a, c, d = b[i, :4]
            centers = np.rint(t * FS + np.array([a, 0., c, d])).astype(int)
            ix = centers + CUT
            if ix.min() < 0 or ix.max() >= len(x):
                return [], "edge"
            cut = x[ix, np.arange(4)]
            if cut.min() <= -1 or cut.max() >= 32767 / 32768:
                return [], "full"
            group.append((centers - first, cut * TAPER))
        out.append(group)
    return out, "ok"


def inject(x, groups, slot):
    y, targets = x.copy(), []
    for j in range(9):
        gain = GAINS[(j // 3 + slot) % 3]
        times = []
        for offsets, cut in groups[j % 3]:
            at = (2 + 6 * j) * FS + offsets
            ix = at + CUT
            y[ix, np.arange(4)] += cut * 10 ** (gain / 20)
            if np.abs(y[ix, np.arange(4)]).max() > 1:
                return None, []
            times.append(at[1] / FS)
        targets.append((gain, times))
    return y, targets


def recover(y, targets, original, sine):
    b, triples = beam(vla.clicks(y)[0], sine)
    totals = {g: [0] * len(METRICS) for g in GAINS}
    for gain, times in targets:
        matched = []
        for t in times:
            if np.any(abs(original[:, 0] - t) <= .002):
                totals[gain][2] += 1
                continue
            delta = abs(b[:, 0] - t)
            if len(delta) and delta.min() <= .002:
                matched.append(int(delta.argmin()))
        totals[gain][0] += int(tuple(matched) in triples)
        totals[gain][1] += len(matched)
        totals[gain][3] += int(len(matched) == 3)  # diagnostic added after first scores
    return totals


def windows(q, moments):
    whale, end = q["whale"], int(q["end"])
    yield "own", end, end
    for r in moments:
        if r["kind"] == "joint" and whale in (r["whale_1"], r["whale_2"]):
            if abs(float(r["end_1"]) - float(r["end_2"])) >= .06:
                yield r["whale_1"] + "/" + r["whale_2"], int(r["first_end"]), int(r["second_end"])


def analyze(name, read):
    ends = {q["whale"]: q for q in rows(HERE.parent / "ends-sound.csv") if q["file"] == name}
    moments = [r for r in rows(HERE.parent / "review-moments.csv") if r["file"] == name]
    available = {int(r["end"]) + 60*k for r in ends.values()
                 for k in (*BEFORE, -1, *AFTER) if r[f"m{k:+}"]}
    detections, output = {}, []
    for whale, q in ends.items():
        end, sine = int(q["end"]), float(q["sine"])
        original, scores = {}, {}

        def baseline(at):
            if at not in detections:
                detections[at] = vla.clicks(read(at))[0]
            if at not in original:
                original[at] = beam(detections[at], sine)
            return original[at]

        discrepancies = []
        for k in (*BEFORE, -1, *AFTER):
            expected = q[f"m{k:+}"]
            if expected and len(baseline(end + 60*k)[1]) != int(expected):
                discrepancies.append(f"{k:+}:{expected}>{len(baseline(end + 60*k)[1])}")
        if discrepancies:
            groups, reason = [], "mismatch"
        elif not q["m-1"]:
            groups, reason = [], "missing"
        else:
            groups, reason = donors(read(end - 60), *baseline(end - 60))
        for key, first, last in windows(q, moments):
            result = dict(file=name, whale=whale, window=key, observed=observed(q),
                          donor=reason, slots=0, clipped=0, mismatch=" ".join(discrepancies))
            for gain in GAINS:
                for side in ("pre", "post"):
                    for metric in METRICS:
                        result[f"{metric}_{side}_{gain}"] = 0
            for slot, (l, h) in enumerate(zip(BEFORE, AFTER)):
                times = (first + 60*l, last + 60*h)
                if not groups or not available.issuperset(times):
                    continue
                for t in times:
                    if (t, slot) not in scores:
                        y, targets = inject(read(t), groups, slot)
                        scores[t, slot] = None if y is None else recover(y, targets, baseline(t)[0], sine)
                if any(scores[t, slot] is None for t in times):
                    result["clipped"] += 1
                    continue
                result["slots"] += 1
                for t, side in zip(times, ("pre", "post")):
                    for gain, values in scores[t, slot].items():
                        for metric, value in zip(METRICS, values):
                            result[f"{metric}_{side}_{gain}"] += value
            output.append(result)
    return output
