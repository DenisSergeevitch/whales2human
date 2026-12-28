"""Recount T-3149 from the file with T-2679's separate stdlib matcher."""
from bisect import bisect_left, bisect_right
from hashlib import sha256
from math import isfinite
from pathlib import Path
import runpy
import sys

import numpy as np


CHECK = Path(__file__).resolve().parents[1] / "s429c-paired-pause-synchrony/check.py"
if sha256(CHECK.read_bytes()).hexdigest() != "8e819a1b31dc2b31b032d0ae9865a04139eaa69be2b4da725f85c7c273c22069":
    raise ValueError("Expected the checker from T-2679 at 6cd265af")
ref = runpy.run_path(str(CHECK))


def load(path):
    ref["sha_ok"](path)
    tags = {name.rstrip("2"): {} for pair in ref["PAIRS"] for name in pair}
    with path.open(encoding="utf-8-sig") as source:
        next(source)
        for line in source:
            p = line.split()
            name = p[2].strip('"')
            if name in tags and "NA" not in (p[1], p[3]):
                t, z = float(p[1]), float(p[3])
                if isfinite(t) and isfinite(z):
                    tags[name].setdefault(t, z)
    series = {name: sorted(d.items()) for name, d in tags.items()}
    c = series["sw15_078c"]
    series["sw15_078c"] = [r for r in c if r[0] <= 16346.25]
    series["sw15_078c2"] = [r for r in c if r[0] > 16346.25]
    return series


def account(times, edges):
    # Integrate time INSIDE short gaps to each boundary. The complement
    # of its increment is the time spent in pauses in that bin.
    t = np.array(times)
    g = np.diff(t)
    total = np.cumsum(np.r_[0, np.where(g <= 2.5, g, 0)])
    covered = np.interp(edges, t, total)
    pause = 1 - np.diff(covered) / 30
    underway = []
    for cut in edges[1:]:
        i = bisect_right(times, cut)
        underway.append(i < len(times) and cut - times[i-1] > 2.5)
    return pause, np.array(underway)


def matches(a, b):
    """Return starts, since a mask cannot tell which two blocks matched."""
    hits = set()
    for i in range(len(a)-4):
        first = bisect_left(b, a[i])
        for j in range(max(0, first-9), min(len(b)-4, first+10)):
            if abs(a[i]-b[j]) >= 2.5:
                continue
            if all(abs((a[i+p+1]-a[i+p]) - (b[j+p+1]-b[j+p])) < .002 for p in range(4)):
                hits.add((i, j))
    return hits


def runs(forward, backward):
    """Maximal overlapping blocks with the same alignment on both tags."""
    common = forward.intersection((j, i) for i, j in backward)
    chains = []
    for delta, i in sorted((j-i, i) for i, j in common):
        if chains and chains[-1][0] == delta and i < chains[-1][2]:
            chains[-1][2] = i+5
        else:
            chains.append([delta, i, i+5])
    return [((i, j), (i+d, j+d)) for d, i, j in chains]


def shortens(raw, kept, run, left):
    # A contiguous deleted block lies in one cleaned gap. Only that
    # gap can change, and all scored bins lie inside the cleaned span.
    insert = raw[slice(*run)]
    r = kept.searchsorted(insert[0])
    if r == 0 or r == len(kept):
        return False
    lo, hi = kept[r-1:r+1]
    right = left + 30
    if hi <= left or lo >= right or hi-lo <= 2.5:
        return False
    edges = np.r_[lo, insert, hi]
    widths = np.diff(np.clip(edges, left, right))
    return widths[np.diff(edges) <= 2.5].sum()/30 > 1e-10


