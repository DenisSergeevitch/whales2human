"""Second 200 ms calculation, from event rows through both loss differences.

No imports from the score code. Scan each recording on a uniform grid rather
than generating ticks from B starts. Count surviving gaps at the *open*
information cutoff, and fit by penalized reweighted least squares.
"""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import json
import math
from pathlib import Path

import numpy as np
from scipy.special import expit
import xlrd

S = 10**22 * 2**65
STEP = S // 5
MAY = ("2018-05-20", "2018-05-23")
# Last complete tick from the 60 kHz files. Check this against audio in full mode.
CLIPS = {
    "sw140a": {2: 689, 3: 277, 15: 844, 16: 711},
    "sw140b": {11: 639, 12: 588, 13: 341, 14: 329, 25: 800},
    "sw143a": {1: 148, 2: 1004, 3: 605, 4: 219, 5: 352, 6: 552, 7: 1048, 9: 811},
}


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def ticks(value):
    y = Fraction(value) * S
    assert y.denominator == 1
    return int(y)


def block(day):
    return {
        "2015-04-01": "2015-03-31",
        "2015-04-10": "2015-04-07",
        "2016-05-13": "2016-05-12",
    }.get(day, day)


def older(data):
    date_by_id = {}
    for r in rows(data / "S01/DominicaCodas.csv"):
        d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
        date_by_id[r["codaNUM2018"]] = f"{y:04d}-{m:02d}-{d:02d}"
    annotations = defaultdict(list)
    dates = defaultdict(Counter)
    for r in rows(data / "S19A/dswp-2014-2016-retagged-maor-2025.csv"):
        tag = r["Tag"]
        if r["codaNUM2018"] in date_by_id:
            dates[tag][date_by_id[r["codaNUM2018"]]] += 1
        if not r["Focal"].strip():
            continue
        n = int(r["nClicks"])
        clicks = [ticks(r["TsTo"])]
        for j in range(1, min(41, n)):
            delta = ticks(r[f"ICI{j}"])
            if delta <= 0:
                break
            clicks.append(clicks[-1] + delta)
        annotations[tag].append(
            (int(float(r["Focal"])), clicks, n == len(clicks) and n <= 40)
        )
    wear = {
        "sw" + r["tag"][-4:]: (int(r["on_whale_s"]) + 90, int(r["off_whale_s"]) - 30)
        for r in rows(data / "deployments.csv")
    }
    history = []
    calls = []
    for tag, group in sorted(annotations.items()):
        day = dates[tag].most_common(1)[0][0]
        calls.extend((day, s) for role, s, valid in group if role == 0 and valid)
        if tag not in ("sw078c", "sw091a", "sw133a"):
            lo, hi = wear[tag]
            history.append((day, tag, lo * 5, hi * 5, group))
    assert len(calls) == 2341
    return history, calls


def may(data, from_audio):
    for tag, clips in CLIPS.items():
        for num, stop in clips.items():
            name = f"{tag}_Coda_{num}"
            day = MAY[int(tag == "sw143a")]
            table = xlrd.open_workbook(
                str(data / "S04" / (name + ".xls"))
            ).sheet_by_index(0)
            if from_audio:
                import soundfile

                info = soundfile.info(str(data / "S04" / (name + ".flac")))
                assert info.samplerate == 60000 and info.frames // 12000 == stop + 1
            entries = []
            for cells in list(table.get_rows())[1:]:
                assert cells[1].value in (0, 1)
                times = sorted(
                    ticks(c.value) for c in cells[4:] if c.ctype == xlrd.XL_CELL_NUMBER
                )
                if times:
                    end = next(
                        (i for i in range(1, len(times)) if times[i] == times[i - 1]),
                        len(times),
                    )
                    entries.append((int(cells[1].value), times[:end], True))
            yield day, name, 15, stop, entries


