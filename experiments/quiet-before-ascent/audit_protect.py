"""Independent mark audit with right-to-left covering and distinct failure budgets."""

from pathlib import Path
from bisect import bisect_right
import sys
import json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_windows import witnesses
from audit_raw import read, M


def pack(x, a, b, span):
    # For integer marks and bounds, coverage of integer cutoff t covers [t,t+1).
    # Pick the earliest mark reaching the largest uncovered cutoff.
    t = b
    dual = []
    while a <= t:
        j = bisect_right(x, t - span)
        if j >= len(x) or x[j] > t:
            return None
        dual.append(t)
        t = x[j] - 1
    # No single mark can cover two consecutive dual points.
    assert all(bisect_right(x, v - span) >= bisect_right(x, u) for v, u in zip(dual, dual[1:]))
    return len(dual)


def blank(x, L, b, a):
    # Cheapest connected removal for cutoffs with last lower bound a and first upper b.
    if b < a:
        return bisect_right(x, a) - bisect_right(x, b - L)
    # Sweep backwards: the cost can improve only just before a point enters.
    probes = [b]
    probes.extend(x[j] - 1 for j in range(bisect_right(x, a), bisect_right(x, b)))
    return min(bisect_right(x, t) - bisect_right(x, t - L) for t in probes)


def solve(tri):
    # Start at the other end, paying blocks or advancing at no cost.
    states = [{} for _ in range(len(tri) + 1)]
    states[-1] = {0: 0}
    for i in range(len(tri) - 1, -1, -1):
        states[i] = states[i + 1].copy()
        for j in range(i, len(tri)):
            c = tri[j][i]
            if c is None:
                continue
            for n, k in states[j + 1].items():
                z = n + j - i + 1
                states[i][z] = min(states[i].get(z, 10**15), k + c)
    res = states[0]
    return [min(q for k, q in res.items() if k >= z) for z in range(max(res) + 1)]


def merge(rows):
    res = [0]
    for row in rows[::-1]:
        res = [
            min(res[i] + row[k - i] for i in range(max(0, k - len(row) + 1), min(len(res), k + 1)))
            for k in range(len(res) + len(row) - 1)
        ]
    return res


def run(repo, folder, root):
    tracks = {a.name: a for g in read(repo, folder) for a in g}
    events = json.loads((root / "events/base-private.json").read_text())
    exp = {r["A"]: r for p in events for r in p}
    results = json.loads((root / "protection.json").read_text())
    certificates = json.loads((root / "selected-private.json").read_text())
    verify_tables(tracks, exp, results, certificates, root, 229)
    rows = json.loads((root / "departure-private.json").read_text())
    for k in exp:
        exp[k]["targets"] = [4 * M * s for s in rows[k]["terminal10"]]
    verify_tables(
        tracks,
        exp,
        json.loads((root / "exit.json").read_text()),
        json.loads((root / "exit-private.json").read_text()),
        root,
        55,
    )


def verify_tables(tracks, exp, results, certificates, root, size):
    total = 0
    for label, variant in results.items():
        buys = []
        empties = []
        records = {}
        parts = []
        lo, hi, e = variant["settings"]
        length = (30 - 2 * e) * M
        for item in variant["triangles"]:
            key = item["tag"]
            a = tracks[key]
            b = tracks[exp[key]["B"]]
            y = [q // 4 - a.offset + b.offset for q in exp[key]["targets"]]
            slots = [(max((a.on + 30) * M, t - hi * M), min(t - lo * M, a.off * M - 1)) for t in y]
            assert len(slots) == item["targets"]
            x = [v + e * M for v in a.x]
            records[key] = (x, slots)
            for j, (lft, right) in enumerate(slots):
                for i, (start, end) in enumerate(slots[: j + 1]):
                    assert pack(x, start, right, length) == item["cover"][j][i]
                    assert blank(x, length, end, lft) == item["silence"][j][i]
                    total += 1
            buys.append(solve(item["cover"]))
            empties.append(solve(item["silence"]))
            parts.extend(row[-1] for row in item["silence"])
        assert sorted(parts) == variant["individual"]
        assert merge(buys) == variant["prices"]
        if size == 55:
            assert merge(empties) == variant["budgets"]
        elif label == "exact":
            assert (
                merge(empties)
                == json.loads((root / "windows.json").read_text())["free_30"]["budgets"]
            )
        for k, v in variant["cases"].items():
            paths = certificates[label][k]
            assert set(records) == set(paths)
            n = 0
            wrong = []
            covered = {}
            hits = 0
            for name, indices in paths.items():
                x, slots = records[name]
                assert len(indices) == len(set(indices))
                assert all(0 <= i < len(x) for i in indices)
                n += len(indices)
                keep = [x[t] for t in sorted(indices)]
                covered[name] = sum(pack(keep, a, b, length) is not None for a, b in slots)
                hits += covered[name]
                wrong.append(witnesses(keep, slots, length))
            if size == 55 and label == "cautious" and int(k) == 35:
                days = json.loads((root / "date-loss.json").read_text())
                assert {r["day"] for r in days} == {name[:-1] for name in records}
                for r in days:
                    left = sum(h for tag, h in covered.items() if tag[:-1] != r["day"])
                    assert left == r["remaining"] >= 28 and r["possible"] == size - left
            assert hits == v["blocked"] and int(k) <= hits
            assert n == v["verify"] == variant["prices"][int(k)]
            reach = merge(wrong)
            assert max(i for i, p in enumerate(reach) if p == 0) == size - hits
            assert v["can_fail"] == reach[(size + 1) // 2] - 1
        print(label, len(variant["cases"]), "certificates matched, including worst-case failures")
    print("block pairs compared", total, "both prices")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    run(*map(Path, sys.argv[1:]))