def rebuild(tags, *, starts=False):
    for (first, second), shift in ref["PAIRS"].items():
        one = ref["usual_py"](tags[first])
        two = ref["usual_py"]([(t + shift, z) for t, z in tags[second]])
        original = [[r[0] for r in source] for source in (one, two)]
        kept = []
        for j, source in enumerate((one, two)):
            shared = ref["shared_py"](original[j], original[1-j])
            kept.append([mark for mark, flag in zip(source, shared) if not flag])
        chains = runs(matches(*original), matches(*original[::-1]))
        cleaned = [np.array([t for t, z in s]) for s in kept]
        start = max(s[0][0] for s in kept)
        n = int((min(s[-1][0] for s in kept) - start) / 30)
        edges = start + np.arange(n + 1) * 30
        bins, changed, crossing, prior, pauses = [], [], [], [], []
        for s, raw in zip(kept, original):
            t, z = map(list, zip(*s))
            control = ref["bins_py"](t, z, start, n)
            p, now = account(t, edges)
            q, then = account(raw, edges)
            np.testing.assert_allclose(p, [v["p"] for v in control], atol=1e-10, rtol=0)
            assert (p >= q - 1e-10).all()
            bins.append(control)
            changed.append(p - q > 1e-10)
            crossing.append(now)
            prior.append(then)
            pauses.append(p)
        for a, b in ((0, 1), (1, 0)):
            for k in range(n-2):
                own = bins[b][k]
                if own["nreg"] < 3 or not all(s[k+1]["near"] for s in bins):
                    continue
                if min(own["dm"], bins[a][k]["dm"], bins[b][k+1]["dm"]) < 100:
                    continue
                features = [pauses[b][k], own["pace"], own["dkm"], own["vz"], pauses[a][k]]
                keep = not (any(changed[a][k:k+3]) or any(changed[b][k:k+2]))
                if starts:
                    # Subtract the tail of the only gap that can cross this cut.
                    cut = edges[k+1]
                    times = kept[b]
                    i = bisect_right(times, cut, key=lambda r: r[0])
                    left, right = times[i-1][0], times[i][0]
                    carry = 0.0
                    if left < cut and right - left > 2.5:
                        carry = min(30, right - cut) / 30
                    yield first[:8], features, pauses[b][k+1] - carry, keep
                    continue
                joint = changed[a][k] and changed[b][k+1]
                new_a = crossing[a][k] and not prior[a][k]
                new_b = crossing[b][k] and not prior[b][k]
                single = joint and any(
                    shortens(original[a], cleaned[a], run[a], edges[k])
                    and shortens(original[b], cleaned[b], run[b], edges[k+1])
                    for run in chains
                )
                yield (first[:8], features, pauses[b][k+1], keep, joint, prior[b][k],
                       crossing[b][k], new_b, new_a and new_b, single)


def contributions(dates, x, y):
    # Solve least squares with explicit penalty rows instead of normal equations.
    out = np.zeros(len(y))
    groups = np.unique(dates)
    assert len(groups) == 8
    for d in groups:
        train = dates != d
        z = (x - x[train].mean(0)) / x[train].std(0, ddof=1)
        mean = y[train].mean()
        errors = []
        for width in (4, 5):
            design = np.vstack((z[train, :width], np.eye(width)))
            rhs = np.r_[y[train]-mean, np.zeros(width)]
            beta = np.linalg.lstsq(design, rhs, rcond=None)[0]
            errors.append((y[~train]-mean-z[~train, :width] @ beta)**2)
        out[~train] = (errors[0]-errors[1]) * (100 / len(groups)) / errors[0].sum()
    return out


def main(path):
    rows = rebuild(load(path))
    d, x, y, keep, joint, pre, post, new_b, new_both, single = map(np.array, zip(*rows))
    saved = contributions(d, x, y)
    stable = contributions(d[keep], x[keep], y[keep])
    print("date       n   joint    joint_pp  stable  B_pre B_post B_new both_new")
    for date in np.unique(d):
        s = d == date
        j = s & joint
        print(date, f"{s.sum():4} {j.sum():5} {saved[j].sum():+11.6f} {(s & keep).sum():6}",
              *(f"{v[j].sum():5}" for v in (pre, post, new_b, new_both)))
    for name, mask in (("all", np.ones(len(d), bool)), ("joint", joint),
                       ("joint B pre", joint & pre), ("joint B post", joint & post),
                       ("joint B new", joint & new_b), ("joint both new", joint & new_both)):
        print(name, mask.sum(), f"{saved[mask].sum():+.6f}")
    print("stable refit", keep.sum(), f"{stable.sum():+.6f}")
    assert (len(d), joint.sum(), keep.sum()) == (8235, 129, 7649)
    np.testing.assert_allclose([saved.sum(), saved[joint].sum(), stable.sum()],
                               [.308614, .214068, -.118215], atol=5e-7, rtol=0)
    print("Primary counts and gains agree.")
    print("date      one_run    points  unresolved    points")
    for date in [*np.unique(d), "all"]:
        selection = joint if date == "all" else joint & (d == date)
        yes, no = selection & single, selection & ~single
        print(f"{date:8} {yes.sum():8} {saved[yes].sum():+10.6f}",
              f"{no.sum():10} {saved[no].sum():+10.6f}")
    assert single.sum() == 58
    np.testing.assert_allclose(saved[single].sum(), .189130, atol=5e-7, rtol=0)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
