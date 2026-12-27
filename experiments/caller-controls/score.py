"""T-3359. Compare a double listing with continuing trains on A, same deployment."""

import csv
import sys
import warnings
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from math import log
from pathlib import Path
from statistics import mean, median

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / n) for n in ("shared-effort", "click-imprint")]
import run as parent  # T-2612
from intervals import audit_columns  # T-2648, primitive OSF vectors only

if not __debug__:
    raise RuntimeError("Run with assertions on")


class Intervals:
    """Union of marked half-open intervals, with cumulative seconds at each end."""

    def __init__(self, starts, ends):
        self.lo, self.hi = [], []
        for a, b in sorted(zip(starts, ends)):
            if self.hi and a <= self.hi[-1]:
                self.hi[-1] = max(b, self.hi[-1])
            else:
                self.lo.append(a)
                self.hi.append(b)
        self.total = np.cumsum([0.0] + [b - a for a, b in zip(self.lo, self.hi)])

    def contains(self, t):
        return bisect_right(self.lo, t) > bisect_right(self.hi, t)

    def before(self, t):
        j = bisect_right(self.lo, t)
        return self.total[j] - (max(0.0, self.hi[j - 1] - t) if j else 0.0)

    def prefix(self, k):
        n = bisect_left(self.lo, k)
        return Intervals(self.lo[:n] + [k], [min(k, v) for v in self.hi[:n]] + [k + 1])


def annotations(path):
    ids, start, _, dur, label, _ = audit_columns(path)
    out = []
    for s in range(2):
        tag = (ids == 29 + s) & (label == b"RC")
        use = tag & (dur > 0) & np.isfinite(start + dur)
        t = start[use] + 4230 * s + parent.ORIGIN
        out.append(Intervals(t.tolist(), (t + dur[use]).tolist()))
        print("RC", "ab"[s], "total, valid, merged", tag.sum(), use.sum(), len(out[-1].lo))
    return out


def real_cases(clicks, minutes):
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        x, y, series = parent.read(clicks, minutes)
    print("marks a,b", len(x), len(y), "minutes", *(len(v[0]) for v in series))
    for offset in (-120, -60, 60, 120, 0):
        three, pairs = parent.templates(x, y + offset)
        groups = parent.groups(x, y + offset, pairs)
        print("b shift, 3 gaps, 4 gaps, groups", offset, three, len(pairs), len(groups))
    cases, gates = parent.select(series, x, y, pairs, groups)
    print("real", dict(Counter(gates.values())), "paired marks", sum(map(len, groups)))
    with (ROOT / "shared-effort" / "cases.csv").open() as f:
        old = [(int(r["run"]), r["A"], int(r["B_row"]), int(r["block"])) for r in csv.DictReader(f)]
    block = 1 + np.cumsum(np.r_[False, np.diff([c["issue"] for c in cases]) > 600])
    assert len(groups) == 50 and len(cases) == 26
    assert old == [(c["run"], "ab"[c["sender"]], c["row"], b) for c, b in zip(cases, block)]
    mid = (x[groups[0][0][0]] + x[groups[-1][0][0]]) / 2
    corners = [(-1, -50), (-1, 50), (1, -50), (1, 50)]
    order = []
    for c, b in zip(cases, block):
        seq = groups[c["run"] - 1][:12]
        c.update(block=b, start=seq[0], last=seq[-1])
        # Rebuild on strictly earlier marks. A mark inserted at issue is excluded.
        end = c["issue"] - parent.ORIGIN
        prefix = [np.r_[t[t < end], end, end + 1] for t in (x, y)]
        xx, yy = [t[t < end] for t in prefix]
        past = [(i, j) for i, j in pairs if i + 4 < len(xx) and j + 4 < len(yy)]
        assert any(g[:12] == seq for g in parent.groups(xx, yy, past))
        assert parent.source(xx, yy, seq[0]) == c["sender"]
        order.append(
            [
                all(
                    (1 - 2 * c["sender"]) * (y[j] - x[i] + o + r * 1e-6 * (x[i] - mid)) > 0
                    for i, j in seq
                )
                for o, r in [(0, 0), *corners]
            ]
        )
    print(
        "A first all 12 nominal then corners --,-+,+-,++",
        *np.sum(order, axis=0),
        "all corners",
        sum(map(all, order)),
    )
    marks = [(t + parent.ORIGIN).tolist() for t in (x, y)]
    veto = [sorted({ts[p[s] + i] for p in pairs for i in range(5)}) for s, ts in enumerate(marks)]
    return cases, marks, [[a.tolist() for a in v] for v in series], veto


@dataclass(frozen=True)
class History:
    t: float
    p: float
    g: float
    h: int
    k: int
    lag: float
    z: float
    v: float
    x: float
    f: float
    trend: float
    base: bool
    rc: float
    on_b: bool
    on_a: bool


