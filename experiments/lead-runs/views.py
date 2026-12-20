"""Match fingerprints before opening source labels. No absolute synchronization assumed."""

import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import MS, S, date, prepare, read, screen, selected, windows


def similar(a, b, limit=2 * MS):
    return (
        len(a.gaps) == len(b.gaps) >= 3
        and a.valid
        and b.valid
        and all(abs(x - y) <= limit for x, y in zip(a.gaps, b.gaps))
    )


def link_index(left, right, limit=2 * MS):
    lookup = defaultdict(list)
    for name, v in right.items():
        for i, b in enumerate(v):
            if len(b.gaps) >= 3 and b.valid:
                lookup[len(b.gaps)].append((name, i, b))
    fwd = defaultdict(list)
    rev = defaultdict(list)
    for name, v in left.items():
        for i, a in enumerate(v):
            for block, j, b in lookup[len(a.gaps)]:
                if similar(a, b, limit):
                    fwd[a].append((block, j, b))
                    rev[b].append((name, i, a))
    return fwd, rev


def associations(v, links, targets):
    """Every contiguous counterpart by bipartite matching, no pair order or offset used."""
    lists = [links[a] for a in v]
    if not all(lists):
        return
    sets = [{(q, i) for q, i, _ in z} for z in lists]
    # The leftmost other call has to have a mate somewhere in v.
    candidates = set().union(*sets)
    k = len(v)
    for q, j in sorted(candidates):
        if j + k > len(targets[q]):
            continue
        opts = [[i for b, i in z if b == q and j <= i < j + k] for z in sets]
        if not all(opts):
            continue
        order = sorted(range(k), key=lambda a: len(opts[a]))
        choices = [-1] * k

        def go(n, q=q, j=j, choices=choices, order=order, opts=opts):
            if n == k:
                yield q, j, tuple(choices), tuple(targets[q][i] for i in choices)
            else:
                u = order[n]
                for i in sorted(opts[u]):
                    if i not in choices:
                        choices[u] = i
                        yield from go(n + 1)
                        choices[u] = -1

        yield from go(0)


def unique(x, y, n1, n2, f, r, local=False, offset=None):
    def count(z, block, sign):
        return sum(
            1
            for b, _, t in z
            if (not local or b == block)
            and (
                offset is None
                or abs(sign * (t.t - (x if sign == 1 else y).t) - offset) <= 100 * MS
            )
        )

    return count(f[x], n2, 1) == count(r[y], n1, -1) == 1 and (
        offset is None or abs(y.t - x.t - offset) <= 100 * MS
    )


def anchors(v, f, r):
    dist = []
    for x, ls in f.items():
        if x in v or len(ls) != 1:
            continue
        y = ls[0][2]
        if len(r[y]) != 1:
            continue
        gap = min(abs(x.t - a.t) for a in (v[0], v[-1]))
        if gap <= 60 * S:
            dist.append((gap, y.t - x.t, x.row, y.row))
    return sorted(dist)


def partition(v, b):
    return len({a.who for a in b}) == 2 and all(
        (t.who == b[0].who) == (u.who == v[0].who) for u, t in zip(v, b)
    )


def test(raw):
    tags = selected(raw)
    blocks = defaultdict(dict)
    for k, v in raw.items():
        blocks[k[:6]][k] = v
    seq, _ = prepare(raw, tags)
    ev = windows(seq)
    altwindows = windows(prepare(raw, set(blocks) - tags)[0])
    good = {
        q: {tuple(y.row for y in w.calls[:q]) for w in altwindows if len(w.calls) >= q}
        for q in (6, 8, 10)
    }
    counts = defaultdict(Counter)
    trace = []
    for tag in sorted(tags):
        w0 = [w for w in ev if w.key[0][:6] == tag]
        for n in (6, 8, 10):
            for w in w0:
                if len(w.calls) >= n:
                    c = counts["observed", n, kind(w, n)]
                    c["all"] += 1
                    if all(len(x.gaps) >= 3 for x in w.calls[:n]):
                        c["long"] += 1
        for target in sorted(blocks.keys() - tags):
            right = blocks[target]
            relation = "same" if date(tag) == date(target) else "wrong"
            f, r = link_index(blocks[tag], right)
            for n in (6, 8, 10):
                for w in w0:
                    if len(w.calls) < n:
                        continue
                    v = w.calls[:n]
                    key = kind(w, n)
                    c = counts[relation, n, key]
                    c["comparisons"] += 1
                    if min(len(x.gaps) for x in v) < 3:
                        continue
                    c["long"] += 1
                    if not all(f[x] for x in v):
                        continue
                    c["each_has_candidate"] += 1
                    alts = list(associations(v, f, right))
                    if not alts:
                        continue
                    c["window"] += 1
                    c["assignments"] += len(alts)
                    c["unique_set"] += int(len({(q, j) for q, j, _, _ in alts}) == 1)
                    found = Counter()
                    for q, j, ix, b in alts:
                        d = [y.t - x.t for x, y in zip(v, b)]
                        spread = max(d) - min(d)
                        if spread > 20 * MS:
                            continue
                        found["spread"] += 1
                        inc = tuple(sorted(ix)) == ix
                        part = partition(v, b)
                        greedy = tuple(y.row for y in b) in good[n]
                        found["order"] += inc
                        found["part"] += part
                        found["greedy"] += greedy
                        if not (inc and part and greedy):
                            continue
                        found["pass_joint"] += 1
                        for lab, islocal in [("strict", True), ("global", False)]:
                            found[lab] += all(
                                unique(x, y, w.key[0], q, f, r, islocal)
                                for x, y in zip(v, b)
                            )
                        other = anchors(v, f, r)
                        off = None
                        if other:
                            off = other[0][1]
                            found["outside_anchor"] += 1
                            found["anchored"] += all(
                                unique(x, y, w.key[0], q, f, r, False, off)
                                for x, y in zip(v, b)
                            )
                        if key == "success":
                            trace.append(
                                (
                                    n,
                                    w.loc,
                                    q,
                                    b[0].row,
                                    "assignments",
                                    len(alts),
                                    "spread",
                                    round(spread / MS, 4),
                                    "anchors",
                                    len(other),
                                    [
                                        round(z / MS, 3)
                                        for z in [
                                            min(x[1] for x in other),
                                            off,
                                            max(x[1] for x in other),
                                        ]
                                    ]
                                    if other
                                    else None,
                                    "pulses",
                                    screen(v),
                                    screen(b),
                                )
                            )
                    for m, val in found.items():
                        c[m] += int(val > 0)
                    if found["spread"] > 1:
                        c["spread_collision"] += 1
    for k, c in sorted(counts.items()):
        print(*k, dict(c))
    for t in trace:
        print("positive", *t)


def kind(w, n):
    if not w.switch:
        return "stable_start"
    return "success" if w.held(n // 2) else "loss"


if __name__ == "__main__":
    test(read(sys.argv[1], "S19A"))
