"""Coverage, tempo, date sensitivity and circular-shift controls."""

import itertools
import sys
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import MS, S, prepare, read, selected, stats, windows


def shifted(v, who, dt, period=None):
    out = []
    for c in v:
        t = c.t
        if c.who == who:
            t += dt
            if period is not None:
                t = v[0].t + (t - v[0].t) % period
        out.append(c._replace(t=t))
    if len({x.t for x in out}) < len(out):
        return ()
    return tuple(sorted(out))


def totals(ws):
    return sum(x.held() for x in ws), len(ws)


def observed(seq):
    return [e for e in windows(seq, 4) if e.switch and len(e.calls) >= 8]


def shifts(seq):
    # Only intact two-role RECs. At least 8 calls and 4 of each are necessary.
    out = {}
    for k, v in seq.items():
        c = Counter(a.who for a in v)
        if len(c) == 2 and min(c.values()) >= 4:
            p = (
                v[-1].t
                - v[0].t
                + round(median(b.t - a.t for a, b in itertools.pairwise(v)))
            )
            out[k] = (max(c), p)
    actual = observed(seq)
    assert totals(actual) == totals(observed({k: seq[k] for k in out}))
    ds = {e.day for e in actual}
    print(
        "NULL blocks",
        len(seq),
        "capable",
        len(out),
        "actual",
        totals(actual),
        "dates",
        sorted(ds),
    )

    def metrics(ev):
        d = defaultdict(list)
        for e in ev:
            d[e.day].append(e.held())
        return (
            sum(e.held() for e in ev) / len(ev),
            mean(mean(s) for s in d.values()),
            mean(mean(d[t]) for t in sorted(ds)) if ds and ds <= d.keys() else None,
        )

    obs = metrics(actual)
    rng = Random(51220)
    numbers = []
    dist = [[], [], []]
    for _ in range(4999):
        alt = {
            k: shifted(seq[k], who, rng.randrange(p), p) for k, (who, p) in out.items()
        }
        ev = observed(alt)
        numbers.append(len(ev))
        if ev:
            for b, val in zip(dist, metrics(ev)):
                if val is not None:
                    b.append(val)
    print(
        "windows p2.5 median p97.5, n>=observed",
        summary(numbers),
        sum(z >= len(actual) for z in numbers),
    )
    for key, o, s in zip(
        ["pooled", "day-equal, present dates", "same observed dates"], obs, dist
    ):
        n = sum(j >= o - 1e-12 for j in s)
        print(
            "rotation",
            key,
            "observed",
            round(o, 5),
            "n",
            len(s),
            "hits",
            n,
            "tail",
            round((n + 1) / (len(s) + 1), 5) if s else None,
            summary(s),
        )


def summary(values):
    a = sorted(values)
    return (
        [round(a[round(q * (len(a) - 1))], 5) for q in (0.025, 0.5, 0.975)]
        if a
        else None
    )


def baseline(seq, ev):
    for change in [True, False]:
        e = [w for w in ev if w.switch == change and len(w.calls) >= 8]
        print("PROJECTIONS changed", change, "observed", totals(e))
        c0 = Counter()
        c1 = Counter()
        c2 = Counter()
        faster = Counter()
        for w in e:
            _a, _b, c, d = w.calls[:4]
            leader, other = c.who, d.who
            x, y = [([a.t for a in w.calls[:8] if a.who == z]) for z in (leader, other)]
            assert len(x) == len(y) == 4
            ok = w.held()
            c0[(w.repeat(), ok)] += 1
            faster[(x[3] - x[1] < y[3] - y[1], ok)] += 1
            prev = [
                max((a.t for a in seq[w.key][: w.i] if a.who == z), default=-1000 * S)
                for z in (leader, other)
            ]
            tx, ty = x[0] - prev[0], y[0] - prev[1]
            if max(tx, ty) <= 16 * S:
                c1[(all(x[0] + j * tx < y[0] + j * ty for j in (2, 3)), ok)] += 1
                c2[(all(x[1] + j * tx < y[1] + j * ty for j in (1, 2)), ok)] += 1
        for k, z in [
            ("repeat AB-to-next", c0),
            ("repeat pre-AB from AB", c1),
            ("repeat pre-AB from pair 2", c2),
            ("faster after 2nd", faster),
        ]:
            print(
                k,
                "n",
                sum(z.values()),
                "correct",
                z[True, True] + z[False, False],
                "confusion",
                dict(z),
            )
    e = [w for w in ev if w.switch and len(w.calls) >= 8]
    for day in sorted({x.day for x in e}):
        print("leave out", day, totals([w for w in e if w.day != day]))
    print(
        "finish before next pair",
        totals(
            [
                w
                for w in e
                if all(
                    max(a.end, b.end) < c.t
                    for a, b, c in zip(
                        w.calls[::2][:3], w.calls[1::2][:3], w.calls[2::2][:3]
                    )
                )
            ]
        ),
    )
    print(
        "no overlapping series at all",
        totals(
            [
                w
                for w in e
                if all(a.end < b.t for a, b in zip(w.calls[:7], w.calls[1:8]))
            ]
        ),
    )
    print(
        "no within-pair near copies",
        totals(
            [
                w
                for w in e
                if all(
                    len(a.gaps) != len(b.gaps)
                    or max(abs(x - y) for x, y in zip(a.gaps, b.gaps)) > 2 * MS
                    for a, b in zip(w.calls[:8:2], w.calls[1:8:2])
                )
            ]
        ),
    )


def main(root):
    raw = read(root, "S19A")
    seq, _ = prepare(raw, selected(raw))
    ev = windows(seq)
    baseline(seq, ev)
    for dt in [-100, -50, -10, 0, 10, 50, 100]:
        # Move the smaller numerical role within each recording in lockstep.
        v = {k: shifted(a, min(x.who for x in a), dt * MS) for k, a in seq.items()}
        print(
            "offset ms",
            dt,
            "all",
            stats(windows(v)),
            "whole-REC 2 labels",
            stats(windows({k: a for k, a in v.items() if k[1] == 2})),
        )
    twos = {k: v for k, v in seq.items() if k[1] == 2 and len(v) == len(raw[k[0]])}
    shifts(twos)


if __name__ == "__main__":
    main(sys.argv[1])