def history(A, B, ra, rb, t, p, g, third_a, third_b, wait, shift):
    """Read movement at the last complete reference minute h and labels through issue k."""
    ta, za, _, ma, _, _ = A
    tb, zb, f, mb, _, _ = B
    h = bisect_left(tb, t - 3) - 2
    k = bisect_left(tb, t + wait)
    if h < 1 or k == len(tb) or max(third_a, third_b) >= tb[k]:
        return None
    i = bisect_right(ta, tb[h]) - 1
    if i < 0 or tb[h] - ta[i] >= 60:
        return None
    return History(
        t,
        p,
        g,
        h,
        k,
        tb[k] - t,
        zb[h],
        zb[h] - zb[h - 1],
        za[i],
        f[h],
        f[h] - f[h - 1],
        mb[h] and mb[h - 1] and ma[i],
        rb.before(t - 3 - shift) - rb.before(t - 63 - shift),
        rb.contains(third_b - shift),
        ra.contains(third_a - shift),
    )


def verify_prefix(args, original):
    A, B, ra, rb, *rest = args
    cutoff = B[0][original.k]
    # Shifted RC queries index the original intervals at t minus shift.
    edge = cutoff - rest[-1]

    def change(v):
        n = bisect_left(v[0], cutoff)
        return [v[0], *[x[:n] + [-9999] * (len(x) - n) for x in v[1:]]]

    assert history(change(A), change(B), ra.prefix(edge), rb.prefix(edge), *rest) == original


def anchors(a):
    for i in range(1, len(a) - 11):
        steps = [a[j + 1] - a[j] for j in range(i, i + 4)]
        p = median(steps[:3])
        if min(steps) > 0.198 and abs(log((a[i] - a[i - 1]) / p)) < 0.1:
            yield a[i], i, p


def cost(r, c):
    return (
        abs(r.z - c.z) / 100
        + abs(r.v - c.v) / 20
        + abs(r.x - c.x) / 200
        + abs(r.f - c.f) / 2
        + abs(r.trend - c.trend) / 2
        + abs(log(r.p) - log(c.p)) / 0.2
        + abs(r.lag - c.lag) / 30
        + abs(r.g - c.g),
        abs(r.t - c.t),
        c.t,
    )


def match(c, marks, series, rc, veto, starts, lag_shift=0, rc_shift=0):
    """Translate eligible A marks onto B's clock. B marks need not continue."""
    s = c["sender"]
    a, b = marks[s], marks[1 - s]
    A, B = series[s], series[1 - s]
    ra, rb = rc[s], rc[1 - s]
    blocked = veto[1 - s]
    ia, ib = c["start"][s], c["start"][1 - s]
    t = b[ib]
    L = t - a[ia] + lag_shift
    p = median([b[j + 1] - b[j] for j in range(ib, ib + 3)])
    wait = max(ts[j] for ts, j in zip(marks, c["last"])) + 10 - t
    args = A, B, ra, rb, t, p, log((t - b[ib - 1]) / p), a[ia + 2], b[ib + 2], wait, rc_shift
    r = history(*args)
    assert r.k == c["k"]
    verify_prefix(args, r)
    seq = starts[s]
    lo = bisect_left(seq, (t - L - 3600,))
    hi = bisect_right(seq, (t - L + 3600, len(a)))
    funnel = Counter(anchors=hi - lo)
    pool = []
    for u, i, pace in seq[lo:hi]:
        v = u + L
        j = bisect_left(b, v)
        if j == 0:
            continue
        g = log((v - b[j - 1]) / pace)
        if abs(g) <= 0.2 or g * r.g <= 0:
            continue
        funnel["break"] += 1
        if bisect_left(blocked, v - 120) < bisect_right(blocked, v + 120):
            continue
        funnel["unblocked"] += 1
        params = A, B, ra, rb, v, pace, g, a[i + 2], a[i + 2] + L, wait, rc_shift
        q = history(*params)
        if not q or a[i + 11] >= B[0][q.k]:
            continue
        funnel["coverage"] += 1
        if r.base != q.base or np.sign(r.v) != np.sign(q.v):
            continue
        funnel["state"] += 1
        if q.on_b != r.on_b or abs(q.rc - r.rc) > 15:
            continue
        pool.append((i, q, params))
    close = [
        v
        for v in pool
        if v[1].k - v[1].h == r.k - r.h and abs(r.z - v[1].z) <= 100 and abs(r.v - v[1].v) <= 20
    ]
    for name, options in [("primary", close), ("search", pool)]:
        if options:
            i, q, params = min(options, key=lambda v: cost(r, v[1]))
            verify_prefix(params, q)
        else:
            i, q = None, None
        yield name, r, i, q, [(v.h, v.k) for _, v, _ in options], funnel


def outcome(B, r):
    f = B[2]
    error = abs(f[r.k] - r.f)
    lower = abs(f[r.k] - max(0, r.f - 1))
    return {
        "D": f[r.k] - r.f,
        "P": r.trend,
        "error": error,
        "lower": lower,
        "gain": error - lower,
        "early": f[r.k - 1] - r.f,
        "last": f[r.k] - f[r.k - 1],
    }


