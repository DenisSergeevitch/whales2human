"""Reassign the whole receiver, including its minute grid, and compare to the other wearer."""

from dataclasses import dataclass
from itertools import combinations
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import ORIGIN, chain, raw_marks, templates, forecast, minute_data, require
from clocks import A, B, Model, integer_domain, scores
from run import gain


@dataclass(frozen=True)
class Window:
    issue: float
    history: tuple
    pre: tuple
    base: bool
    surface: bool
    mark: int
    test: int

    def reward(self, adjustment=-1, last=False, before=False):
        h = self.pre if before else self.history
        return gain(h[-1] - (h[-2] if last else sorted(h[:-1])[1]), adjustment)


def window(seq, receiver, r, x, y):
    own, other = seq[receiver], seq[1 - receiver]
    i, j = r[0]
    p, q = r[11]
    k = int(own.times.searchsorted(ORIGIN + max(x[p], y[q]) + 10))
    b = int(own.times.searchsorted(ORIGIN + min(x[i], y[j]))) - 2
    if b < 3 or k < 3 or k >= len(own.times):
        return None
    t = own.times[k]
    m = int(other.times.searchsorted(t, side="right")) - 1
    if m < 3 or not 0 <= t - other.times[m] < 60:
        return None
    base = own.base[k - 3 : k + 1].all() and other.base[m - 3 : m + 1].all()

    def h(j):
        return tuple(map(int, own.strokes[j - 3 : j + 1]))

    return Window(t, h(k), h(b), bool(base), bool(own.surface[k - 3 : k + 1].any()), k, b)


def windows(seq, runs, x, y, seeds, margin=5):
    pairs = {}
    dropped = Counter()
    for key, r in enumerate(runs, 1):
        w = tuple(window(seq, i, r, x, y) for i in (0, 1))
        if any(z is None for z in w):
            dropped["no_history"] += 1
            continue
        cut = min(z.issue for z in w) - ORIGIN - margin
        available = chain(x, y, seeds, cut=cut)
        if not any(p[:12] == r[:12] for p in available):
            dropped["not_visible"] += 1
            continue
        pairs[key] = w
    return pairs, dict(dropped)


def select(pairs, subset):
    keys = []
    used = set()
    eligible = sorted((max(w.issue for w in pairs[k]), k) for k in subset if k in pairs)
    for _, k in eligible:
        ids = {(i, w.mark) for i, w in enumerate(pairs[k])}
        if ids.isdisjoint(used):
            keys.append(k)
            used.update(ids)

    def count(i):
        return Counter(pairs[k][i].test for k in keys)

    overlaps = [
        sum(abs(pairs[j][i].mark - pairs[k][i].mark) < 4 for j, k in combinations(keys, 2))
        for i in (0, 1)
    ]
    pre_shared = [len(keys) - len(count(i)) for i in (0, 1)]
    return keys, {
        "total": len(subset),
        "both_grids": len(eligible),
        "unique": len(keys),
        "shared_history_pairs": overlaps,
        "repeated_pre": pre_shared,
    }


def assemble(root, prepared=None):
    if prepared is None:
        raw = raw_marks(root)
        batch = templates(raw)
        seq = minute_data(root)
    else:
        raw, batch, seq = prepared
    x, y, seeds, runs, f, both, st, match = batch
    minutes, prefix = forecast(x, y, seeds, runs, f, seq)
    pairs, dropped = windows(seq, runs, x, y, seeds)
    guarded, guarddrop = windows(seq, runs, x, y, seeds, margin=6)
    require(pairs == guarded and guarddrop == dropped, "six second guard changes panel")
    initial = {m.key: m.sender for m in minutes}
    for m in minutes:
        if m.key in pairs:
            w = pairs[m.key][int(m.sender == A)]
            require(
                w.reward() == gain(m.difference, -1)
                and w.reward(before=True) == gain(m.before, -1),
                "reference movement",
            )
    panels, losses = {}, {}
    order = {s.key: s.a for s in st}
    for name, subset in (("initial", initial), ("all", order)):
        keys, h = select(pairs, subset)
        panels[name] = keys
        panels[name + "_submerged"] = [k for k in keys if not any(z.surface for z in pairs[k])]
        panels[name + "_baseline"] = [k for k in keys if all(z.base for z in pairs[k])]
        thin = []
        for k in sorted(keys, key=lambda i: order[i]):
            if not thin or order[k] - order[thin[-1]] >= 600:
                thin.append(k)
        panels[name + "_thin"] = thin
        losses[name] = h
    return (
        st,
        pairs,
        panels,
        losses,
        dropped,
        dict(enumerate(both, 1)),
        dict(enumerate(f, 1)),
        initial,
    )


