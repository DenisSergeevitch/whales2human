"""Role exchange, time-shift, matched-motion and loss-of-anchors controls."""

from collections import defaultdict
from itertools import product
from pathlib import Path
from math import fsum
import sys
import json
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import OFFSET, raw_marks, minute_data, chain, candidates, require
from dense import parts, step
from bands import expand, Limits
from forecast import scheduled, signals, rounded


def robust_prefix(ev, parents, limit=3):
    # Number of ignored earlier stretches. Omission of the current one is not allowed.
    states = [{None}] + [set() for _ in range(limit)]
    answers = {}
    for k, chunk in parts(ev, parents, Limits()):
        allowed = set()
        seen = []
        subsequent = [set() for _ in states]
        dx = sum(t[2] for t in chunk)
        dy = sum(t[3] for t in chunk)
        cache = {}
        for d, group in enumerate(states):
            for old in group:
                if d < limit:
                    subsequent[d + 1].add(None if old is None else expand(old, dx, dy))
                if old not in cache:
                    cache[old] = [step(old, chunk, i) for i in (0, 1)]
                for i, r in enumerate(cache[old]):
                    if r is not None:
                        subsequent[d].add(r)
                        allowed.add(1 - 2 * i)
            seen.append(allowed.copy())
        answers[k] = tuple(seen)
        states = subsequent
    return answers


def mean(values):
    return fsum(values) / len(values) if values else None


def loss_gain(y, p):
    high = 2 * p / (1 + p)
    return (y - p) ** 2 - (y - high) ** 2


def alerts(rows, signals, mode=1):
    groups = defaultdict(dict)
    for i, keys, cats in signals:
        require(len(keys) == 1, "multiple simultaneous groups")
        if cats[mode] in ("emitter", "recipient"):
            role = cats[mode]
            require(role not in groups[keys[0]], "role twice")
            groups[keys[0]][role] = i
    return {k: (d["recipient"], d["emitter"]) for k, d in groups.items() if len(d) == 2}


def exchange(rows, paired, blocks, g):
    v = [(g[i], g[j], blocks[k]) for k, (i, j) in paired.items()]
    labels = sorted(set(b for _, _, b in v))
    grouped = [fsum(r - s for r, s, id in v if id == b) for b in labels]
    actual = fsum(grouped)
    null = [
        fsum(s * w for s, w in zip(signs, grouped))
        for signs in product((-1, 1), repeat=len(labels))
    ]
    return {
        "blocks": len(labels),
        "observed_mean": actual / len(v),
        "draws": len(null),
        "at_least": sum(t >= actual - 1e-13 for t in null),
        "as_extreme": sum(abs(t) >= abs(actual) - 1e-13 for t in null),
        "positive_blocks": sum(t > 0 for t in grouped),
    }


def sensitivity(rows, paired, g, p):
    real = [g[i] for i, _ in paired.values()]
    fake = [g[j] for _, j in paired.values()]
    base = fsum(real)
    oppose = [loss_gain(1 - rows[i].y, p[i]) for i, _ in paired.values()]

    def critical(steps):
        return next(
            (k for k in range(1, len(real) + 1) if base + fsum(sorted(steps)[:k]) <= 0), None
        )

    change = [y - x for x, y in zip(real, fake)]
    return {
        "gain": mean(real),
        "drop_worst": (base - max(real)) / (len(real) - 1),
        "one_swap_worst": (base + min(change)) / len(real),
        "one_label_worst": (base + min(y - x for x, y in zip(real, oppose))) / len(real),
        "swaps_to_erase": critical(change),
        "flips_to_erase": critical([y - x for x, y in zip(real, oppose)]),
        "swaps_to_erase_difference": next(
            (
                k
                for k in range(1, len(real) + 1)
                if base - fsum(fake) + 2 * fsum(sorted(change)[:k]) <= 0
            ),
            None,
        ),
    }


def offsets(rows, paired, g):
    shifts = range(-10, 11)
    keep = [
        (i, j)
        for i, j in paired.values()
        if all(
            0 <= k + d < len(rows)
            and rows[k + d].wearer == rows[k].wearer
            and rows[k + d].time == rows[k].time + 60 * d
            for k in (i, j)
            for d in shifts
        )
    ]
    out = {"n": len(keep)}
    for name, difference in (("recipient", False), ("contrast", True)):
        obs = {
            d: mean([g[i + d] - (g[j + d] if difference else 0) for i, j in keep]) for d in shifts
        }
        out[name] = {
            "gains": {str(k): v for k, v in obs.items()},
            "rank": 1 + sum(v > obs[0] + 1e-13 for v in obs.values()),
            "as_good_including_zero": sum(v >= obs[0] - 1e-13 for v in obs.values()),
            "average_other": mean([v for k, v in obs.items() if k]),
        }
    return out


