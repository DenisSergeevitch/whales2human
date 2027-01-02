"""Enumerate candidate *brackets* first, then look up witnesses in a 3D time index."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from prepare import roster

LIMIT = 96
GAP = 2400
VIEWS = roster()


def marks(out, key):
    with np.load(out / "marks" / (key+".npz"), allow_pickle=False) as f:
        assert str(f["raw"]) == VIEWS[key]["raw"]
        return f["t"], f["u"], f["v"], f["w"]


def eligible(t, w):
    a, b = VIEWS[t], VIEWS[w]
    return (a["source"] == b["source"] and a["device"] != b["device"] and
            (a["window"] == b["window"] or a["date"] != b["date"]))


def envelopes(t, u, stop):
    """Exact allowable integer offsets for the three marks in a target cone."""
    low, high = t.searchsorted([8*16000, stop])
    cone = np.cos(np.deg2rad(6))
    for i in range(low, high):
        a = t[i]
        lo, hi = t.searchsorted([a-19400, a+58000])
        ids = lo + np.flatnonzero(u[lo:hi] @ u[i] >= cone)
        local = t[ids] - a
        if len(local) < 4 or local[0] > -5504 or local[-1] < 16704:
            continue
        # P and A can have no mark at least 150 ms from both. Ditto B and N.
        x, l, z, y, r, s = local.searchsorted([-19296, -5503, 1-GAP, GAP, 11104, 38497])
        if x >= l or r >= s:
            continue
        for p in range(x, l):
            if local[z-1] >= local[p]+GAP:
                continue
            for b in range(r, s):
                j, k, h, e = local.searchsorted([local[b]+GAP, local[b]+5408,
                                                 local[b]+19393, local[b]-GAP+1])
                for n in range(k, h):
                    if local[j] <= local[n]-GAP:
                        break
                    ix = [p, b, n]
                    centers = local[ix]
                    # Reject a look-up center if a second local mark lies within 96 too.
                    lower = [max(local[g]-LIMIT, local[g-1]+LIMIT+1) if g else local[g]-LIMIT
                             for g in ix]
                    upper = [min(local[g]+LIMIT, local[g+1]-LIMIT-1)
                             if g+1 < len(local) else local[g]+LIMIT for g in ix]
                    if any(left > right for left, right in zip(lower, upper)):
                        continue
                    flank = int(t[ids[p]]), int(a), int(t[ids[b]]), int(t[ids[n]])
                    inside = -1 if e-y > 1 else int(t[ids[y]]) if e-y == 1 else 0
                    yield flank, inside, centers, lower, upper


def index(out, site):
    pool, source, ntrains = [], [], {}
    for w in VIEWS:
        if w[0] != site:
            continue
        trains = marks(out, w)[3]
        ntrains[w] = len(trains)
        source.extend([w] * len(trains))
        pool.extend(tuple(map(int, seq)) for seq in trains)
    xyz = np.array([(p-a, b-a, n-a) for p, a, _, b, n in pool])
    return source, pool, xyz, cKDTree(xyz), ntrains


def candidates(target, t, u, lookup):
    src, pool, xyz, tree, sizes = lookup
    allowed = {w for w in sizes if eligible(target, w)}
    stop = (172 if target[0] == "B" else 232)*16000
    boxes = list(envelopes(t, u, stop))
    offers, donors = defaultdict(list), defaultdict(list)
    if not boxes:
        return offers, donors
    points = [z[2] for z in boxes]
    for (f, middle, _, lower, upper), ids in zip(boxes, tree.query_ball_point(
            points, LIMIT, p=np.inf), strict=True):
        for j in ids:
            w = src[j]
            if w not in allowed or any(x < lo or x > hi for x, lo, hi in zip(xyz[j], lower, upper)):
                continue
            seq = pool[j]
            if abs(seq[1]-f[1]) <= 32000:
                offers[w].append((seq, f, middle))
            if middle == 0 and VIEWS[w]["date"] != VIEWS[target]["date"]:
                donors[f, VIEWS[w]["device"]].append((w, seq))
    return offers, donors


def unique(group):
    by_m = Counter(seq[2] for seq, f, m in group)
    by_ab = Counter(f[1:3] for seq, f, m in group)
    return sorted((seq, f, m) for seq, f, m in group
                  if by_m[seq[2]] == by_ab[f[1:3]] == 1)


def screen(seq, f):
    P, A, _, B, N = seq
    p, a, b, n = f
    error = max(abs((k-p)*(N-P) - (K-P)*(n-p)) for k, K in ((a, A), (b, B)))
    drift = error <= 16*(N-P)
    flat = max(abs((j-a)-(J-A)) for j, J in zip((p, b, n), (P, B, N))) <= 16
    return int(drift), int(flat)


def predict(seq, f):
    _, A, M, B, _ = seq
    p, a, b, n = f
    q = a + Fraction((b-a)*(M-A), B-A)
    h = Fraction(a+b, 2)
    return dict(q=round(q), half=round(h), linear=round(h+Fraction(a-p-n+b, 6)),
                mirror=round(2*h-q), early=round(q-1920), late=round(q+1920))


def alternatives(f, replacements):
    from statistics import median
    p, a, b, n = f

    def distance(item):
        w, (P, A, _, B, N) = item
        return abs((p-a)-(P-A))+abs((b-a)-(B-A))+abs((n-a)-(N-A)), w, A

    w, seq = min(replacements, key=distance)
    centers = [a+Fraction((b-a)*(M-A), B-A) for _, (_, A, M, B, _) in replacements]
    return w, seq, predict(seq, f)["q"], round(median(centers))
