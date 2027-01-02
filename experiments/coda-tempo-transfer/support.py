"""Follow-up feasibility check. Does any fixed-duration comparison exist?"""
import csv
import hashlib
import itertools
from collections import defaultdict
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
transfer = runpy.run_path(str(HERE / "transfer.py"))
ROOT = transfer["ROOT"]


def read_tables():
    data = {}
    for manifest in ("input.sha256", "extra.sha256"):
        for line in (HERE / manifest).read_text().splitlines():
            digest, name = line.split()
            if name == "experiments/pace-after-call/rows.csv":
                continue
            path = ROOT / name
            assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
            with path.open(newline="") as stream:
                data[name.split("experiments/")[1]] = list(csv.DictReader(stream))
    return data


def blake(r):
    return r["recorder"], r["recording"], r["first"]


def gulf(r):
    return r["deployment"], r["call"]


def gaps(raw):
    return [0]+[v/1000 for v in itertools.accumulate(map(float, raw.split()))]


def shapes(data, catalogs):
    # Rejoin to original timestamps. Retain the parent source in case of overlapping lists.
    B, G = catalogs
    origin = {blake(r): r for r in data["coda-answer/rows.csv"] if not r["out"]}
    shape = {}
    for name in ("coda-listeners/blake-codas", "blake-calls/company", "blake-calls/company-open"):
        for r in data[name+".csv"]:
            t = list(map(float, r["times"].split()))
            k = (r["recorder"], r["recording"], f"{t[0]:.3f}")
            if k not in B or origin[k]["source"] != r.get("source", "T-3213"):
                continue
            if f"{t[-1]:.3f}" == origin[k]["last"] and len(t) == int(origin[k]["clicks"]):
                assert k not in shape
                shape[k] = [x-t[0] for x in t]
    for r in data["coda-hunters/codas.csv"]:
        k = (r["recorder"], r["recording"], f"{float(r['second']):.3f}")
        if k in B and r["way"] == "forward" and r["recorder"] in ("BLE2017-501", "BLE2018-508"):
            assert k not in shape and origin[k]["source"] == "#3090"
            shape[k] = gaps(r["gaps_ms"])
    for name in ("whole", "calls"):
        for r in data["gulf-mended/gulf-fast-start/"+name+".csv"]:
            k = (r["deployment"], r["file"]+"@"+f"{float(r['start']):.4f}")
            if k in G:
                t = gaps(r["gaps"])
                assert shape.setdefault(k, t) == t
    return shape


def cases():
    data = read_tables()
    catalogs = [transfer["inventory"](data, site) for site in transfer["REGIONS"]]
    shape = shapes(data, catalogs)
    # Blake needs the existence of a pre-call series. No outcomes used.
    prior = [{blake(r) for r in data["coda-answer/scored/score-listeners.csv"] if r["window"] == "coda"},
             {gulf(r) for r in data["pace-after-call/listeners.csv"]}]
    out = []
    for site, catalog in enumerate(catalogs):
        calls = []
        for r in data[("coda-answer/rows.csv", "pace-after-call/calls.csv")[site]]:
            k = (blake, gulf)[site](r)
            if k not in catalog or k not in prior[site]:
                continue
            n = int(r["clicks"])
            times = shape[k]
            duration = round(10000*(float(r["last"])-float(r["first"])))
            assert len(times) == n and all(b > a for a, b in zip(times, times[1:]))
            assert abs(times[-1]-duration/10000) <= (.001001, .000101)[site]
            calls.append((k, catalog[k][0], n, duration, [x/times[-1] for x in times]))
        assert len(calls) == len(set(x[0] for x in calls)) == (91, 198)[site]
        print(transfer["REGIONS"][site], len(calls), "shapes")
        out.append(calls)
    return out


def count(left, right, block, ms):
    pairs = good = 0
    seen = defaultdict(set)
    pool = itertools.product(left, right) if right else itertools.combinations(left, 2)
    for (k, a, n, t, u), (l, b, m, s, v) in pool:
        if m != n or abs(t-s) > 10*ms or (block and a != b):
            continue
        pairs += 1
        if max(abs(x-y) for x, y in zip(u, v)) >= .1-1e-12:
            good += 1
            seen[a if block else "all"].update([k, l])
    return (pairs, good, len(seen) if block else "-", sum(map(len, seen.values())),
            sum(len(s)//2 for s in seen.values()))


if __name__ == "__main__":
    B, G = cases()
    print("sample same_block ms pairs contrast blocks_with_contrast distinct_calls disjoint_upper")
    for name, c, d in (("Blake", B, None), ("Gulf", G, None), ("across", B, G)):
        for block in ([True, False] if not d else [False]):
            for ms in (0, 5, 20):
                print(name, block, ms, *count(c, d, block, ms))