def waiting(calls, omitted):
    last = Counter()
    gaps = defaultdict(list)
    for d, row in calls:
        if block(d) == omitted:
            continue
        last[min(9, len(row))] += 1
        for k in range(1, len(row)):
            gaps[min(9, k)].append(row[k] - row[k - 1])
    for v in gaps.values():
        v.sort()
    all_gaps = sorted(t for v in gaps.values() for t in v)
    n = sum(last.values())

    def model(k, age):
        q = n / (n + len(all_gaps) - bisect_left(all_gaps, age))
        k = min(k, 9)
        p = (last[k] + q) / (last[k] + 1 + len(gaps[k]) - bisect_left(gaps[k], age))
        return (p, q, float(age > S // 4 + 1))

    return model


def outside(series, cut, model):
    # Compute cumulative probabilities of no recent ending, then difference.
    running = [1.0] * 3
    old = [0.0] * 3
    none = [[1.0] * 4 for _ in range(3)]
    third = False
    new = False
    for row in series:
        if row[0] >= cut:
            break
        if row[-1] < cut - 60 * S:
            continue
        n = bisect_left(row, cut)
        age = cut - row[n - 1]
        if age > 60 * S:
            continue
        if row[0] >= cut - 39 * S // 50:
            new = True
            third |= n >= 3
        for j, p in enumerate(model(n, age)):
            running[j] *= p
            if age > 2 * S:
                old[j] += p
            for i, edge in enumerate((S // 4, 2 * S, 4 * S, 8 * S)):
                if age <= edge + 1:
                    none[j][i] *= 1 - p
    z = []
    for j in range(3):
        prior = [1.0] + none[j]
        z.append(
            [1 - running[j], math.log1p(old[j])]
            + [u - v for u, v in zip(prior, prior[1:])]
        )
    return [int(third), int(new and not third)], z


def design(recordings, calls):
    banks = {}
    all_rows = []
    for day, _, lo, hi, events in recordings:
        skip = None if day in MAY else block(day)
        if skip not in banks:
            banks[skip] = waiting(calls, skip)
        model = banks[skip]
        a = sorted(c for role, c, _ in events if role == 0)
        b = sorted((c for role, c, _ in events if role == 1), key=lambda s: s[0])
        starts = [c[0] for c in b]
        for i in range(lo, hi + 1):
            t = i * STEP
            k = bisect_left(starts, t)
            if not k or not S <= t - starts[k - 1] <= 8 * S:
                continue
            y = int(k < len(b) and starts[k] < t + STEP)
            v = b[k - 1]
            n = bisect_left(v, t)
            age = (t - v[0]) / S
            h = [
                1,
                math.log(age),
                age,
                age * age,
                *[float(z <= age < z + 1) for z in range(2, 8)],
                math.log1p(k - bisect_left(starts, t - 12 * S)),
                k - bisect_left(starts, t - 3 * S),
                math.log1p(n),
                min(3, (t - v[n - 1]) / S),
            ]
            lag = starts[k - 1] - starts[k - 2] if k >= 2 else 0
            dt = starts[k - 1] + lag - t
            valid = 3 * S <= 2 * lag <= 16 * S
            due = [float(valid and abs(dt) * 2 <= S), float(valid and 0 <= dt * 2 < S)]
            cut = t - S // 50
            short, full = outside(a, cut, model)
            back = outside(a, cut - 8 * S, model)[1][0]
            all_rows.append((day, y, h, due, short, full, back))
    d, y, h, due, short, z, back = map(np.asarray, zip(*all_rows))
    m = {}
    for i, key in enumerate(("standard", "forward")):
        base = np.column_stack((h, due[:, i], short))
        m[key] = {
            "old": base,
            "own": np.c_[base, z[:, 0, :2]],
            "shift": np.c_[base, z[:, 0, :2], back[:, 2:]],
            **{
                name: np.c_[base, z[:, j, :]]
                for j, name in enumerate(("count", "pooled", "hard"))
            },
        }
    return d, y, m


def irls(x, y):
    beta = np.zeros(x.shape[1])
    penalty = np.ones_like(beta)
    penalty[0] = 0
    for _ in range(80):
        mu = expit(x @ beta)
        w = mu * (1 - mu)
        delta = np.linalg.solve(
            (x.T * w) @ x + np.diag(penalty), x.T @ (y - mu) - beta * penalty
        )
        beta += delta
        if max(abs(delta)) < 1e-10:
            return beta
    raise RuntimeError("Unconverged reweighted fit")


def verify(data, reference, from_audio):
    historic, calls = older(data)
    _, y, x = design(historic, calls)
    days, target, z = design(may(data, from_audio), calls)
    assert (len(y), sum(y), len(target), sum(target)) == (26211, 1017, 4756, 176)
    values = []
    errors = []
    for version, models in x.items():
        losses = {}
        for name, matrix in models.items():
            logits = z[version][name] @ irls(matrix, y)
            losses[name] = np.column_stack(
                (
                    (expit(logits) - target) ** 2,
                    np.logaddexp(0, logits) - target * logits,
                )
            )
        for day in MAY:
            subset = days == day
            for name in ("old", "own", "hard", "pooled", "shift"):
                b, ll = (losses[name][subset] - losses["count"][subset]).mean(axis=0)
                r = reference[version]["days"][day]
                assert (
                    int(subset.sum()) == r["n"] and int(target[subset].sum()) == r["y"]
                )
                errors.extend(
                    [
                        abs(b - r["gains"][name]["brier"]),
                        abs(ll - r["gains"][name]["log"]),
                    ]
                )
                if name == "old":
                    values.append(float(b))
    if max(errors) >= 1e-9:
        raise ValueError(f"Maximum discrepancy {max(errors)}")
    return dict(checked=len(errors), max_error=max(errors), brier_vs_old=values)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("fixed", type=Path)
    p.add_argument("--audio", action="store_true")
    args = p.parse_args()
    print(
        json.dumps(
            verify(args.data, json.loads(args.fixed.read_text()), args.audio), indent=2
        )
    )
