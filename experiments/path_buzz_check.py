"""T-375. Second calculation from source rows, also bounding sign changes."""
import argparse
import hashlib
import math
from collections import Counter, namedtuple
from fractions import Fraction
from pathlib import Path
from statistics import fmean

import numpy as np
import rdata

TRAIN = ["199a/199b", "182a/182b", "186a/186b"]
TEST = ["241a/241b", "244a/245a", "255b/255c", "259a/259b"]
Minute = namedtuple("Minute", "row depth strokes mark baseline")
Sample = namedtuple("Sample", "group key run x y check rigid endpoint_base")


def read(folder, late):
    name, digest = (
        ("Supplementary_data.Rdata",
         "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
        if late else
        ("Manuscript_mtab_etab.Rd",
         "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")
    )
    path = folder / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    raw = rdata.read_rda(path)
    out = {}
    for pair in TEST if late else TRAIN:
        for tag in pair.split("/"):
            out[tag] = {}
    for i, x in enumerate(raw["mtab"].itertuples(index=False), 1):
        name = x.ind if late else x.Tag_ID
        tag = name[-4:]
        if tag not in out:
            continue
        t = 10 * (x.datetime if late else x.Start_UTC)
        assert abs(round(t) - t) < .001 and round(t) not in out[tag]
        count = x.BUZZ_pres if late else x.nBUZZ
        mark = int(count > 0) if math.isfinite(count) and count >= 0 else None
        base = raw["fitBool_baseline"][i - 1] if late else x.Session == "Baseline"
        out[tag][round(t)] = Minute(i, x.depth_first, x.fluken if late else x.fl_rate,
                                    mark, bool(base))
    for stream in out.values():
        # A_cut - 20 through A_cut - 1 below refer to physical rows.
        rows = [stream[t].row for t in sorted(stream)]
        assert rows and all(y == x + 1 for x, y in zip(rows, rows[1:]))
    return out


def history(stream, t, length):
    window = [stream.get(s) for s in range(t - length * 600, t + 1, 600)]
    if (all(x and x.baseline and math.isfinite(x.depth) for x in window)
            and all(x.mark is not None and math.isfinite(x.strokes) for x in window[:-1])):
        return window


def band(a, lo, hi):
    # For each observed A step count visits, marks and their overlap.
    bins = {k: [] for k in (-1, 0, 1)}
    for m, nxt in zip(a, a[1:]):
        v = nxt.depth - m.depth
        bins[int(v >= 20) - int(v <= -20)].append(
            (*sorted((m.depth, nxt.depth)), m.mark))
    features = []
    expected = lower = upper = Fraction()
    visited = observed = 0
    mixed = False
    for steps in bins.values():
        n = len(steps)
        k = sum(x for _, _, x in steps)
        h = sum(lo <= (p + q) / 2 <= hi for p, q, _ in steps)
        features.extend((n, h, k))
        visited += h
        if n:
            expected += Fraction(k * h, n)
            mixed |= 0 < k < n and 0 < h < n
        for p, q, x in steps:
            observed += x * (lo <= (p + q) / 2 <= hi)
            # Each visit contributes mark minus the within-class fraction.
            # Segment wholly inside: forced. Partial intersection: optional.
            value = x - Fraction(k, n)
            if lo <= p and q <= hi:
                lower += value
                upper += value
            elif q >= lo and p <= hi:
                lower += min(value, 0)
                upper += max(value, 0)
    assert lower <= observed - expected <= upper
    s = (observed - expected) / max(visited, 1)
    rigid = lower > 0 or upper < 0
    status = "fixed" if rigid else ("both" if lower < 0 < upper else "zero")
    return features + [float(expected)], mixed, [visited, observed, float(expected), float(s)], status


def samples(pair, data):
    left, right = pair.split("/")
    for sender, receiver in [(left, right), (right, left)]:
        src, dst = data[sender], data[receiver]
        for t in sorted(dst):
            b = history(dst, t, 5)
            if not b or b[5].depth < 100:
                continue
            d = b[5].depth
            last = d - b[4].depth
            prev = b[4].depth - b[3].depth
            if min(abs(last), abs(prev)) < 20 or last * prev < 0:
                continue
            lag = 600 + (t - min(src)) % 600
            a = history(src, t - lag, 20)
            if not a or t + 600 not in dst or not math.isfinite(dst[t + 600].depth):
                continue
            sign = 1 if last > 0 else -1
            r = t - 1200
            while r - 600 in dst and sign * (dst[r].depth - dst[r - 600].depth) >= 20:
                r -= 600
            extra, mixed, check, status = band(a, min(d, d + last) - 50, max(d, d + last) + 50)
            end = a[20].depth
            features = [d, sign, abs(last), sign * prev, (d - b[0].depth) * sign,
                        b[4].strokes, fmean(m.strokes for m in b[:5]), b[4].mark,
                        sum(m.mark for m in b[:5]), end, end - a[19].depth,
                        end - a[15].depth, (end - d) * sign, abs(d - end),
                        a[19].strokes, fmean(m.strokes for m in a[:20]), lag / 10] + extra
            key = (pair[:3], sender + ">" + receiver, a[20].row, b[5].row)
            y = sign * (dst[t + 600].depth - d)
            values = [dst[r].row, lag / 10] + check + [sign * prev, abs(last), y]
            yield Sample(pair, key, dst[r].row, features, y, values, status if mixed else None,
                         dst[t + 600].baseline)


def fit(train, size):
    x = np.array([s.x[:size] for s in train])
    y = np.array([s.y for s in train])
    mu, sd = x.mean(axis=0), x.std(axis=0)
    # Solve augmented least squares with an unpenalized constant.
    z = np.column_stack((x - mu, np.ones(len(y))))
    penalty = np.column_stack((np.diag(sd * np.sqrt(20)), np.zeros(size)))
    beta = np.linalg.lstsq(np.vstack((z, penalty)), np.r_[y, np.zeros(size)], rcond=None)[0]
    return lambda v: (v[:size] - mu) @ beta[:-1] + beta[-1]


def hindsight(records):
    """Maximum saving from subtracting any nondecreasing f(s) with f(0)=0."""
    sizes = Counter(pair for pair, _, _ in records)
    for sign in (-1, 1):
        # On each side fit a nonnegative correction magnitude by |s|.
        bins = {}
        for pair, s, error in records:
            if sign * s > 0:
                bins.setdefault(abs(s), []).append((1 / (len(sizes) * sizes[pair]), sign * error))
        if not bins:
            continue
        mass, total = [], []
        blocks = []
        for key in sorted(bins):
            mass.append(sum(w for w, _ in bins[key]))
            total.append(sum(w * e for w, e in bins[key]))
            blocks.append((mass[-1], total[-1]))
            while len(blocks) > 1:
                a, b = blocks[-2]
                c, d = blocks[-1]
                if b / a <= d / c:
                    break
                blocks[-2:] = [(a + c, b + d)]
        gain = sum(max(0, t) ** 2 / w for w, t in blocks)
        # Reconstruct each fitted value by the max-min formula over
        # contiguous intervals containing it. Check the actual loss drop.
        w, t = np.cumsum([0] + mass), np.cumsum([0] + total)
        check = 0.
        for j, key in enumerate(sorted(bins)):
            avg = ((t[j + 1:] - t[:j + 1, None]) / (w[j + 1:] - w[:j + 1, None]))
            correction = max(0, avg.min(axis=1).max())
            check += sum(v * (e ** 2 - (e - correction) ** 2) for v, e in bins[key])
        assert abs(check - gain) < 1e-8
        print("hindsight", sign, len(bins), "distinct magnitudes, saving", f"{gain:.6f}")


def endpoint_check(training, test):
    """Post hoc only. B's next baseline flag is unavailable at prediction."""
    for label, rows in (("train", training), ("test", test)):
        print("outside at follow-up", label, [s.key for s in rows if not s.endpoint_base])
    train = [s for s in training if s.endpoint_base]
    keep = [s for s in test if s.endpoint_base]
    own, both = fit(train, 9), fit(train, 27)
    scores = []
    for pair in TEST:
        losses = []
        for s in keep:
            if s.group == pair:
                context = both(s.x)
                preds = (own(s.x), context, context - 10 * s.check[5])
                losses.append([(p - s.y) ** 2 for p in preds])
        scores.append(np.mean(losses, axis=0))
    print("baseline endpoints", len(train), "train", len(keep), "test, B/context/cue",
          *(f"{v:.6f}" for v in np.mean(scores, axis=0)))


def verify(folder, log, transfer, details):
    data = read(folder, False)
    if transfer:
        data.update(read(folder, True))
    saved = {}
    for line in log.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("case "):
            _, pair, names, i, j, *rest = line.split()
            key = (pair, names, int(i), int(j))
            assert key not in saved
            saved[key] = np.array(rest, dtype=float)
    training = [s for p in TRAIN for s in samples(p, data)]
    scored = []
    rows = []
    records = []
    seen = set()
    slower = Counter()
    error = 0.
    for pair in TEST if transfer else TRAIN:
        train = [s for s in training if s.group != pair]
        solo, full = fit(train, 9), fit(train, 27)
        for s in samples(pair, data):
            if s.rigid is None:
                continue
            scored.append(s)
            own, base = solo(s.x), full(s.x)
            delta = 10 * s.check[5]
            cue = base - delta
            values = s.check + [own, base, cue, base - s.y, cue - s.y]
            logged = saved.pop(s.key)
            assert logged.shape == (len(values),), s.key
            diff = logged - values
            assert np.isfinite(diff).all() and max(abs(diff)) < 1e-7, s.key
            error = max(error, max(abs(diff)))
            losses = [(p - s.y) ** 2 for p in
                      (s.x[2], s.x[2] - delta, own, own - delta, base, cue)]
            rows.append((pair, s.rigid, losses))
            records.append((pair, s.check[5], base - s.y))
            seen.update(range(s.key[2] - 20, s.key[2]))
            side = "surplus" if delta > 0 else "deficit" if delta < 0 else "tie"
            slower[side] += int(s.y < s.x[2])
            if details:
                print("bound", *s.key, s.rigid, "B direction", s.x[1],
                      "A minutes/near/marked by motion", *s.x[17:26])
    assert rows and not saved
    print("verified", len(rows), "forecasts, max difference", f"{error:.3g}")
    pairs = TEST if transfer else TRAIN
    labels = {m.row: m.mark for pair in pairs for tag in pair.split("/")
              for m in data[tag].values()}
    print("distinct A minutes", len(seen), "marked", sum(labels[k] for k in seen))
    print("less progress than previous minute", dict(slower))
    print("MSE before and after adjustment for continuation, B alone and context")
    for group in [*pairs, "all", "fixed", "other"]:
        selected = [(p, k, v) for p, k, v in rows if group == "all" or p == group
                    or group == "fixed" and k == "fixed" or group == "other" and k != "fixed"]
        per_pair = [np.mean([v for p, _, v in selected if p == pair], axis=0)
                    for pair in sorted({p for p, _, _ in selected})]
        if per_pair:
            print(group, len(selected), dict(Counter(k for _, k, _ in selected)),
                  len(per_pair), "pairs", *(f"{v:.6f}" for v in np.mean(per_pair, axis=0)))
    if transfer:
        hindsight(records)
        endpoint_check(training, scored)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true", help="Show sign checks for each case")
    args = parser.parse_args()
    verify(args.folder, args.log, args.transfer, args.details)
