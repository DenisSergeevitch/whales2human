"""Exact integration over relative phase. Sampling probabilities are for the controls only."""

import itertools
import sys
from collections import Counter
from math import lcm, prod
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import S, date, prepare, read, selected, windows


def score(stream):
    # Input uses doubled nanoseconds, so interval midpoints are exact.
    # Keys are onset and role only.
    i = 0
    prev = None
    best = after = n = h = 0
    leads = []
    totalpairs = 0
    while i < len(stream) - 1:
        t, r = stream[i]
        u, q = stream[i + 1]
        if r == q or not 0 < u - t <= 3 * S:
            i += 1
            continue
        if (
            prev is None
            or prev[0] + 2 != i
            or not (S < t - prev[1] and u - prev[1] <= 16 * S)
        ):
            leads = []
            run = 0
        if leads and leads[-1] != r:
            run = 0
        run += 1
        best = max(best, run)
        if run < len(leads) + 1:
            after = max(after, run)
        leads.append(r)
        totalpairs += 1
        if len(leads) >= 4 and leads[-4] != leads[-3]:
            n += 1
            h += int(leads[-3] == leads[-2] == leads[-1])
        prev = i, u
        i += 2
    return n, h, best, after, totalpairs


def integrate(v, moving, mode, scorer=score):
    fixed = [(2 * x.t, x.who) for x in v if x.who != moving]
    mobile = [(2 * x.t, x.who) for x in v if x.who == moving]
    period = (
        v[-1].t - v[0].t + round(median(y.t - x.t for x, y in itertools.pairwise(v)))
    )
    start = v[0].t
    lo, hi = (0, period) if mode == "circle" else (-2 * S, 2 * S)
    cuts = {lo, hi}
    for t, _ in mobile:
        m = t // 2
        if mode == "circle":
            cuts.add((start - m) % period)
        for u, _ in fixed:
            g = u // 2
            for k in [0, S // 2, -S // 2, 3 * S // 2, -3 * S // 2, 8 * S, -8 * S]:
                w = g + k
                if mode == "circle":
                    if start <= w < start + period:
                        cuts.add((w - m) % period)
                elif lo < w - m < hi:
                    cuts.add(w - m)
    cuts = sorted(cuts)
    dist = Counter()
    for a, b in itertools.pairwise(cuts):
        delta = a + b
        if mode == "circle":
            y = [
                (2 * start + (t + delta - 2 * start) % (2 * period), r)
                for t, r in mobile
            ]
        else:
            y = [(t + delta, r) for t, r in mobile]
        dist[scorer(sorted(fixed + y))] += b - a
    assert sum(dist.values()) == hi - lo
    return dist


def compare(parts, mode, move):
    byday = Counter()
    total_h = total_n = longest = 0
    coverage = []
    matched = []
    raw = []
    for k, v in parts.items():
        rec = k[0]
        observed = score([(2 * x.t, x.who) for x in v])
        n, h, best, after, num = observed
        ws = windows({k: v}, len(v))
        assert (
            sum(w.switch and len(w.calls) >= 8 for w in ws),
            sum(w.switch and w.held() for w in ws),
        ) == (n, h)
        check = max(
            [0]
            + [
                next(
                    (j for j, s in enumerate(w.order[1:]) if s != "B"), len(w.order) - 1
                )
                for w in ws
                if w.switch
            ]
        )
        assert check == after
        if move == 0 and mode == "circle":
            print(
                "record",
                rec,
                "calls",
                len(v),
                "pairs",
                num,
                "complete",
                n,
                "held",
                h,
                "any",
                best,
                "after switch",
                after,
            )
        who = sorted({x.who for x in v})[move]
        d = integrate(v, who, mode)
        z = sum(d.values())
        c = Counter()
        for (a, b, _, _, _), p in d.items():
            if a == n:
                c[b] += p
        assert c[h] > 0
        if n:
            byday[date(rec)] += n
        total_h += h
        total_n += n
        longest = max(longest, after)
        coverage.append(sum(c.values()) / z)
        matched.append((date(rec), n, c, h))
        raw.append((rec, d, z, observed))
    print(
        "control",
        mode,
        move,
        "blocks",
        len(parts),
        "base",
        total_h,
        total_n,
        "longest",
        longest,
        dict(sorted(byday.items())),
    )
    print(
        "match mass",
        format(prod(coverage), ".8g"),
        "informative",
        sum(n > 0 for _, n, _, _ in matched),
        "variable",
        sum(len(c) > 1 for _, _, c, _ in matched),
    )
    for typical in (False, True):
        dp = Counter({0: 1.0})
        obs = 0
        scale = lcm(*byday.values()) if typical else 1
        for day, n, c, h in matched:
            if not n:
                continue
            w = scale // byday[day] if typical else 1
            mass = sum(c.values())
            nxt = Counter()
            for key, p in dp.items():
                for hits, a in c.items():
                    nxt[key + hits * w] += p * a / mass
            dp = nxt
            obs += h * w
        assert abs(sum(dp.values()) - 1) < 1e-8
        div = scale * len(byday) if typical else total_n
        print(
            "date-equal" if typical else "pooled",
            "observed",
            round(obs / div, 6),
            "mean",
            round(sum(k * p for k, p in dp.items()) / div, 6),
            "upper",
            round(sum(p for k, p in dp.items() if k >= obs), 6),
            "tie",
            round(dp[obs], 6),
        )
    for target in sorted({7, longest}):
        print("length >=", target)
        for index in (2, 3):
            pp = []
            for rec, d, z, (n, h, best, after, num) in raw:
                a = sum(p for k, p in d.items() if k[index] >= target)
                pp.append(a / z)
                if rec == "sw091b002_13142":
                    enough = sum(p for k, p in d.items() if k[4] >= num)
                    also = sum(
                        p for k, p in d.items() if k[4] >= num and k[index] >= target
                    )
                    print(
                        "April",
                        "max run" if index == 2 else "after switch",
                        "unconstrained",
                        round(a / z, 6),
                        "pair-count support",
                        round(enough / z, 6),
                        "given at least original pair count",
                        round(also / enough, 6),
                    )
            print(
                "somewhere",
                "max run" if index == 2 else "after switch",
                round(1 - prod(1 - p for p in pp), 6),
            )


def fixed(raw):
    for rec, i in [("sw091b002_13142", 2754), ("sw091a003_15145", 2684)]:
        v = [c for c in raw[rec] if c.row >= i]
        # Advance B by delta. All original pairs still have to be <=1.5 s apart.
        a, b = ([c for c in v if c.who == w] for w in (v[0].who, v[1].who))
        gaps = [y.t - x.t for x, y in zip(a, b)]
        lo, hi = max(gaps) - 3 * S // 2, min(gaps) + 3 * S // 2
        # Check interpair timing throughout this interval. No selection on leader identity.
        assert all(
            min(a[j + 1].t, b[j + 1].t - shift) - max(a[j].t, b[j].t - shift) > S // 2
            and max(a[j + 1].t, b[j + 1].t - shift) - min(a[j].t, b[j].t - shift)
            <= 8 * S
            for j in range(7)
            for shift in (lo, hi)
        )
        held = max(0, min(hi, gaps[0]) - max(lo, max(gaps[1:])))
        switched = max(0, min(hi, gaps[0]) - max(lo, gaps[1]))
        print(
            "fixed 16",
            rec,
            "interval ms",
            lo / 1e6,
            hi / 1e6,
            "run/mass",
            held / (hi - lo),
            "change/mass",
            switched / (hi - lo),
            "run given first change",
            held / switched,
        )


def main(root):
    raw = read(root, "S19A")
    seq, _ = prepare(raw, selected(raw))
    # At least 4 starts per role needed for the shortest endpoint.
    parts = {
        k: v
        for k, v in seq.items()
        if k[1] == 2
        and len(v) == len(raw[k[0]])
        and min(Counter(x.who for x in v).values()) >= 4
    }
    for mode, moves in [("circle", [0, 1]), ("rigid", [0])]:
        for m in moves:
            compare(parts, mode, m)
    fixed(raw)


if __name__ == "__main__":
    main(sys.argv[1])
