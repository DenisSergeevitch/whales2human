"""Minimal mark sets excluding an opportunity, with optional timing margin."""

from bisect import bisect_right
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import INF, cost, combine, cheapest, free_hits
from audit_windows import achievable

S = 10**6
SCHEMES = {"exact": (5, 155, 0), "cautious": (5, 155, 1), "stress": (-20, 210, 1)}


def price(x, a, b, length):
    # x marks are the latest allowed instants for each validated click.
    # Every success excludes quiet decisions on [x,x+length).
    t = a
    keep = []
    while t <= b:
        i = bisect_right(x, t) - 1
        if i < 0 or x[i] + length <= t:
            return None
        keep.append(i)
        t = x[i] + length
    return tuple(keep)


def protect(x, slots, length):
    n = len(slots)
    dp = [[(0, ())]]
    compact = []
    for j, (a, b) in enumerate(slots, 1):
        vals = dp[j - 1] + [(INF, ())]
        band = []
        for i in range(j):
            block = price(x, slots[i][0], b, length)
            if block is None:
                band.append(None)
                continue
            band.append(len(block))
            for k in range(1, j + 1):
                prev, indices = dp[i][max(0, k - (j - i))]
                key = prev + len(block)
                if key < vals[k][0]:
                    vals[k] = (key, indices + block)
        dp.append(vals)
        compact.append(band)
    assert len(dp) == n + 1
    output = []
    for k, (n1, t) in enumerate(dp[-1]):
        if n1 == INF:
            continue
        keep = sorted(set(t))
        assert len(keep) == n1 and len(slots) - achievable([x[i] for i in keep], slots, length) >= k
        output.append((n1, keep))
    assert len(output) - 1 == n - achievable(x, slots, length)
    return output, compact


def inputs(dirn, look, scheme):
    a, b = look[dirn["A"]], look[dirn["B"]]
    lo, hi, margin = scheme
    v = [t // 4 + b.offset - a.offset for t in dirn["targets"]]
    w = [(max(t - hi * S, (a.start + 30) * S), min(t - lo * S, a.stop * S - 1)) for t in v]
    assert all(a0 <= b0 for a0, b0 in w)
    x = (a.t + margin * S).tolist()
    return a.name, x, w, (30 - 2 * margin) * S


def material(views, lookup, scheme):
    manifest = {}
    tables = []
    total = []
    per_target = []
    for view in views:
        name, x, slots, L = inputs(view, lookup, scheme)
        acts, tri = protect(x, slots, L)
        takes = []
        for j, (a, b) in enumerate(slots):
            row = [cheapest(x, a, end, L)[0] for start, end in slots[: j + 1]]
            takes.append(row)
            per_target.append(row[-1])
        manifest[name] = (x, slots, L, acts)
        tables.append(dict(tag=name, targets=len(slots), silence=takes, cover=tri))
        total.append([v for v, q in acts])
    return manifest, tables, combine(total), sorted(per_target)


def select(manifest, solution, threshold=115):
    paid, steps = solution
    proof = {}
    after = []
    for (name, (x, slots, L, paths)), k in zip(manifest.items(), steps, strict=True):
        used = paths[k][1]
        proof[name] = used
        active = [x[i] for i in used]
        after.append([price for price, path in cost(active, slots, L)])
    costs = combine(after)
    assert sum(map(len, proof.values())) == paid
    return proof, free_hits([z for z, q in costs]), costs[threshold][0]


def trial(root):
    from tags import days

    array = json.loads((root / "events/base-private.json").read_text())
    views = [d for pair in array for d in pair]
    lookup = {a.name: a for _, _, _, g in days(root) for a in g}
    base = json.loads((root / "windows.json").read_text())["free_30"]
    public = {}
    local = {}
    for label, scheme in SCHEMES.items():
        d, tri, series, individual = material(views, lookup, scheme)
        if label == "exact":
            assert len(series) == 229 - base["stats"]["hit"] + 1
        print(
            label,
            "maximum blocked",
            len(series) - 1,
            "115th individual price",
            individual[114],
            "separate sum for 115",
            sum(individual[:115]),
        )
        reports = {}
        local[label] = {}
        for amt in sorted({115, 120, 130, 150, len(series) - 1}):
            if amt >= len(series):
                continue
            proof, hits, drops = select(d, series[amt])
            assert hits <= 229 - amt
            report = dict(
                verify=series[amt][0],
                blocked=229 - hits,
                possible=hits,
                can_fail=drops - 1,
                selected_by_tag={k: len(x) for k, x in proof.items()},
            )
            print(amt, report["verify"], report["blocked"], "can fail", drops - 1)
            reports[str(amt)] = report
            local[label][str(amt)] = proof
        public[label] = dict(
            settings=scheme,
            prices=[n for n, k in series],
            individual=individual,
            cases=reports,
            triangles=tri,
        )
    (root / "protection.json").write_text(json.dumps(public, separators=(",", ":")) + "\n")
    (root / "selected-private.json").write_text(json.dumps(local) + "\n")
    with (root / "protection.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["blocked", *SCHEMES])
        for k in range(max(len(t["prices"]) for t in public.values())):
            w.writerow(
                [k, *[p["prices"][k] if k < len(p["prices"]) else None for p in public.values()]]
            )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    trial(Path(sys.argv[1]))
