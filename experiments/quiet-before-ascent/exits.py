"""Audit on the terminal subset. Compare possible delays with motion in the same cutoff cell."""

from collections import Counter
from pathlib import Path
import sys
import json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tags import days, US
from departure import terminal
from protect import material, select, SCHEMES
from windows import cost, combine, cheapest
from allocation import by_date, audit_rows


def overlap(a, b, pts):
    x = a.t.tolist()
    result = Counter()
    for s in pts:
        result["total"] += 1
        c = s * US - a.offset + b.offset
        left = max((a.start + 30) * US, c - 155 * US)
        right = min(a.stop * US - 1, c - 5 * US)
        if left != c - 155 * US or right != c - 5 * US:
            result["incomplete"] += 1
        if left > right:
            result["no_cutoff"] += 1
            continue
        partial = cheapest(x, left, right, 30 * US)[0] == 0
        result["with_pause"] += int(partial)
        if not partial:
            continue
        if left != c - 155 * US or right != c - 5 * US:
            result["incomplete_pause"] += 1
        times = np.arange(left // US, right // US + 1)
        valid = (times >= 121) & a.follow(np.maximum(0, times - 121), 121)
        same = {"flag": False, "full": False, "no_flag": False, "no_full": False, "missing": False}
        any_up = False
        for t, ok in zip(times, valid):
            flag = a.up[t]
            full = t >= 60 and np.all(a.z[t - 60 : t - 9] - a.z[t - 50 : t + 1] >= 5)
            any_up |= bool(flag and ok)
            first = max(left, int(t) * US)
            last = min(right, (int(t) + 1) * US - 1)
            if cheapest(x, first, last, 30 * US)[0]:
                continue
            if ok:
                same["flag" if flag else "no_flag"] = True
                same["full" if full else "no_full"] = True
            else:
                same["missing"] = True
        result["pause_and_flag_any"] += int(any_up)
        for k, ok in same.items():
            result["pause_and_" + k] += int(ok)
    return result


def run(root):
    t = json.loads((root / "departure-private.json").read_text())
    views = [d for p in json.loads((root / "events/base-private.json").read_text()) for d in p]
    lookup = {a.name: a for _, _, _, g in days(root) for a in g}
    cross = {k: Counter() for k in ("local", "terminal10", "outside")}
    for v in views:
        a, b = lookup[v["A"]], lookup[v["B"]]
        q = t[a.name]
        allends = [s for s, j in terminal(b.z, 10).values()]
        assert set(q["terminal10"]) <= set(q["local"])
        q["outside"] = sorted(set(allends) - set(q["terminal10"]))
        for k in cross:
            cross[k].update(overlap(a, b, q[k]))
        v["targets"] = [s * US * 4 for s in q["terminal10"]]
    for k, v in cross.items():
        print(k, dict(v))
    out = {}
    priv = {}
    for key, scheme in SCHEMES.items():
        d, tri, choices, individual = material(views, lookup, scheme)
        assert len(individual) == 55
        leave = {}
        pay = {a: [v for v, p in cost(x, slots, L)] for a, (x, slots, L, covers) in d.items()}
        for g in [None, *sorted({s[:-1] for s in d})]:
            costs = [p for p, trace in combine([row for a, row in pay.items() if a[:-1] != g])]
            n = len(costs) - 1
            leave[g or "all"] = dict(
                n=n, possible=sum(q == 0 for q in costs[1:]), remove_half=costs[(n + 1) // 2]
            )
        print(key, "price", leave["all"])
        priv[key] = {}
        cases = {}
        for amt in sorted({28, 30, 35, len(choices) - 1}):
            if amt >= len(choices):
                continue
            selection = choices[amt]
            if key == "cautious" and amt == 35:
                # Post-review strengthening by vivogf. Same 55 starts and 210 marks to check.
                prices = {
                    tag: [cost for cost, _ in solutions] for tag, (_, _, _, solutions) in d.items()
                }
                selection = by_date(prices, count=amt, required=28)
                assert selection[0] == choices[amt][0] == 210
                rows = audit_rows(d, choices[amt][1], selection[1])
                (root / "date-loss.json").write_text(json.dumps(rows, indent=1) + "\n")
                print("Terminal protection by date", rows)
            found, possible, drops = select(d, selection, 28)
            assert possible <= 55 - amt
            priv[key][str(amt)] = found
            cases[str(amt)] = dict(
                verify=selection[0],
                blocked=55 - possible,
                possible=possible,
                can_fail=drops - 1,
                selected_by_tag={k: len(x) for k, x in found.items()},
            )
            print(amt, selection[0], 55 - possible, "can fail", drops - 1)
        out[key] = dict(
            settings=scheme,
            triangles=tri,
            individual=individual,
            prices=[z for z, p in choices],
            leave=leave,
            cases=cases,
            budgets=[p for p, s in combine(pay.values())],
        )
    (root / "overlap.json").write_text(json.dumps(cross, indent=1) + "\n")
    (root / "exit.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")
    (root / "exit-private.json").write_text(json.dumps(priv) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    run(Path(sys.argv[1]))
