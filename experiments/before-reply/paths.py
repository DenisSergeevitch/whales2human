"""Earlier direct and surface pairs. The target comparison uses a separate time window."""

import math
from collections import Counter
import numpy as np
from sectors import C5, circular

FS = 16000
COS = C5


def peaks(connection, data, stamp, rec):
    path = data / "raw" / "clicks" / (rec + ".parquet")
    found = connection.execute(
        """select second,x,y,up,bearing,height,echo from read_parquet(?)
         where recording=? and alike>.4 and loud>11.8 order by second""",
        [str(path), stamp],
    ).fetchall()
    a = np.asarray(found, float)
    length = np.linalg.norm(a[:, 1:4], axis=1)
    a[:, 1:4] /= length[:, None]
    a = a[np.abs(length - 1) < 0.12]
    assert (np.diff(a[:, 0]) > 0).all()
    return a


def all_pairs(x, h, relaxed=False):
    t = x[:, 0]
    out = []
    for i in range(len(t)):
        left, end = np.searchsorted(t, [t[i] + 0.01, t[i] + 1.2])
        for j in range(left, end):
            if circular(x[i, 4], x[j, 4]) > (6 if relaxed else 4):
                continue
            if x[j, 5] <= x[i, 5] or (not relaxed and x[j, 5] - x[i, 5] < 5):
                continue
            delay = 1500 * (t[j] - t[i])
            angle = math.radians(x[i, 5])
            den = 2 * delay + 4 * h * math.sin(angle)
            if den <= 0:
                continue
            b = (4 * h * h - delay * delay) / den
            dep = h - b * math.sin(angle)
            horizontal = b * math.cos(angle)
            if 0 < dep < 2000 and 0 < horizontal <= 10000:
                prediction = math.degrees(math.atan2(h + dep, horizontal))
                if abs(prediction - x[j, 5]) <= (5 if relaxed else 3):
                    out.append((i, j))
    return np.asarray(out, int).reshape(-1, 2)


def inverse(x, pairs, targets):
    joins = pairs[np.isin(pairs[:, 1], targets)]
    return len(joins), sum(support(x, pairs, i, j)[0] > 0 for i, j in joins)


def support(a, hits, i, j):
    t = a[:, 0]
    lose = np.abs(t[hits[:, 0]] - t[i]) <= 15
    p, q = hits[lose].T
    keep = (a[p, 1:4] @ a[i, 1:4] >= COS) & (a[q, 1:4] @ a[j, 1:4] >= COS)
    p, q = p[keep], q[keep]
    base = t[j] - t[i]
    dx = t[p] - t[i]
    scores = []
    fake = 0
    for slope in np.arange(-8, 9) * 0.00025:
        deviations = t[q] - t[p] - base - slope * dx
        for off in (0, 0.12):
            candidates = np.flatnonzero(abs(deviations - off) <= 0.0025)
            if not off and not np.any(p[candidates] == i):
                continue
            taken = set()
            other = set()
            values = []
            for k in candidates[np.argsort(abs(deviations[candidates] - off), kind="stable")]:
                if p[k] in taken or q[k] in other:
                    continue
                taken.add(p[k])
                other.add(q[k])
                values.append(dx[k])
            if off:
                fake = max(fake, len(values))
            elif (
                len(values) >= 8
                and sum(x < 0 for x in values) >= 3
                and sum(x > 0 for x in values) >= 3
            ):
                scores.append((len(values), -abs(slope), slope))
    return max(scores)[0] if scores else 0, fake


def anchors(z, center, g, height, before=1.0):
    # An explicit slice and copy is the information boundary.
    x = z[(z[:, 0] >= center - 30) & (z[:, 0] <= center - before), :6].copy()
    candidate = all_pairs(x, height, False)
    candidate = candidate[x[candidate[:, 0], 1:4] @ g >= C5]
    if len(candidate) < 8:
        return []
    supported = []
    for i, j in candidate:
        n, bad = support(x, candidate, i, j)
        if n >= 8 and bad < 8:
            supported.append((i, j, n, bad))
    # No detected pulse is allowed to count more than once, even across roles.
    counts = Counter(h for i, j, _, _ in supported for h in (i, j))
    answer = [
        (round(x[i, 0] * FS), round(x[j, 0] * FS), int(n), int(bad))
        for i, j, n, bad in supported
        if counts[i] == counts[j] == 1
    ]
    assert len({t for row in answer for t in row[:2]}) == 2 * len(answer)
    return sorted(answer)


