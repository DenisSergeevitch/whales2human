"""Which of the already fitted predictions can one priority per B realize?"""
import csv
import hashlib
from collections import defaultdict
from functools import cache
from itertools import permutations
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).resolve().parents[1] / "norway-beat/pace-rows.csv"
DIGEST = "7bffbe46057e224145a7300aa1777419e76fe76b92bcf8f8eb1295f9471aab81"
FIELDS = "db_next db_prev b_pace da_prev a_pace".split()


def load():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == DIGEST
    files, groups = defaultdict(list), defaultdict(lambda: defaultdict(lambda: defaultdict(dict)))
    with SOURCE.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            day = r["encounter"]
            a, b, t = map(int, (r["track_a"], r["track_b"], r["bin"]))
            candidates = groups[day][b][t]
            x = list(map(float, (r[j] for j in FIELDS)))
            assert a != b and a not in candidates
            assert not candidates or files[day][next(iter(candidates.values()))][:3] == x[:3]
            candidates[a] = len(files[day])
            files[day].append(x)
    data = {day: np.array(files[day]) for day in sorted(files)}
    assert len(data) == 6 and sum(map(len, data.values())) == 4774
    assert all(np.isfinite(values).all() for values in data.values())
    return data, groups


def predict(train, test):
    x = np.vstack([v-v.mean(axis=0) for v in train])
    centre = np.vstack(train).mean(axis=0)
    for stop in [3, 5]:
        slopes, _, rank, _ = np.linalg.lstsq(x[:, 1:stop], x[:, 0], rcond=None)
        assert rank == stop - 1
        yield centre[0] + (test[:, 1:stop] - centre[1:stop]) @ slopes


def optimum(bins, sign):
    """Commit one companion at a time. Bins containing that companion are settled."""
    @cache
    def first(remaining):
        if not remaining:
            return 0.0, ()
        options = set().union(*(bins[t] for t in remaining))
        choices = []
        for a in options:
            settled = sum(sign*bins[t][a] for t in remaining if a in bins[t])
            later, order = first(tuple(t for t in remaining if a not in bins[t]))
            choices.append((settled + later, (a, *order)))
        return min(choices)

    value, order = first(tuple(bins))
    return sign*value, order


def certificate(bins, sign, value, order):
    """Independent check via exhaustive small orders or acyclic winner assignments."""
    assert abs(value - sum(row[next(a for a in order if a in row)] for row in bins.values())) < 1e-12
    players = set().union(*bins.values())
    if len(players) <= 4:
        best = min(sum(sign*row[next(a for a in p if a in row)] for row in bins.values())
                   for p in permutations(players))
        assert abs(sign*value-best) < 1e-12
        return
    # Enumerate a winner per bin. If a wins, a must precede all other candidates there.
    rows = []
    pooled = np.zeros(2)
    floor = 0.0
    for row in bins.values():
        minimum = min(sign*x for x in row.values())
        floor += minimum
        if len(row) > 1:
            rows.append(sorted((sign*x-minimum, a) for a, x in row.items()))
    rows.sort(key=lambda z: -z[1][0])
    bits = {a: 1 << i for i, a in enumerate(sorted(players))}

    def better(i, budget, after):
        if budget <= 0:
            return False
        if i == len(rows):
            return True
        mask = sum(bits[a] for _, a in rows[i])
        for cost, a in rows[i]:
            if cost >= budget:
                break
            below = mask ^ bits[a]
            for _, b in rows[i]:
                if b != a:
                    below |= after[b]
            if below & bits[a]:  # cycle
                continue
            nxt = {p: (v | below if p == a or v & bits[a] else v) for p, v in after.items()}
            if better(i+1, budget-cost, nxt):
                return True
        return False

    assert not better(0, sign*value - floor - 1e-12, dict.fromkeys(players, 0))


def score(day, tracks, x, own, plus):
    total = np.zeros(8)
    n = multiple = conflicts = 0
    examples = []
    for b in sorted(tracks):
        bins = {}
        for t, ids in sorted(tracks[b].items()):
            n += 1
            multiple += len(ids) > 1
            first = next(iter(ids.values()))
            y = x[first, 0]
            preds = plus[list(ids.values())]
            closest = min(ids, key=lambda a: (abs(x[ids[a], 4]-x[first, 2]), a))
            bins[t] = {a: (plus[j]-y)**2 for a, j in ids.items()}
            uniform, average = np.mean((preds-y)**2), (np.mean(preds)-y)**2
            assert abs(uniform-average-np.var(preds)) < 1e-12
            total[:4] += [(own[first]-y)**2, uniform, average, bins[t][closest]]
        for j, sign in enumerate([1, -1]):
            value, order = optimum(bins, sign)
            certificate(bins, sign, value, order)
            free = sum((max if j else min)(row.values()) for row in bins.values())
            total[4+2*j:6+2*j] += [value, free]
            if not j and value-free > 1e-12:
                conflicts += 1
                examples.append((value-free, day, b, order, bins))
    return total, [n, multiple, len(tracks), conflicts], examples


def show(label, total, counts):
    assert total[0] > 0
    print(label, *counts, f"{total[0]:.8f}", *(f"{100*(1-v/total[0]):+.6f}" for v in total[1:]))


def audit(data, groups, omit):
    days = [d for d in data if d != omit]
    results, nums, examples = [], [], []
    rows = []
    pooled = np.zeros(2)
    for d in days:
        x = data[d]
        own, plus = predict([data[k] for k in days if k != d], x)
        pooled += np.sum((np.vstack([own, plus])-x[:, 0])**2, axis=1)
        rows.append(1 - np.sum((x[:, 0]-plus)**2)/np.sum((x[:, 0]-own)**2))
        total, counts, misses = score(d, groups[d], x, own, plus)
        if not omit:
            show(d, total, counts)
        results.append(total)
        nums.append(counts)
        examples.extend(misses)
    weighted = np.average(rows, weights=[len(data[d]) for d in days])
    if not omit:
        assert abs(weighted+.00026) < .00002 and sum(v[0] for v in nums) == 2604
        print("pair-weighted replay (%)", f"{100*weighted:+.6f}")
        # After scoring: isolate the change in weighting from the change of ratio.
        print("pooled pair-row gain (%)", f"{100*(1-pooled[1]/pooled[0]):+.6f}")
    show("omit-"+omit if omit else "all", np.sum(results, 0), np.sum(nums, 0))
    if not omit and examples:
        diff, day, b, order, bins = sorted(examples, key=lambda r: (-r[0], r[1], r[2]))[0]
        print("largest penalty", f"{diff:.9f}", day, "B", b, "order", *order)
        print("bin / free / fixed / squared losses by candidate")
        for t, r in bins.items():
            print(t, min(r, key=r.get), next(a for a in order if a in r),
                  *(f"{a}:{loss:.9f}" for a, loss in sorted(r.items())))


if __name__ == "__main__":
    data, groups = load()
    print("date decisions multi tracks conflicts baseline_SSE / gains (%) uniform mean nearest",
          "best_fixed best_free worst_fixed worst_free")
    for omit in (None, *data):
        audit(data, groups, omit)
