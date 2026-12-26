"""Inventory and exact impossibility checks in integer units of 10^-16 s."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, groupby, product

import numpy as np

from cohort import UNIT as S

R = 15*S//100
H = S//2
LIMIT = 2048


def pair_check(calls, links):
    """Separate endpoint-jump check of all pair exclusions in #3381."""
    from identity import reason

    def direct(a, b, d):
        return S <= b-a <= 3*S and abs(a+b-2*d) <= 2*R

    def prove(i, j, label):
        c, e = calls[i], calls[j]
        x, y = sorted((c.d, e.d))
        p, q = c.p, e.p
        if label == "shared":
            return y-x <= 2*R
        if label == "pace":
            return any(abs(d-v) <= R for d in (x, y) for v in (p, q))
        if label == "onset":
            return x <= R
        if label.startswith("chain-"):
            m = int(label[-1])
            length = max(H, m*(x-R))
            t = max(H, y-R-length)
            assert abs(t+length-y) <= R and H <= length <= 3*H
            dif = Counter({t: -1, t+2*length: 1})
            for k in range(m):
                u = t + 2*k*length//m
                v = u + 2*length//m
                assert direct(-u, v, x) and H <= u <= 3*H
                dif[-u] += 1
                dif[v] -= 1
                dif[-u] -= 1
                dif[u] += 1
            return not any(dif.values())
        if label == "single-pace":
            # Search a grid instead of the parent calculation of feasible endpoints.
            return any(direct(a, b, x) and direct(a, v+S, y) and direct(v-S, b, y)
                       for a in range(-S//5, S//5+1, S//20)
                       for b in range(2*S, 9*S//4+1, S//20) for v in (p, q))
        if label == "two-paces":
            return any(direct(p-S, q+S, d) and direct(q-S, p+S, d) for d in (x, y))
        return False

    labels, skip = Counter(), []
    for i, j in links:
        label = reason(calls[i], calls[j])
        labels[label] += 1
        if label == "unresolved":
            skip.append((calls[i].line, calls[j].line))
        else:
            assert prove(i, j, label)
    assert skip == [(444, 644)] and sum(labels.values()) == 14593
    print("Rechecked pair witnesses", sorted(labels.items()))
    return set(skip[0])


def key(calls, row):
    return tuple(calls[i].line for i in row)


def single(d, p):
    return (d <= R) | (abs(d-p) <= R) | ((p <= S) & (abs(2*d-p) <= 2*R))


def shared(d, p):
    found = np.zeros(len(d), bool)
    for x in (np.zeros(len(d), dtype=np.int64), *p.T, *(d-R).T, *(d+R).T):
        applies = abs(d-x[:, None]) <= R
        null = (p == x[:, None]) | (x[:, None] == 0)
        found |= applies.any(1) & (applies | null).all(1)
    return found


def nested(d):
    found = np.zeros(len(d), bool)
    for types in product(range(3), repeat=3):
        length = np.full(len(d), H, np.int64)
        for m, x in zip(types, d.T):
            if m:
                length = np.maximum(length, m*(x-R))
        t = np.full(len(d), H, np.int64)
        for m, x in zip(types, d.T):
            if not m:
                t = np.maximum(t, x-R-length)
        ok = length <= 3*H
        for m, x in zip(types, d.T):
            if m:
                ok &= (abs(length-m*x) <= m*R) & (m*t+(2*m-1)*length <= 3*m*H)
            else:
                ok &= abs(t+length-x) <= R
        # Explicitly cancel nested intervals for every witnessed block.
        left, half = t[ok], length[ok]
        for m, x in zip(types, d[ok].T):
            if m:
                start = left
                for _ in range(m):
                    end = start + 2*half//m
                    # [-start,end] minus [-start,start] leaves [start,end].
                    assert np.all((2*start >= S) & (2*start <= 3*S))
                    assert np.all((end+start >= S) & (end+start <= 3*S))
                    assert np.all(abs(end-start-2*x) <= 2*R)
                    start = end
                assert np.all(start == left+2*half)
        found |= ok
    return found


def inventory(calls, links, complete=False):
    skip = pair_check(calls, links)
    days = sorted({c.date for c in calls})
    tally = {d: Counter() for d in days}
    bins = {d: [] for d in days}

    def group(i):
        return calls[i].tag, calls[i].n

    assert len(days) == 14
    adjacent = np.zeros((len(calls), len(calls)), dtype=bool)
    for i, j in links:
        assert group(i) == group(j) and calls[j].s - calls[i].s >= 10
        adjacent[i, j] = True
    durations = np.array([c.d for c in calls])
    pace = np.array([c.p for c in calls])
    for _, idx in groupby(sorted(range(len(calls)), key=group), key=group):
        members = list(idx)
        day = calls[members[0]].date
        count = tally[day]
        rows = np.array(list(combinations(members, 3)), dtype=int).reshape(-1, 3)
        count["same"] += len(rows)
        if not len(rows):
            continue
        i, j, k = rows.T
        rows = rows[adjacent[i, j] & adjacent[j, k] & adjacent[i, k]]
        count["spaced"] += len(rows)
        rows = rows[np.isin(rows, [i for i in members if calls[i].line in skip]).sum(1) < 2]
        count["eligible"] += len(rows)
        for field, drop in (("single", lambda d, p: single(d, p).any(1)),
                            ("shared", shared), ("nested", lambda d, p: nested(d))):
            if not len(rows):
                break
            bad = drop(durations[rows], pace[rows])
            count[field] += int(sum(bad))
            rows = rows[~bad]
        bins[day].extend(tuple(map(int, row)) for row in rows)

    def rank(row):
        lines = key(calls, row)
        return sha256(",".join(map(str, lines)).encode("ascii")).digest(), lines

    total = sum(map(len, bins.values()))
    if total > LIMIT:
        lists = [sorted(bins[d], key=rank, reverse=True) for d in days]
        chosen = []
        while len(chosen) < LIMIT:
            for items in lists:
                if items and len(chosen) < LIMIT:
                    chosen.append(items.pop())
    else:
        chosen = [row for d in days for row in bins[d]]
    taken = Counter(calls[row[0]].date for row in chosen)
    print("Date: same tag/count, spaced, all pairs impossible, single/shared/nested losses,"
          " candidates, selected, untested")
    out = []
    for d in days:
        c = tally[d]
        assert c["eligible"]-c["single"]-c["shared"]-c["nested"] == len(bins[d])
        row = [c[x] for x in ("same", "spaced", "eligible", "single", "shared", "nested")]
        row += [len(bins[d]), taken[d], len(bins[d])-taken[d]]
        print(d, *row)
        out.append(row)
    print("Total", *np.sum(out, axis=0), flush=True)
    digest = sha256("".join("%d,%d,%d\n" % key(calls, r) for r in chosen).encode()).hexdigest()
    print("Chosen lines digest", digest)
    assert digest == "bad7e33110d9de0f10c580436e84d52ab65849632fa690e2111031b3b4a128ba"
    if complete:
        # Continue exactly the same date cycle. Only one date has rows left.
        assert list(np.sum(out, axis=0)) == [
            444784, 426567, 426564, 256260, 107695, 57550, 5059, 2048, 3011]
        rest = [row for items in lists for row in reversed(items)]
        assert len(rest) == 3011 and {calls[r[0]].date for r in rest} == {"15_061"}
        assert len(set(chosen+rest)) == 5059
        return chosen, rest
    return chosen


def wider_limit(calls):
    """After inventory, test entire tag/count classes without any spacing rule."""
    groups = sorted({c.group for c in calls})
    print("Post hoc, any number of calls. Group, survivors, singletons,"
          " common, nested, unresolved classes")
    open_groups = []
    for g in groups:
        left = [a for a in calls if a.group == g and not single(a.d, a.p)]
        def label(c):
            return c.tag, c.n
        totals = Counter()
        for tag, cohort in groupby(sorted(left, key=label), key=label):
            d = sorted(a.d for a in cohort)
            if len(d) == 1:
                totals["singleton"] += 1
            elif max(d)-min(d) <= 2*R:
                # A single width-two pulse, centered at max(d)-R relative to 3.
                assert all(abs(x-max(d)+R) <= R for x in d)
                totals["common"] += 1
            else:
                for k in range(1, len(d)):
                    length = max(H, d[k-1]-R)
                    t = max(H, d[-1]-R-length)
                    if t+length > 3*H:
                        continue
                    if (all(abs(x-length) <= R for x in d[:k]) and
                            all(abs(x-t-length) <= R for x in d[k:])):
                        # Short arms use [-t,t+2L] minus the onset [-t,t].
                        # Long arms use [t,t+2L] directly.
                        assert all(H <= r <= 3*H for r in (length, t, t+length))
                        assert all(abs(x-length) <= R for x in d[:k])
                        print("  nested", *tag, k, len(d)-k, "L and t (ticks)", length, t)
                        totals["nested"] += 1
                        break
                else:
                    totals["open"] += 1
        print(g, len(left), *(totals[x] for x in ("singleton", "common", "nested", "open")))
        if totals["open"]:
            open_groups.append(g)
    print("Possibly usable groups under same nuisance family", *open_groups)
