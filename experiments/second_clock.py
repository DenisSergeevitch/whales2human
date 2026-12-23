"""Check whether one tag's depth and click records share a second grid."""
import argparse
import hashlib
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import numpy as np
import rdata

PROFILE = "638955234a5a44f64a9b82a1e9a96f3d32e237d8eea2240ab4594a060dfd6d1d"
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHIFTS = range(-120, 121)
MARGIN = 181
RULES = ("nearest", "floor", "ceiling")


def read(profile, clicks):
    for path, digest in ((profile, PROFILE), (clicks, CLICKS)):
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"unexpected input {path.name}")
    data = rdata.read_rda(profile)["depthprof1"].sort_values("second")
    seconds = data["second"].to_numpy(dtype=float)
    if not data["tag"].eq("sw02_254c").all() or not np.array_equal(seconds, np.arange(len(data))):
        raise ValueError("expected complete zero-based seconds on sw02_254c")
    times, levels = [], []
    with clicks.open("rb") as f:
        next(f)
        for line in f:
            _, sec, tag, depth = line.split()
            if tag == b'"sw02_254c"':
                t = Decimal(sec.decode())
                if not t.is_finite() or t < 0:
                    raise ValueError("invalid time")
                times.append(t)
                levels.append(float(depth) if depth != b"NA" else np.nan)
    unique = np.unique(times, return_index=True)[1]
    bins = np.array([[int(t + Decimal("0.5")), int(t), int(t) + (t != int(t))]
                     for t in times], dtype=int).T
    print("seconds", len(data), "rows", len(times), "repeats", len(times)-len(unique),
          "missing depth", sum(~np.isfinite(levels)))
    return data, bins, np.asarray(levels), unique, times


def depth_errors(z, q, depth, low, high):
    ok = np.isfinite(z) & (q >= low + MARGIN) & (q <= high - MARGIN)
    ix = np.flatnonzero(ok)
    for k in SHIFTS:
        ok[ix] &= np.isfinite(depth[q[ix] + k])
    errors = {k: np.mean(abs(z[ok] - depth[q[ok] + k])) for k in SHIFTS}
    order = sorted(errors, key=lambda k: (errors[k], abs(k), k))
    print("depth", ok.sum(), "excluded from half",
          ((q >= low) & (q <= high)).sum()-ok.sum(), "top two",
          [(k, round(float(errors[k]), 6)) for k in order[:2]],
          f"zero {errors[0]:.6f}")
    return int(ok.sum()), order[0], errors


def series(q, low, high):
    keep = q[(q >= low) & (q <= high)]
    return np.bincount(keep - low, minlength=high - low + 1)


def loss(a, b):
    total = int(a.sum() + b.sum())
    return Fraction(int(abs(a-b).sum()), total) if total else None


def report(label, sec, a, b):
    diff = abs(a-b)
    i = np.argmax(diff)
    err = loss(a, b)
    print(label, "seconds", len(a), "published", a.sum(), "mapped", b.sum(),
          "different", np.count_nonzero(diff), "unpaired", diff.sum(), "loss",
          "NA" if err is None else f"{float(err):.8f}", "worst second/counts",
          (f"{sec[i]}/{a[i]}/{b[i]}" if diff[i] else "-"))
    return err


def fit(counts, ix, target):
    def key(pair):
        rule, k = pair
        return loss(target, counts[rule][ix-k]), rule, abs(k), k
    return min(((r, k) for r in range(3) for k in SHIFTS), key=key)


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return edges[::2], edges[1::2] - edges[::2]


def longest(mask):
    return int(runs(mask)[1].max(initial=0))


def blanks(sec, a, b, seed):
    if np.any(a > b):
        print("profile exceeds floor")
        return 0
    if np.any(np.diff(sec) != 1):
        raise ValueError("expected contiguous interior")
    empty = (a == 0) & (b > 0)
    partial = (a > 0) & (b > a)
    start, length = runs(empty)
    peak = longest(empty)
    print("blanks", empty.sum(), "marks", b[empty].sum(), "partial", partial.sum(),
          "partial excess", (b-a)[partial].sum(), "run histogram",
          dict(zip(*[x.tolist() for x in np.unique(length, return_counts=True)])))
    if peak:
        i = start[length.argmax()]
        print("first longest", sec[i], "length", peak, "marks", b[i:i+peak].sum())
    print("profile offset -1/+1", *(longest((a[s] == 0) & (b[1:-1] > 0))
                                     for s in (slice(2, None), slice(None, -2))))
    block = np.arange(len(a))//1800
    after = [longest(empty & (block != j)) for j in np.unique(block)]
    print("drop one block range", min(after), max(after))
    groups = []
    for j in np.unique(block):
        ix = np.flatnonzero(block == j)
        if b[ix].sum():
            groups.append((np.repeat(ix, b[ix]), int((b[ix]-a[ix]).sum())))
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(999):
        take = [marks[rng.choice(len(marks), size=n, replace=False)] for marks, n in groups]
        removed = np.bincount(np.concatenate(take), minlength=len(b))
        draws.append(longest((removed == b) & (b > 0)))
    print("thinned median/max/reaching", int(np.median(draws)), max(draws),
          sum(x >= peak for x in draws), "of", len(draws))
    return peak


