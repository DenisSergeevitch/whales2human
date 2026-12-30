"""T-4910. Check held assignments independently on the same training hulls."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

import hull_gain


def profiles(dates, held, name, beta):
    train = []
    for d, block in dates.items():
        k = sum(r.name == name for r in block)
        if d != held and k:
            train.append((block, k))
    n = sum(k for _, k in train)
    test = dates[held]
    if n < 2:
        return [(0,)*len(test)], False
    options = set()
    for x, y in hull_gain.vertices(train, test, n):
        mx, my = F(x, n), F(y, n)
        def cost(r):
            yhat = my + beta*(r.x-mx)
            return (abs(r.y-my)-abs(r.y-yhat))//1000
        options.add(tuple(map(cost, test)))
    return options, True


def assign(capacity, costs):
    # The state is the remaining number of slots for each label.
    # Every row consumes one slot, including unscored rows.
    states = {tuple(capacity): 0}
    for row in zip(*costs, strict=True):
        after = {}
        for state, total in states.items():
            for j, n in enumerate(state):
                if n:
                    rest = state[:j]+(n-1,)+state[j+1:]
                    v = total+row[j]
                    if rest not in after or v < after[rest]:
                        after[rest] = v
        states = after
    return states[(0,)*len(capacity)]


def lower(rows, day, interval, n):
    groups = defaultdict(lambda: defaultdict(list))
    for r in rows:
        groups[r.kind][r.day].append(r)
    totals = []
    a, b = interval
    for z in (a*10**6//1, -(-b*10**6//1)):
        beta = F(z, 10**6)
        total = targets = 0
        for dates in groups.values():
            if day not in dates:
                continue
            counts = Counter(r.name for r in dates[day])
            choices = []
            for label, size in counts.items():
                costs, valid = profiles(dates, day, label, beta)
                targets += size*valid
                choices.append(costs)
            total += min(assign(counts.values(), combination) for combination in product(*choices))
        assert targets == n
        totals.append(total)
    return F(min(totals), n*10**9)
