"""Sharp minima for a fixed panel of binary words. All comparisons are exact."""
from functools import lru_cache
from itertools import product
from math import lcm


def score(w, scale):
    if not w:
        return 0
    mean = 2*w.count("1")*w.count("0")*(scale//len(w))
    return scale*sum(x != y for x, y in zip(w, w[1:])) - mean


def variants(word, swappable, edits):
    """An optional free adjacent transposition consumes both positions."""
    for i, bit in enumerate(word):
        steps = [(1, bit)]
        if i < len(swappable) and swappable[i] == "1":
            steps.append((2, word[i:i+2][::-1]))
        choices = []
        for size, chunk in steps:
            for flags in product(range(1 + int(edits != "none")), repeat=size):
                out = "".join(x if not flag else ("1" if x == "0" else "0")
                              for x, flag in zip(chunk, flags)
                              if not (edits == "remove" and flag))
                choices.append((size, out, sum(flags), out.count("1"),
                                int(len(out) == 2 and out[0] != out[1])))
        yield choices


def frontier(word, mask, edits, cap):
    """For fixed cost, number of ones and last bit, keep a least-switch path."""
    now, later = {(0, 0, ""): (0, "")}, {}
    for choices in variants(word, mask, edits):
        ahead = {}
        for size, out, cost, plus, internal in choices:
            dest = later if size == 1 else ahead
            for (spent, a, last), (s, w) in now.items():
                if spent + cost > cap:
                    continue
                key = (spent + cost, a + plus, out[-1:] or last)
                value = s + internal + int(bool(last and out and last != out[0]))
                if key not in dest or dest[key][0] > value:
                    dest[key] = value, w + out
        now, later = later, ahead
    # At a fixed cost and number of changes, proximity to balance dominates
    # for every future insertion budget. Keep pure words separate.
    keep = {}
    for (k, a, _), (s, w) in now.items():
        key = k, s, a == 0 or a == len(w)
        gap = abs(len(w) - 2*a)
        if key not in keep or gap < keep[key][0]:
            keep[key] = gap, w
    for (k, s, _), (_, w) in keep.items():
        yield k, s, w


def add_bits(w, ones, zeros):
    """Attain minimum changes at specified inserted counts."""
    if not ones + zeros:
        return w
    if len(w) < 2:
        raise ValueError("No interior gap")
    if "0" not in w or "1" not in w:
        return w[0] + "0"*zeros + "1"*ones + w[1:]
    i = next(i for i in range(1, len(w)) if w[i] != w[i-1])
    return w[:i] + w[i-1]*(ones if w[i-1] == "1" else zeros) + \
        w[i]*(ones if w[i] == "1" else zeros) + w[i:]


def insertions(w, s, m, scale):
    """At fixed m, a mixed original can reach the best balance for free."""
    n = len(w)
    a = w.count("1")
    if not m:
        return score(w, scale), 0
    total = n+m
    ones = max(0, min(m, total//2 - a))
    extra = 2 if (a == 0 and ones) or (a == n and m > ones) else 0
    new_a = a + ones
    result = (s + extra)*scale - 2*new_a*(total-new_a)*(scale//total)
    if s == 0 and result >= 0:
        return 0, m if a else 0
    return result, ones


def table(word, mask, mode, cap, scale):
    """Exact-cost minima and one attaining edited word per entry."""
    edits = {"missing": "none", "mixed": "flip"}.get(mode, mode)
    can_add = mode in ("missing", "mixed") and len(word) >= 2
    limit = cap if can_add else min(len(word), cap)
    if edits == "none" and not can_add:
        limit = 0
    best = [None]*(limit + 1)
    for k, s, w in frontier(word, mask, edits, limit):
        for m in range(1 + (limit - k if can_add else 0)):
            value, ones = insertions(w, s, m, scale)
            if best[k+m] is None or value < best[k+m][0]:
                best[k+m] = value, w, ones, m
    return [(v, add_bits(w, p, m-p), m) for v, w, p, m in best]


def allocate(curves, cap):
    """Min-plus convolution. Preserve one allocation for each improvement."""
    best = [(0, ())]
    for curve in curves:
        new = [None]*min(cap+1, len(best)+len(curve)-1)
        for k, (v, trail) in enumerate(best):
            for j, cost in enumerate(curve[:len(new)-k]):
                total = v + cost
                if new[k+j] is None or total < new[k+j][0]:
                    new[k+j] = total, trail+(j,)
        best = new
    return best


def solve(groups, mode, panels, cap):
    """Return None until every requested panel can reach zero or below."""
    maximum = max(len(w) for group in groups.values() for w, _ in group)
    scale = lcm(*range(1, maximum + cap + 1))

    @lru_cache(None)
    def curve(w, mask):
        rows = table(w, mask, mode, cap, scale)
        assert all(score(x, scale) == v for v, x, m in rows)
        return rows

    days = {}
    for day, blocks in groups.items():
        days[day] = allocate([[v for v, _, _ in curve(w, m)] for w, m in blocks], cap)
    answer = {}
    for name, subset in panels.items():
        joint = allocate([[v for v, _ in days[d]] for d in subset], cap)
        k = next((i for i, (v, _) in enumerate(joint) if v <= 0), None)
        if k is None:
            return None
        seen, missing, touched = 0, 0, 0
        for d, budget in zip(subset, joint[k][1]):
            for (w, mask), b in zip(groups[d], days[d][budget][1]):
                v, witness, m = curve(w, mask)[b]
                seen += score(witness, scale)
                missing += m
                touched += int(bool(b))
        assert seen == joint[k][0]
        answer[name] = (k, joint[0][0]/scale, joint[k-1][0]/scale if k else None,
                        seen/scale, missing, touched)
    return answer
