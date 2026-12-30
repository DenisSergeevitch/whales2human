"""Coverage under different endpoint definitions and arbitrary censoring of A."""

from pathlib import Path
import sys
import json
from collections import defaultdict, Counter
from itertools import pairwise

sys.path.insert(0, str(Path(__file__).resolve().parent))
from departure import terminal
from tags import US, days
from windows import cost, combine, cheapest
from protect import protect

Q = 30 * US
REGIMES = {"fixed": (20, 130), "translated": (15, 135), "free": (5, 155), "stress": (-20, 210)}


def intervals(x, start, stop, length):
    return [(a + length, b) for a, b in pairwise([start] + x + [stop]) if b - a > length]


def reach(a, b, x, start, stop, length):
    if a < start + length or b >= stop:
        return (1, 0)
    return (0, int(cheapest(x, a, b, length)[0] == 0))


def investigate(channels):
    out = {}
    n = sum(len(pts) for a, b, pts in channels)
    half = (n + 1) // 2
    for key, (p, q) in REGIMES.items():
        by = defaultdict(Counter)
        budgets = []
        confirm = [[], []]
        for a, b, pts in channels:
            g = by[a.name[:-1]]
            start, stop = a.start * US, a.stop * US
            x = a.t.tolist()
            slots = []
            for s in pts:
                t = int(s) * US + b.offset - a.offset
                i, j = t - q * US, t - p * US
                lost, available = reach(i, j, x, start, stop, Q)
                g.update(dict(n=1, unknown=lost, fit=available))
                if not lost:
                    slots.append((i, j))
            if key == "free":
                budgets.append([m for m, _ in cost(x, slots, Q)])
                for e in (0, 1):
                    ps, tables = protect([xx + e * US for xx in x], slots, Q - 2 * e * US)
                    confirm[e].append([m for m, z in ps])
        s = {k: sum(g[k] for g in by.values()) for k in ("n", "unknown", "fit")}
        s["upper"] = s["unknown"] + s["fit"]
        s["by_day"] = by
        s["omit"] = {k: [s["upper"] - r["unknown"] - r["fit"], n - r["n"]] for k, r in by.items()}
        if key == "free":
            z = combine(budgets)
            assert s["fit"] == max(i for i, (m, _) in enumerate(z) if not m)
            s["price_half"] = z[max(half - s["unknown"], 0)][0]
            s["protect"] = []
            for c in confirm:
                f = combine(c)
                at = n - half + 1
                s["protect"].append(f[at][0] if at < len(f) else None)
        out[key] = s
    radii = []
    for a, b, pts in channels:
        start, stop = a.start * US, a.stop * US
        gaps = intervals(a.t.tolist(), start, stop, Q)
        for s in pts:
            t = int(s) * US + b.offset - a.offset
            i, j = t - 155 * US, t - 5 * US
            # Earliest integer expansion into possible gap or into unobserved wear.
            d = min(i - start - Q + 1, stop - j)
            for left, right in gaps:
                d = min(d, max(left - j, i - right + 1))
            radii.append(max(0, d))
    r = sorted(radii)[half - 1]
    out["radius_us"] = r
    out["at"] = sum(d <= r for d in radii)
    out["before"] = sum(d < r for d in radii)
    out["length"] = {}
    for length in (10, 15, 20, 25, 29, 30):
        vals = Counter()
        for a, b, pts in channels:
            x = a.t.tolist()
            for s in pts:
                t = int(s) * US + b.offset - a.offset
                lost, fit = reach(
                    t - 155 * US, t - 5 * US, x, a.start * US, a.stop * US, length * US
                )
                vals.update(dict(unknown=lost, fit=fit))
        out["length"][str(length)] = vals
    return out


def run(root):
    scored = json.loads((root / "departure-private.json").read_text())
    who = {a.name: a for _, _, _, g in days(root) for a in g}
    pairs = json.loads((root / "events/base-private.json").read_text())
    panels = defaultdict(list)
    for p in pairs:
        for view in p:
            a, b = who[view["A"]], who[view["B"]]
            for k in ["local", "terminal10", "terminal20"]:
                panels[k].append((a, b, scored[a.name][k]))
            for w in [10, 20]:
                on = [s for s, j in terminal(b.z, w).values()]
                panels["all" + str(w)].append((a, b, on))
    out = {}
    for key, cases in panels.items():
        q = out[key] = investigate(cases)
        print(
            key,
            {k: (q[k]["unknown"], q[k]["fit"], q[k]["upper"]) for k in REGIMES},
            "min removals",
            q["free"]["price_half"],
            "confirm",
            q["free"]["protect"],
            "extra_us",
            q["radius_us"],
            q["before"],
            q["at"],
        )
        print(
            "length",
            {k: sum(v.values()) for k, v in q["length"].items()},
            "omit",
            q["free"]["omit"],
        )
    (root / "all_ends.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    run(Path(sys.argv[1]))