def challenge(sec, a, b, times, seed, peak):
    order = sorted(times)
    regular = [Decimal("0.2") < y-x < 5 for x, y in zip(order, order[1:])]
    forward = np.array(regular + [False])
    back = np.array([False] + regular)
    floored = np.array([int(t) for t in order])
    s, lengths = runs((a == 0) & (b > 0))
    i = s[lengths.argmax()]
    for name, mask in (("outgoing", forward), ("incoming", back), ("both", forward & back)):
        marked = np.bincount(floored[mask], minlength=sec[-1]+1)[sec]
        width = longest((a == 0) & (marked > 0))
        print(name, "longest", width, "marks in original run", marked[i:i+peak].sum())
        if name == "outgoing":
            main = width
    block = np.arange(len(a))//1800
    strata = [np.flatnonzero((block == j) & (b == count))
              for j in np.unique(block) for count in np.unique(b[block == j]) if count > 0]
    rng = np.random.default_rng(seed)
    shuffled = a.copy()
    lengths = []
    for _ in range(999):
        for ix in strata:
            shuffled[ix] = rng.permutation(a[ix])
        lengths.append(longest((shuffled == 0) & (b > 0)))
    hits = sum(x >= peak for x in lengths)
    print("matched median/max/reaching", int(np.median(lengths)), max(lengths), hits, "of", len(lengths))
    return main >= 10 and hits <= 49


def run(profile, clicks):
    data, bins, z, unique, times = read(profile, clicks)
    depth = data["depth"].to_numpy(dtype=float)
    ref = data["nclick"].to_numpy(dtype=float)
    keep = data["countdives"].ne("after_tag").to_numpy(dtype=bool)
    mid = (len(ref)-1)//2
    sizes, peaks, checks = [], [], []
    for low, high in ((0, mid), (mid+1, len(ref)-1)):
        print("half", low, high, "outside", ((bins[0] < low) | (bins[0] > high)).sum())
        n, best, mae = depth_errors(z, bins[0], depth, low, high)
        if low == 0:
            shift = best
        print("locked depth", shift, f"{mae[shift]:.6f}")
        counts = [series(q, low, high) for q in bins]
        values = ref[low:high+1]
        ok = np.isfinite(values) & (values >= 0) & (values == np.floor(values))
        ix = np.flatnonzero(ok)
        ix = ix[(ix >= MARGIN) & (ix < len(values)-MARGIN)]
        target = values[ix].astype(int)
        sec = ix + low
        sizes.extend([n, int(target.sum())])
        if min(sizes) < 100:
            print("inconclusive")
            return
        print("missing counts", (~ok).sum(), "edge seconds", 2*MARGIN,
              "remaining without after_tag", keep[sec].sum())
        best_count = fit(counts, ix, target)
        if low == 0:
            learned = best_count

        def score(name, rule, k):
            return report(f"{name} {RULES[rule]} {k}", sec, target, counts[rule][ix-k])

        primary = score("locked", 0, shift)
        for edge, span in (("left", np.arange(MARGIN)),
                           ("right", np.arange(len(values)-MARGIN, len(values)))):
            span = span[ok[span]]
            predicted = np.zeros_like(span)
            valid = (span-shift >= 0) & (span-shift < len(values))
            predicted[valid] = counts[0][span[valid]-shift]
            report(edge, span+low, values[span].astype(int), predicted)
        score("best within half", *best_count)
        peaks.append(blanks(sec, target, counts[1][ix], 1020 + int(low != 0)))
        checks.append(challenge(sec, target, counts[1][ix], times, 1022 + int(low != 0), peaks[-1]))
        if low == 0:
            continue
        score("zero", 0, 0)
        controls = [score("control", 0, shift+d) for d in (-60, -1, 1, 60)]
        for rule in (1, 2):
            score("rounding", rule, shift)
        rival = score("early count fit", *learned)
        report("unique", sec, target, series(bins[0, unique], low, high)[ix-shift])
        predicted = counts[0][ix-shift]
        kept = keep[sec]
        report("without after_tag", sec[kept], target[kept], predicted[kept])
        blocks = (ix-MARGIN)//1800
        removed = []
        for j in np.unique(blocks):
            m = blocks == j
            report(f"block {j}", sec[m], target[m], predicted[m])
            removed.append(float(loss(target[~m], predicted[~m])))
        print("drop one block", f"{min(removed):.8f}", f"{max(removed):.8f}")
        passed = (primary <= Fraction(1, 100) and min(controls)-primary >= Fraction(5, 100)
                  and primary-rival <= Fraction(1, 100))
        print("depth transfer", "pass" if passed else "fail")
        print("ten-second blanks", "pass" if min(peaks) >= 10 else "fail")
        print("interval and rate checks", "pass" if all(checks) else "fail")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("clicks", type=Path)
    run(**vars(parser.parse_args()))
