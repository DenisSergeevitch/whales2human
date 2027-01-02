"""Recount endpoint eligibility and check the gain using the raw CSV."""

from pathlib import Path
from math import log2, fsum
import csv, sys
from collections import defaultdict, Counter


def read(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


raw = dict(enumerate(read(Path(sys.argv[1]) / "retag.csv"), 2))


def ticks(i):
    r = raw[i]
    t = float(r["TsTo"])
    z = [t]
    for k in range(1, min(41, int(r["nClicks"]))):
        a = float(r["ICI" + str(k)] or 0)
        if a <= 0:
            break
        z.append(z[-1] + a)
    return z


for mode in ("motion", "retrospective", "strict"):
    rr = read(mode + "/cases.csv")
    assert len(set(q["B"] for q in rr)) == len(rr)
    dd = defaultdict(set)
    for q in rr:
        a, b = int(q["A"]), int(q["B"])
        t = float(q["t"])
        x, y = raw[a], raw[b]
        assert x["Tag"] == y["Tag"] and x["Bout"] == y["Bout"]
        assert x["Focal"] == "0.0" and y["Focal"] == "1.0" and float(y["TsTo"]) == t
        m = [v for v in ticks(a) if v < t]
        assert len(m) == int(q["n"]) and abs(m[-1] - float(q["end"])) < 1e-7
        assert (
            0 < t - m[-1] <= 5.0000001
            and min(v - u for u, v in zip(m, m[1:])) > 0.01499999
        )
        if mode == "motion":
            assert t - m[-1] >= 0.3499999
        else:
            assert len(m) == int(x["nClicks"])
        assert abs(log2(float(q["p2"]) / float(q["p1"])) - float(q["g21"])) < 1e-10
        dd[q["day"]].add(q["tag"])
    assert len(dd) == 14 and all(len(v) == 1 for v in dd.values())
    print(mode, len(rr), fsum(float(q["g21"]) for q in rr) / len(rr))
    for q in (
        sorted(rr, key=lambda v: float(v["g21"]))[:2]
        + sorted(rr, key=lambda v: -float(v["g21"]))[:2]
    ):
        print(
            q["tag"],
            q["A"],
            q["B"],
            q["start"],
            q["end"],
            q["t"],
            raw[int(q["B"])]["nClicks"],
            q["p1"],
            q["p2"],
            q["g21"],
        )
    matched = read(mode + "/matched.csv")
    seen = {}
    by_b = {q["B"]: q for q in rr}
    for z in matched:
        q = by_b[z["B"]]
        ids = z["donor_lines"].split()
        assert len(ids) == int(q["k"])
        key = q["A"], q["n"]
        assert seen.setdefault(key, ids) == ids
        x = raw[int(q["A"])]
        for i in ids:
            y = raw[int(i)]
            assert all(x[k] == y[k] for k in ["Tag", "Bout", "Whale"])
            m = [v for v in ticks(int(i)) if v < float(q["t"])]
            assert m[-1] < float(q["start"]) and len(m) == int(q["n"])
            assert (
                abs((m[-1] - m[0]) / (float(q["end"]) - float(q["start"])) - 1)
                <= 0.100001
            )
    print("matched and checked", len(matched), len(seen))
    linked = set()
    for link in read(Path(sys.argv[1]) / "pairs.csv"):
        if link["table"] == "S19A":
            a, b = map(int, [link["line"], link["other_line"]])
            for i, j in [(a, b), (b, a)]:
                if raw[j]["Focal"] == "1.0" and raw[i]["Focal"] == "0.0":
                    linked.add(i)
    cross = [q for q in rr if int(q["A"]) in linked]
    print("second tag focal", len(cross), Counter(q["tag"] for q in cross))
    if mode == "strict":
        print(
            [
                (q["A"], q["B"], q["tag"], q["start"], q["end"], q["t"], q["rec"])
                for q in cross
                if not int(q["overlap"])
            ][:3]
        )
