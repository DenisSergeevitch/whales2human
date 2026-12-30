"""Origin and latency sensitivity. Vary delay only after freezing the original analysis."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from bisect import bisect_left
from math import floor, ceil
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import raw_marks, templates, minute_data, require, TICKS, chain
from forecast import scheduled, signals
from order import restrictions, optimal
from dense import records, online, grouped
from bands import Limits, backtrack
from certificate import verify_clock
from kinematic import line_witness
from budget import SCALE, savings


def credits(options, loss):
    """Charge each selected wearer-minute only once even if two triggers coincide."""
    base = {k: [F(0), F(0)] for k, t in options}
    owners = defaultdict(list)
    for k, t in options:
        for v, i in enumerate(t):
            if i is not None:
                owners[i].append((k, 1 - v))
    shared = []
    for i, slots in owners.items():
        if len(slots) > 1:
            shared.append([(k, j, loss[i]) for k, j in slots])
        else:
            k, j = slots[0]
            base[k][j] = loss[i]
    for pick in product(*shared):
        weights = {k: r.copy() for k, r in base.items()}
        for k, j, x in pick:
            weights[k][j] = x
        yield weights, len(shared)


def ceilings(obs, options, loss, n):
    names = {k for k, t in options}
    system = restrictions([e for e in obs if e.key in names], False, False)
    parent = {e.key: e.key for e in obs}
    best = [-1, -1]
    clock = [-1, -1]
    witness = None
    for weights, collisions in credits(options, loss):
        for i, f in enumerate((floor, ceil)):
            clock[i] = max(clock[i], optimal(system, 50, weights, False, f)[0])
            integer = {k: tuple(f(SCALE * x) for x in pair) for k, pair in weights.items()}
            _, (top, mask) = grouped(obs, parent, Limits(), integer)
            if top > best[i]:
                if not i:
                    witness = mask, integer
                best[i] = top
    require(
        0 <= best[1] - best[0] <= len(names) and 0 <= clock[1] - clock[0] <= len(names), "rounding"
    )
    den = SCALE * n
    all_roles = None
    if best[1] * 200 >= den:
        mask, table = witness
        fixed = {e.key: 1 - 2 * ((mask >> e.key) & 1) for e in obs}
        val, s, t = backtrack(obs, table, 1, fixed=fixed)
        require(val == best[0], "rounding witness")
        verify_clock(obs, t)
        all_roles = bool(line_witness(obs, s, t, 3))
    return {
        "pairs": len(names),
        "collisions": collisions,
        "order": [v / den for v in clock],
        "motion": [v / den for v in best],
        "motion_example_if_above": all_roles,
    }


def triggers_to_assignments(triggered, lookup, rows):
    result = defaultdict(lambda: [None, None])
    for i, locs, _ in triggered:
        for key in locs:
            result[lookup[key]][rows[i].wearer] = i
    return tuple((k, tuple(v)) for k, v in sorted(result.items()))


def drift(loaded, origin):
    raw, tp, seq = loaded
    x, y, seeds, runs, _, _, obs, _ = tp
    rows, models = scheduled(seq, (x, y), float(origin))
    p = models["activity"]
    triggered, _ = signals(raw, (x, y), rows, seeds, origin=float(origin))
    loss = [savings(v, row.y)["perfect"] for row, v in zip(rows, p)]
    gain = [savings(v, row.y)["double"] for row, v in zip(rows, p)]
    lookup = {r[0]: k for k, r in enumerate(runs, 1)}
    answer = {}
    bounds = (0, 54000, 70200, 10**7)
    for a, b in [*zip(bounds, bounds[1:]), (0, bounds[-1])]:
        panel = [t for t in triggered if a <= rows[t[0]].time < b]
        fired = [i for i, _, roles in panel if roles[1] == "recipient"]
        n = sum(a <= s.time < b for s in rows)
        data = {
            "n": n,
            "triggers": len(panel),
            "receiver": len(fired),
            "events": sum(rows[i].y for i in fired),
            "gain": float(sum(gain[i] for i in fired) / len(fired)) if fired else None,
            "all_gain": float(sum(gain[i] for i in fired) / n),
            "fixed_alarm_oracle": float(sum(loss[i] for i in fired) / n),
        }
        if b == bounds[-1]:
            data["oracle"] = ceilings(obs, triggers_to_assignments(panel, lookup, rows), loss, n)
        answer[f"{a}_{b}"] = data
    return answer, (rows, loss, triggers_to_assignments(triggered, lookup, rows))


def sweep(loaded, prepared):
    raw, tp, seq = loaded
    rows, loss, nominal = prepared
    obs = tp[6]
    runs = tp[3]
    twelve, groups = records(raw, runs, "twelve")
    allowed = online(twelve, groups, Limits())
    periods = [[i for i, v in enumerate(rows) if v.wearer == s] for s in (0, 1)]
    grid = [[F(rows[k].time) for k in ids] for ids in periods]
    marks = []
    cuts = {F(5), F(70)}
    # A change in eligibility can occur at the left edge of each tag's grid too.
    for r in runs:
        i, j = r[11]
        m = max(F(raw[0][1][i], TICKS), F(raw[1][1][j], TICKS) + 4230) + F(307654, 10)
        marks.append(m)
        for g in grid:
            if 5 <= g[0] - 60 - m <= 70:
                cuts.add(g[0] - 60 - m)
            for t in g[bisect_left(g, m + 5) : bisect_left(g, m + 70)]:
                cuts.add(t - m)

    def assignment(delay):
        options = []
        for k, t in enumerate(marks, 1):
            choice = [None, None]
            for tag, g in enumerate(grid):
                j = bisect_left(g, t + delay)
                if j < len(g) and g[j] < t + delay + 60:
                    choice[tag] = periods[tag][j]
            if choice != [None, None]:
                options.append((k, tuple(choice)))
        return tuple(options)

    require(assignment(10) == nominal, "nominal timing mismatch")
    table = {}
    duration = defaultdict(F)
    cuts = sorted(cuts)
    for a, b in zip(cuts, cuts[1:]):
        right = assignment((a + b) / 2)
        require(right == assignment(b), "cell has internal switch")
        duration[right] += b - a
    duration.setdefault(assignment(F(5)), F(0))
    for options, w in duration.items():
        if options not in table:
            out = ceilings(obs, options, loss, len(rows))
            forced = set()
            for k, (i, j) in options:
                who = allowed[k][1]
                if len(who) == 1:
                    idx = j if 1 in who else i
                    if idx is not None:
                        forced.add(idx)
            out["prefix_ceiling"] = float(sum(loss[i] for i in forced) / len(rows))
            table[options] = out
    require(sum(duration.values()) == 65, "partition")
    # Explicitly check each distinct event, tag, deadline against the cut lists.
    checked = {(k, idx) for opt in table for k, t in opt for idx in t if idx is not None}
    missing = 0
    for k, idx in checked:
        cut = rows[idx].time - 30765.4 - 5
        seen = chain(*tp[:3], cut=cut)
        if not any(s[:12] == runs[k - 1][:12] for s in seen):
            missing += 1
    report = {
        "checked_distinct_trigger_minutes": len(checked),
        "unconfirmed_at_cutoff": missing,
        "assignments": len(table),
        "cuts": len(cuts),
        "total_seconds": 65,
        "collision_assignments": sum(bool(d["collisions"]) for d in table.values()),
        "max_prefix": max(d["prefix_ceiling"] for d in table.values()),
    }
    for model in ("order", "motion"):
        require(
            all((r[model][0] < 0.005) == (r[model][1] < 0.005) for r in table.values()), "border"
        )
        report[model] = {
            "range": [
                min(d[model][1] for d in table.values()),
                max(d[model][1] for d in table.values()),
            ],
            "strictly_below_seconds": float(
                sum(duration[u] for u, d in table.items() if d[model][1] < 0.005)
            ),
            "reaching": sum(d[model][0] >= 0.005 for d in table.values()),
        }
    report["with_tracks_at_or_above"] = sum(
        d["motion_example_if_above"] is True for d in table.values()
    )
    report["waits"] = {str(d): table[assignment(d)] for d in [5, 10, 15, 30, 60, 70]}
    return report


def run(root):
    raw = raw_marks(root)
    tp = templates(raw)
    loaded = raw, tp, minute_data(root)
    original, prepared = drift(loaded, F(307654, 10))
    out = {"nominal": original, "delay": sweep(loaded, prepared)}
    for name, d in (("field", -14), ("minus_one", -10), ("plus_one", 10)):
        out[name] = drift(loaded, F(307654 + d, 10))[0]
    return out


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2))
