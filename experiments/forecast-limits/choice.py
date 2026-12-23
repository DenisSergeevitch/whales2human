"""Apply #308's nearest-gap rule, keeping each donor available exactly once.

All costs are absolute errors in integer microseconds. Every target has separate
opening, previous and actual gaps. Reassign only A's raw second gap.
"""
from fractions import Fraction
from statistics import mean


def choose(opening, previous, cue):
    # Strict improvement keeps the opening in a tie, as in #308.
    if abs(previous - cue) < abs(opening - cue):
        return previous
    return opening


def certify(cost):
    """Minimum-cost bijection with an integer dual witness (Hungarian method)."""
    n = len(cost)
    if not n or any(len(row) != n for row in cost):
        raise ValueError("expected a nonempty square cost matrix")
    # Column n is a temporary root for the next unmatched row.
    owner = [None] * (n + 1)
    u = [min(row) for row in cost]
    v = [0] * (n + 1)
    for new in range(n):
        owner[n] = new
        start = n
        parent = [n] * n
        slack = [None] * n
        seen = set()
        while owner[start] is not None:
            seen.add(start)
            i = owner[start]
            for j in range(n):
                if j not in seen:
                    delta = cost[i][j] - u[i] - v[j]
                    if slack[j] is None or delta < slack[j]:
                        slack[j], parent[j] = delta, start
            step, dest = min((slack[j], j) for j in range(n) if j not in seen)
            for j in seen:
                u[owner[j]] += step
                v[j] -= step
            for j in range(n):
                if j not in seen:
                    slack[j] -= step
            start = dest
        while start != n:
            owner[start] = owner[parent[start]]
            start = parent[start]

    picked = [None] * n
    for j, i in enumerate(owner[:n]):
        picked[i] = j
    value = sum(cost[i][j] for i, j in enumerate(picked))
    # Every feasible assignment costs at least sum(u)+sum(v). Equality proves optimality.
    if (sorted(picked) != list(range(n)) or value != sum(u) + sum(v[:n])
            or any(u[i] + v[j] > cell for i, row in enumerate(cost)
                   for j, cell in enumerate(row))):
        raise ArithmeticError("invalid assignment certificate")
    return value, picked, u, v[:n]


def assignment(cost):
    value, picked, _, _ = certify(cost)
    return value, picked


def matrix(group):
    costs = []
    cues = [f.case.a.gaps[1] for f in group]
    for f in group:
        q = f.case
        opening, target = q.b.gaps[:2]
        costs.append([abs(target - choose(opening, q.p.gaps[1], a)) for a in cues])
    return costs


def alternatives(group, clear=False):
    """Keep the same donor pool when evaluating the collision-screened rows."""
    n = len(group)
    costs = matrix(group)
    keep = [not clear or f.case.clear() for f in group]
    scored = [row if ok else [0] * n for row, ok in zip(costs, keep)]
    _, picked = assignment(scored)
    shift = min(range(n), key=lambda k: sum(row[i-k] for i, row in enumerate(scored)))
    for i, f in enumerate(group):
        if not keep[i]:
            continue
        q = f.case
        opening, target = q.b.gaps[:2]
        prior = q.p.gaps[1]
        hold, old = abs(target - opening), abs(target - prior)
        row = costs[i]
        rotated = Fraction(sum(row) - row[i], n - 1) if n > 1 else Fraction(row[i])
        yield (hold, old, abs(target - f.base), rotated, row[i], row[i-shift],
               row[picked[i]], min(row), min(hold, old))


def summarize(groups, clear=False, details=False):
    """Compare the actual cue with the best rotation, bijection and free row choice."""
    days = {}
    for key, group in groups.items():
        day = key[0]
        days.setdefault(day, []).extend(alternatives(group, clear))
    days = {day: rows for day, rows in days.items() if rows}
    scores = {day: [Fraction(sum(col), len(col) * 1000) for col in zip(*rows)]
              for day, rows in days.items()}
    print("day N opening prior context shifted choice best_shift bijection reuse free_choice (ms)")
    if details:
        for day, values in scores.items():
            print(day, len(days[day]), *(f"{float(x):.6f}" for x in values))
    means = [mean(col) for col in zip(*scores.values())]
    print("clear" if clear else "all", sum(map(len, days.values())),
          *(f"{float(x):.6f}" for x in means))
    # The tightest comparator can change after a date is left out.
    if len(days) > 1:
        for i, name in enumerate(("choice", "best_shift", "bijection"), 4):
            drops = []
            for omitted in scores:
                kept = [v for day, v in scores.items() if day != omitted]
                drops.append(min(mean(v[j]-v[i] for v in kept) for j in range(4)))
            wins = [sum(v[i] < v[j] for v in scores.values()) for j in range(4)]
            print(name, "smallest gain", f"{float(min(means[:4])-means[i]):.6f}",
                  "omission range", *(f"{float(t):.6f}" for t in (min(drops), max(drops))),
                  "date wins", *wins)
    return means


def supply(groups):
    unreachable = 0
    extra_cost = 0
    singletons = 0
    for group in groups.values():
        rows = list(alternatives(group))
        unreachable += sum(row[7] > row[8] for row in rows)
        extra_cost += sum(row[6] for row in rows) > sum(row[7] for row in rows)
        singletons += len(rows) == 1
    print("rows missing a cue for their best option", unreachable, "| blocks with a reuse penalty",
          extra_cost, "singletons", singletons)


def target_stress(groups, radius=500):
    """Largest gain against the fixed context forecast, even moving each B3.

    The difference of two absolute losses is monotone between their centres
    and constant outside. For any assignment the most favourable response
    lies at one of the two endpoints, independently in each row.
    """
    totals = {}
    for key, group in groups.items():
        rows = []
        for f in group:
            q = f.case
            opening, y = q.b.gaps[:2]
            row = []
            for donor in group:
                guess = choose(opening, q.p.gaps[1], donor.case.a.gaps[1])
                row.append(min(abs(t-guess) - abs(t-f.base) for t in (y-radius, y+radius)))
            rows.append(row)
        loss, _ = assignment(rows)
        prev, n = totals.get(key[0], (0, 0))
        totals[key[0]] = prev - loss, n + len(group)
    return {date: Fraction(total, n * 1000) for date, (total, n) in totals.items()}
