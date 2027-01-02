"""Sharp cost of making a k-of-n empty-window claim feasible. Works in integer time."""

from bisect import bisect_right
import json
import csv
import sys
from pathlib import Path

INF = 10**15


def cheapest(x, a, b, length):
    """Return count, left-open boundary, right-closed boundary.
    a is the last window's earliest cutoff, b the first one's latest."""

    def candidate(u, v):
        return (bisect_right(x, v) - bisect_right(x, u - length), u - length, v)

    if a > b:
        return candidate(b, a)
    best = candidate(a, a)
    for i in range(bisect_right(x, a - length), bisect_right(x, b - length)):
        t = x[i] + length
        best = min(best, (bisect_right(x, t) - i - 1, x[i], t))
        if best[0] == 0:
            break
    return best


def cost(x, slots, length):
    """Minimum number of distinct points to erase to reach at least k windows."""
    assert all(x[i] < x[i + 1] for i in range(len(x) - 1)) and length > 0
    assert all(a <= b for a, b in slots)
    assert all(a <= c and b <= d for (a, b), (c, d) in zip(slots, slots[1:]))
    dp = [[(0, ())]]
    for j, (a, b) in enumerate(slots, 1):
        # Skip j or pay one connected span for i+1 through j inclusive.
        vals = dp[-1] + [(INF, ())]
        for i in range(j):
            price, lft, right = cheapest(x, a, slots[i][1], length)
            for k in range(1, j + 1):
                before, path = dp[i][max(0, k - (j - i))]
                if before + price < vals[k][0]:
                    vals[k] = (before + price, path + ((lft, right),))
        dp.append(vals)
    witness = []
    for n, (value, spans) in enumerate(dp[-1]):
        points = set()
        for a, b in spans:
            points.update(range(bisect_right(x, a), bisect_right(x, b)))
        touched = sum(
            any(left + length <= v and right >= u for left, right in spans) for u, v in slots
        )
        assert touched >= n and value == len(points)
        witness.append((value, sorted(points)))
    assert [q[0] for q in witness] == sorted(q[0] for q in witness)
    return witness


def combine(tables):
    state = [(0, ())]
    for t in tables:
        out = [(INF, ())] * (len(t) + len(state) - 1)
        for n, (price, trace) in enumerate(state):
            for k, v in enumerate(t):
                out[n + k] = min(out[n + k], (price + v, trace + (k,)))
        state = out
    return state


def free_hits(prices):
    assert prices and prices[0] == 0
    return max(i for i, price in enumerate(prices) if price == 0)


def masks(x, slots, L):
    ids = set()
    for a, b in slots:
        ids.update(range(bisect_right(x, a - L), bisect_right(x, b)))
    return len(ids)


def line(a, b, y, scenario):
    """Time is local to the A tag. Slots depend only on pressure-defined targets."""
    low, high, length = scenario
    length_us = length * 1000000
    ans = []
    for start in y:
        assert start % 4 == 0
        mid = start // 4 + b.offset - a.offset
        left = max(mid - high * 1000000, a.start * 1000000 + length_us)
        right = min(mid - low * 1000000, a.stop * 1000000 - 1)
        if left <= right:
            ans.append((left, right))
    x = a.t.tolist()
    values = cost(x, ans, length_us)
    v = [q for q, m in values] + [INF] * (len(y) - len(ans))
    assert len(v) == len(y) + 1
    return dict(
        name=a.name,
        count=len(y),
        total=len(x),
        eligible=masks(x, ans, length_us),
        finite=len(ans),
        costs=v,
        hits=free_hits(v),
    ), (a.name, values)


SCENARIOS = {
    "fixed": (20, 130, 30),
    "translated": (15, 135, 30),
    "stress": (-20, 210, 30),
    **{f"free_{k}": (5, 155, k) for k in (3, 5, 10, 15, 20, 30, 60, 120)},
}


def situation(groups, targets, key):
    t = SCENARIOS[key]
    rows = []
    proofs = []
    for a, b in groups:
        for m, n in [(a, b), (b, a)]:
            assert targets[m.name]["B"] == n.name
            r, x = line(m, n, targets[m.name]["targets"], t)
            rows.append(r)
            proofs.append(x)

    def aggregate(v):
        count = sum(r["count"] for r in v)
        hits = sum(r["hits"] for r in v)
        wrong = sum(r["count"] - r["finite"] for r in v)
        solved = combine([r["costs"] for r in v])
        prices = [n if n < INF else None for n, x in solved]
        assert (
            free_hits(prices) == hits and len(prices) == count + 1 and prices.count(None) == wrong
        )
        meta = dict(
            targets=count,
            nograde=wrong,
            hit=hits,
            need_half=prices[(count + 1) // 2],
            need_all=prices[-1],
            eligible=sum(r["eligible"] for r in v),
            marks=sum(r["total"] for r in v),
        )
        return meta, prices, solved

    stats, vector, states = aggregate(rows)
    leaves = {}
    for pair in groups:
        d = pair[0].name[:-1]
        leaves[d] = aggregate([r for r in rows if r["name"][:-1] != d])[0]
    proof = {}
    k = (stats["targets"] + 1) // 2
    if stats["need_half"] is not None:
        for (n, x), h in zip(proofs, states[k][1]):
            proof[n] = x[h][1]
        assert sum(map(len, proof.values())) == stats["need_half"]
    return dict(timing=t, stats=stats, budgets=vector, remove_pair=leaves, directions=rows), proof


def run(root):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from tags import days

    ey = json.loads((root / "events/base-private.json").read_text())
    targets = {q["A"]: q for pair in ey for q in pair}
    sets = [g[:2] for _, _, _, g in days(root) if g[0].original and g[1].original]
    assert len(sets) == 7
    out = {}
    priv = {}
    for key in SCENARIOS:
        q, p = situation(sets, targets, key)
        out[key] = q
        priv[key] = p
        print(key, q["stats"])
    (root / "windows.json").write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")
    (root / "exclusions-private.json").write_text(json.dumps(priv) + "\n")
    with (root / "budget.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["targets", *out])
        for i in range(230):
            w.writerow([i, *[r["budgets"][i] for r in out.values()]])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    run(Path(sys.argv[1]))