def matched(rows, paired, g, triggers, only_past, calipers):
    used = defaultdict(set)
    for i, _, _ in triggers:
        used[rows[i].wearer].update(range(i - 2, i + 3))
    hits = []
    for i, _ in paired.values():
        x = rows[i].features
        choices = []
        for j in range(max(0, i - 60), min(len(rows), i + (0 if only_past else 61))):
            if j in used[rows[i].wearer] or rows[j].wearer != rows[i].wearer:
                continue
            y = rows[j].features
            if calipers:
                if any(np.sign(x[m]) != np.sign(y[m]) for m in (6, 12)):
                    continue
                if any(
                    abs(x[m] - y[m]) > c + 1e-12
                    for m, c in [
                        (4, 0.1),
                        (5, 0.1),
                        (11, 0.1),
                        (6, 0.3),
                        (12, 0.3),
                        (14, 0.3),
                        (16, 0.3),
                    ]
                ):
                    continue
            choices.append((fsum(abs(a - b) for a, b in zip(x[1:], y[1:])), abs(i - j), j))
        if choices:
            hits.append((i, min(choices)[-1]))
    return {
        "matched": len(hits),
        "distinct": len({j for _, j in hits}),
        "real": mean([g[i] for i, j in hits]),
        "nearby": mean([g[j] for i, j in hits]),
        "contrast": mean([g[i] - g[j] for i, j in hits]),
        "wins": sum(g[i] > g[j] for i, j in hits),
    }


def controls(root):
    raw = raw_marks(root)
    seq = minute_data(root)
    marks = raw[0][0], raw[1][0] + OFFSET
    seeds = candidates(*marks)
    rows, probs = scheduled(seq, marks)
    p = probs["activity"]
    g = [float(loss_gain(r.y, p[i])) for i, r in enumerate(rows)]
    starts = chain(*marks, seeds)
    blocks = {}
    t0 = -np.inf
    b = 0
    for r in starts:
        u = marks[0][r[0][0]]
        b += int(u - t0 > 600)
        blocks[r[0]] = b
        t0 = u
    output = {"delay": {}, "bad": {}}
    for wait in (0, 5, 10, 15, 30, 60, 70):
        triggers, count = signals(
            raw, marks, rows, seeds, wait - 10, robust_prefix if wait == 10 else None
        )
        if wait == 10:
            original = triggers
        ids = [i for i, _, v in triggers if v[1] == "recipient"]
        other = [i for i, _, v in triggers if v[1] == "emitter"]
        output["delay"][str(wait)] = {
            "candidates": count,
            "n": len(ids),
            "recipient": mean([g[i] for i in ids]),
            "emitter": mean([g[i] for i in other]),
            "all_gain": fsum(g[i] for i in ids) / len(g),
            "events": sum(rows[i].y for i in ids),
        }
    for k in range(4):
        ids = [i for i, _, v in original if v[k] == "recipient"]
        output["bad"][str(k)] = {
            "n": len(ids),
            "mean_gain": mean([g[i] for i in ids]),
            "by_tag": [sum(rows[i].wearer == w for i in ids) for w in (0, 1)],
            "perfect_all": fsum((float(p[i]) - rows[i].y) ** 2 for i in ids) / len(g),
        }
    paired = alerts(rows, original)
    require(len(paired) == 13, "paired direction mismatch")
    output["blocks"] = exchange(rows, paired, blocks, g)
    output["edits"] = sensitivity(rows, paired, g, p)
    output["offsets"] = offsets(rows, paired, g)
    output["matching"] = {
        f"{mode}_{direction}": matched(rows, paired, g, original, earlier, strict)
        for mode, strict in [("close", True), ("unrestricted", False)]
        for direction, earlier in [("either", False), ("past", True)]
    }

    def deep(i):
        row = rows[i]
        return not any(seq[row.wearer].surface[row.index - 3 : row.index + 1])

    under = [(i, j) for i, j in paired.values() if deep(i) and deep(j)]
    output["no_surface"] = {
        "n": len(under),
        "events": sum(rows[i].y for i, j in under),
        "recipient": mean([g[i] for i, j in under]),
        "emitter": mean([g[j] for i, j in under]),
    }
    return output


if __name__ == "__main__":
    print(json.dumps(rounded(controls(Path(sys.argv[1]))), sort_keys=True, indent=2))