def withheld_lag(x, i, j, pairs, hole):
    t = x[:, 0]
    p, q = pairs.T
    active = (
        (np.abs(t[p] - t[i]) <= 15)
        & (x[p, 1:4] @ x[i, 1:4] >= COS)
        & (x[q, 1:4] @ x[j, 1:4] >= COS)
    )
    for center in (t[i], t[j]):
        active &= (abs(t[p] - center) > hole) & (abs(t[q] - center) > hole)
    u, v = p[active], q[active]
    xx = t[u] - t[i]
    yy = t[v] - t[u]
    proposals = []
    for a in np.arange(-8, 9) * 0.00025:
        off = yy - a * xx
        for m in sorted(set(off)):
            center = m + 0.0025
            ids = np.flatnonzero((off >= m) & (off <= m + 0.005))
            seen = set()
            keep = []
            for k in ids[np.argsort(abs(off[ids] - center), kind="stable")]:
                if u[k] in seen or v[k] in seen:
                    continue
                seen.update([u[k], v[k]])
                keep.append(k)
            if len(keep) < 8:
                continue
            seq = xx[keep]
            if np.ptp(seq) < 8 or sum(seq < 0) < 3 or sum(seq > 0) < 3:
                continue
            design = np.column_stack((seq, np.ones(len(seq))))
            slope, b = np.linalg.lstsq(design, yy[keep], rcond=None)[0]
            err = float(np.max(np.abs(slope * seq + b - yy[keep])))
            proposals.append((len(keep), -err, -abs(a), float(b), float(slope)))
    if not proposals:
        return dict(hole=hole, n=0)
    n, err, _, b, s = max(proposals)
    alternate = max((c[0] for c in proposals if abs(c[3] - b) >= 0.012), default=0)
    return dict(
        hole=hole,
        n=n,
        spread_ms=-err * 1000,
        pred_ms=1000 * b,
        error_ms=1000 * (t[j] - t[i] - b),
        slope=s,
        other=alternate,
    )


def direct_test(x, i, height):
    """Comparison using the current surface echo. Never look for a later B if it fails."""
    if x[i, 6]:
        return None, "flag"
    possible = all_pairs(x, height)
    a, b = possible.T
    # Both endpoints must be in the open delay interval in this comparison.
    use = (x[a, 6] == 0) & (x[b, 0] - x[a, 0] > 0.01) & (x[b, 0] - x[a, 0] < 1.2)
    wide = possible[use]
    flagged = wide[x[wide[:, 1], 6] == 1]

    def candidates(pairs, h):
        return [
            (j, n, bad)
            for j in pairs[pairs[:, 0] == h, 1]
            for n, bad in [support(x, pairs, h, j)]
            if n
        ]

    left = candidates(flagged, i)
    if len(left) != 1:
        return None, "ambiguous" if left else "no pair"
    j, n, bad = left[0]
    right = candidates(wide, i)
    if len(right) != 1 or right[0][0] != j:
        return None, "unstable"
    if max(bad, right[0][2]) >= 8:
        return None, "decoy"
    if any(
        h != i and any(z[0] == j for z in candidates(wide, h)) for h in wide[wide[:, 1] == j, 0]
    ):
        return None, "shared"
    check = withheld_lag(x, i, j, wide, 1.0)
    if check["n"] < 8 or abs(check["error_ms"]) > 2.5 or check["other"] >= 8:
        return None, "held out"
    return int(j), "time"


def inverse_test(x, a, b, mark, views, geometry, height):
    """Can an earlier plausible arrival explain either of the two measured peaks?"""
    ai = np.flatnonzero((abs(x[:, 0] - a) <= 0.005) & (x[:, 1:4] @ mark >= C5))
    flag = int(any(x[ai, 6]))
    hits_a = hits_b = 0
    for relaxed in [False, True]:
        pairs = all_pairs(x, height, relaxed)
        hits_a = max(hits_a, inverse(x, pairs, ai)[1])
        hits_b = max(hits_b, inverse(x, pairs, [b])[1])
        for ray, tick, _ in views:
            az, alt = geometry.angles(ray)
            tag = tick / FS
            seq = x[abs(x[:, 0] - tag) > 0.005]
            where = np.searchsorted(seq[:, 0], tag)
            inserted = np.insert(seq, where, [tag, *ray, az, alt, 0.0], axis=0)
            hits_a = max(
                hits_a, inverse(inserted, all_pairs(inserted, height, relaxed), [where])[1]
            )
    return dict(A_listed=len(ai), A_flag=flag, A_inverse=hits_a, B_inverse=hits_b)