def detail(label, c, B, r, i, q, rows):
    ids, f = B[4], B[2]
    row = dict(
        mode=label,
        run=c["run"],
        A="ab"[c["sender"]],
        block=c["block"],
        first=c["first"],
        h=ids[r.h],
        k=ids[r.k],
        starts=len(rows),
        pairs=len(set(rows)),
        targets=len({k for h, k in rows}),
        **outcome(B, r),
    )
    if q is not None:
        contrasts = [row["D"] - (f[k] - f[h]) for h, k in set(rows)]
        row.update(
            rank=i + 1,
            control_h=ids[q.h],
            control_k=ids[q.k],
            low=min(contrasts),
            high=max(contrasts),
            active=int(r.on_a and q.on_a),
            submerged=int(not any(any(B[5][z.h - 1 : z.k + 1]) for z in (r, q))),
        )
        row.update(
            {"d" + k: round(getattr(r, k) - getattr(q, k), 6) for k in ("z", "v", "x", "f", "rc", "lag")}
        )
        row.update({"c" + k: v for k, v in outcome(B, q).items()})
    return row


def summary(label, table, full=False):
    rows = [r for r in table if "rank" in r]
    if not rows:
        print(label, "no matches")
        return

    def avg(key):
        return mean(r[key] for r in rows)

    def delta(r):
        return r["D"] - r["cD"]

    def sign(d):
        return int(d > 0) - int(d < 0)

    blocks = {r["block"] for r in rows}
    removed = [mean(delta(r) for r in rows if r["block"] != b) for b in blocks if len(blocks) > 1]
    d = avg("D") - avg("cD")
    print(
        label,
        "n, D, control, diff, adjusted, gains",
        len(rows),
        " ".join(
            f"{v:.4f}"
            for v in [avg("D"), avg("cD"), d, d - avg("P") + avg("cP"), avg("gain"), avg("cgain")]
        ),
    )
    if not full:
        return
    print(
        " starts, row pairs by case, distinct targets, blocks",
        sum(r["starts"] for r in rows),
        sum(r["pairs"] for r in rows),
        len({r["control_k"] for r in rows}),
        len(blocks),
    )
    print(" unmatched", *[r["run"] for r in table if "rank" not in r])
    print(
        " real/control falls,ties,rises and contrast signs",
        *[
            [sum(sign(v) == s for v in values) for s in (-1, 0, 1)]
            for values in [[r["D"] for r in rows], [r["cD"] for r in rows], list(map(delta, rows))]
        ],
    )
    print(
        " MAE real, lower, control, lower",
        *(round(avg(k), 4) for k in ("error", "lower", "cerror", "clower")),
    )
    print(
        " lead P, early, last contrasts",
        *(round(avg(k) - avg("c" + k), 4) for k in ("P", "early", "last")),
    )
    print(
        " choice bounds",
        round(avg("low"), 4),
        round(avg("high"), 4),
        "block omission",
        (round(min(removed), 4), round(max(removed), 4)) if removed else "NA",
    )
    print(
        " median absolute mismatch z v x f P RC lag",
        *(round(median(abs(r[k]) for r in rows), 3) for k in ("dz", "dv", "dx", "df")),
        round(median(abs(r["P"] - r["cP"]) for r in rows), 3),
        *(round(median(abs(r[k]) for r in rows), 3) for k in ("drc", "dlag")),
    )
    for k in ("a", "b", "first", "active", "submerged"):
        summary(" " + k, [r for r in rows if (r["A"] == k if k in ("a", "b") else r[k])])


def main(clicks, minutes, archive, output):
    cases, marks, series, veto = real_cases(clicks, minutes)
    rc = annotations(archive)
    starts = [list(anchors(a)) for a in marks]
    tables = {}
    totals = Counter()
    for label, lag, shift in [
        ("primary", 0, 0),
        ("L-", -1, 0),
        ("L+", 1, 0),
        ("RC-", 0, -1),
        ("RC+", 0, 1),
    ]:
        for c in cases:
            for mode, r, i, q, rows, funnel in match(c, marks, series, rc, veto, starts, lag, shift):
                if mode == "search" and label != "primary":
                    continue
                key = "search" if mode == "search" else label
                if key == "primary":
                    totals.update(funnel)
                    totals["B marked"] += r.on_b
                    totals["A marked"] += r.on_a
                tables.setdefault(key, []).append(detail(key, c, series[1 - c["sender"]], r, i, q, rows))
    print("funnel", dict(totals))
    original = tables["primary"]
    print("all actual mean D", round(mean(r["D"] for r in original), 4))
    columns = ["run", "A", "block", "h", "k", "starts", "pairs", "control_h", "control_k"]
    columns += ["D", "cD", "P", "cP"]
    print("primary", *columns)
    for row in original:
        print(*(row.get(k, "-") for k in columns))
    for label, table in tables.items():
        summary(label, table, label in ("primary", "search"))
        if label not in ("primary", "search"):
            print(
                " changed A ranks, targets",
                *(
                    sum(r.get(k) != a.get(k) for r, a in zip(table, original))
                    for k in ("rank", "control_k")
                ),
            )
    records = [r for group in tables.values() for r in group]
    with open(output, "w", newline="", encoding="ascii") as f:
        w = csv.DictWriter(
            f, fieldnames=dict.fromkeys(k for r in records for k in r), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(records)


if __name__ == "__main__":
    main(*sys.argv[1:])