def reward(w, sign, last=False, adjustment=-1):
    recipient = int(sign == A)

    def val(i, before):
        return w[i].reward(adjustment, last, before)

    r, s = [val(i, False) for i in (recipient, 1 - recipient)]
    p, q = [val(i, True) for i in (recipient, 1 - recipient)]
    return {
        "R": r,
        "S": s,
        "R-S": r - s,
        "pre_R": p,
        "pre_S": q,
        "pre_R-S": p - q,
        "change_R": r - p,
        "difference_in_differences": (r - s) - (p - q),
    }


def affine_masks(rows, bias):
    """All vertex masks for possible roles at a common affine clock."""
    lines = sorted(
        set([(0, -bias), (0, bias)] + [(r.time, v) for r in rows for v in (r.lower, r.upper)])
    )
    points = {(y - t * s, s, 1) for t, y in lines for s in (-1, 1)}
    for (t, y), (u, z) in combinations(lines, 2):
        if t != u and abs(z - y) <= u - t:
            points.add((y * u - t * z, z - y, u - t))
    possible = set()
    full = (1 << len(rows)) - 1
    for e, s, d in points:
        if abs(e) > bias * d:
            continue
        a = b = 0
        for i, r in enumerate(rows):
            if e + s * r.time >= d * r.lower:
                a |= 1 << i
            if e + s * r.time <= d * r.upper:
                b |= 1 << i
        if (a | b) == full:
            possible.add((a, b))
    return sorted(possible)


def objectives(pairs, keys, last=False, adjustment=-1):
    table = {k: {s: reward(pairs[k], s, last, adjustment) for s in (A, B)} for k in keys}
    return (
        {
            name: {k: (v[A][name], v[B][name]) for k, v in table.items()}
            for name in next(iter(table.values()))[A]
        }
        if table
        else {}
    )


def compare(rows, bias, masksets, names, obj):
    idx = {r.key: i for i, r in enumerate(rows)}
    values = scores(rows, bias, lambda k, s: (0, obj.get(k, (0, 0))[int(s == B)]))
    if not values or not masksets:
        raise ValueError("empty model")
    affine = []
    for a, b in masksets:
        choices = [
            [v[t] for t, mask in enumerate((a, b)) if mask & (1 << idx[k])] for k, v in obj.items()
        ]
        affine.extend(sum(fn(w) for w in choices) for fn in (min, max))
    naive = [sum(fn(v) for v in obj.values()) for fn in (min, max)]
    fixed = (
        [sum(v[(names[k] == B) ^ swap] for k, v in obj.items()) for swap in (False, True)]
        if all(names.get(k) for k in obj)
        else None
    )
    return {
        "full": [min(values)[1], max(values)[1]],
        "affine": [min(affine), max(affine)],
        "separate": naive,
        "as_named_and_swapped": fixed,
    }


def results(root):
    st, pairs, panels, losses, dropped, both, first, initial = assemble(root)
    rows, bias, _ = integer_domain(st, Model())
    traj = affine_masks(rows, bias)
    out = {
        "panels": losses,
        "unavailable": dropped,
        "six_second_guard_unchanged": True,
        "distinct_affine_masks": len(traj),
        "comparisons": {},
    }
    for name, keys in panels.items():
        group = {"n": len(keys)}
        for suffix, last, adjustment in [
            ("drop", False, -1),
            ("rise", False, 1),
            ("drop_last", True, -1),
            ("rise_last", True, 1),
        ]:
            values = objectives(pairs, keys, last, adjustment)
            group[suffix] = {
                k: compare(rows, bias, traj, initial if name.startswith("initial") else both, v)
                for k, v in values.items()
            }
            group[suffix]["two_tags"] = sum(sum(x) for x in values.get("R", {}).values())
            group[suffix]["two_tags_pre"] = sum(sum(x) for x in values.get("pre_R", {}).values())
        out["comparisons"][name] = group
    return out


if __name__ == "__main__":
    print(json.dumps(results(Path(sys.argv[1])), allow_nan=False, sort_keys=True, indent=2))
