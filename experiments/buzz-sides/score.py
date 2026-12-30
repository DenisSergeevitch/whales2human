"""Audit the fixed issues of #3696. Depth increases downwards."""
import sys
from bisect import bisect_right
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "buzz-priority"))
from score import SEC, TAGS, Track, errors, read, select


def sample(track, t, clean):
    if not clean:
        return track.depth(t)
    # A run can be recognized only from clicks already present at t.
    times = track.times
    i = bisect_right(times, t) - 1
    while i >= 0 and times[i] >= t - 10 * SEC:
        start = i
        while start and times[start] - times[start - 1] < SEC // 5:
            start -= 1
        if i - start < 5:
            return track.depths[i]
        i = start - 1
    return None


def forecast(d, track, clean=False):
    u = d.a.start - 1
    z, old, older, end, start = (
        sample(track, t, clean)
        for t in (d.t, d.t - 60 * SEC, d.t - 120 * SEC, u, u - 60 * SEC)
    )
    a, c = d.a.depth, d.c.depth
    low, high = sorted((a, c))
    if any(v is None or v < 200 for v in (z, old, older)):
        return "history"
    if not low < z < high:
        return "outside"
    if any(v is None or v < 200 for v in (start, end)):
        return "pre"
    if start == end:
        return "flat"

    def side(delta):
        return high if delta > 0 else low if delta < 0 else None

    own = d.history[1]
    h = z + (z - old) / 2
    if own is not None:
        h += max(-10, min(10, own - h)) / 2
    picks = dict(A=a, C=c, P=side(end - start), near=side(z - (low + high) / 2),
                 deep=high, now=side(z - old), H=side(h - z))
    return z, picks, low < start < high and low < end < high


def prefix_test(tracks, issues):
    for d in issues:
        subset = {k: tr.truncate(k, d.t) for k, tr in tracks.items()}
        expected = [x for x in issues if x.t <= d.t]
        assert select(subset)[0] == expected
        b = subset[d.b]
        inserted = Track(d.b, [*zip(b.times, b.depths), (d.t + 50 * SEC, 1)])
        changed = select({**subset, d.b: inserted})[0]
        assert [x for x in changed if x.t <= d.t] == expected
        for clean in (False, True):
            assert (forecast(d, tracks[d.b], clean) == forecast(d, b, clean)
                    == forecast(d, inserted, clean))


def audit(tracks, issues, clean=False, verbose=False):
    counts, wins, rows = Counter(), {}, {}
    for d in issues:
        tr = tracks[d.b]
        decision = forecast(d, tr, clean)
        y = sample(tr, d.t + 60 * SEC, clean)
        reason = decision if isinstance(decision, str) else "missing" if y is None else "score"
        counts[reason] += 1
        if y is None:
            counts["missing-any"] += 1
        elif not clean:
            _, _, pool, first, *_ = errors(d, d.history, y)
            if first < pool:
                wins[d.key] = reason
        if reason != "score":
            continue
        z, picks, inside = decision
        a, c = picks["A"], picks["C"]
        gains = {k: abs(z - x) - abs(y - x) for k, x in picks.items() if x is not None}
        name = {a: "A", c: "C", None: "-"}
        nearest = min("AC", key=lambda k: abs(y - picks[k]))
        if abs(y - a) == abs(y - c):
            nearest = "-"
        actual = "down" if y > z else "up" if y < z else "flat"
        labels = "".join(name[v] for v in picks.values())
        rows[d.key] = dict(gains=gains, order=d.order, inside=inside, conflict=a != picks["P"],
                           own=d.history[1] is not None, switch=picks["now"] != picks["P"],
                           hour=d.t // (3600 * SEC), signature=(labels, actual, nearest,
                           gains["A"] > 0, gains["C"] > 0))
        if verbose:
            print(d.key, d.order, "inside" if inside else "outside", labels, actual,
                  nearest, f'{gains["A"]:+.4f}', f'{gains["C"]:+.4f}')
    print("screens", dict(counts), "parent wins" if not clean else "", wins)
    return rows


def summary(label, rows):
    items = list(rows.values())
    parts = []
    for k in ("A", "C", "P", "near", "deep", "now", "H"):
        g = [r["gains"][k] for r in items if k in r["gains"]]
        if g:
            parts.append(f"{k} {sum(v > 0 for v in g)}/{len(g)} {mean(g):+.3f}")
    print(label, len(items), *parts)


def main(path):
    raw = read(path)
    for db, dc in [(0, 0), *product((-1, 1), repeat=2), (0, -20), (0, 20)]:
        tracks = {k: Track(k, raw[k], off) for k, off in
                  zip(TAGS, (0, 582550000 + db * SEC, 2363910000 + dc * SEC))}
        issues, counts = select(tracks)
        print("clock", db, dc, "issued", len(issues))
        if db or dc:
            rows = audit(tracks, issues)
            summary("stress", rows)
            print("lost", sorted(base.keys() - rows.keys()), "new", sorted(rows.keys() - base.keys()),
                  "changed", sorted(k for k in rows.keys() & base.keys()
                                    if rows[k]["signature"] != base[k]["signature"]))
            continue
        print("unique clicks, marks", [(k, len(v.times), len(v.marks)) for k, v in tracks.items()])
        print(dict(counts))
        prefix_test(tracks, issues)
        print("key order pre-bracket A/C/P/near/deep/now/H motion nearest closed-A closed-C")
        base = audit(tracks, issues, verbose=True)
        summary("base", base)
        for field in ("order", "own", "conflict", "inside", "switch", "hour"):
            for value in sorted({r[field] for r in base.values()}):
                omit = field == "hour"
                summary(("omit-" if omit else "") + f"{field}={value}",
                        {k: r for k, r in base.items() if (r[field] == value) != omit})
        for b in TAGS:
            summary(b, {k: r for k, r in base.items() if k[0] == b})
            summary("omit-" + b, {k: r for k, r in base.items() if k[0] != b})
        summary("clean", audit(tracks, issues, clean=True, verbose=True))


if __name__ == "__main__":
    main(sys.argv[1])
