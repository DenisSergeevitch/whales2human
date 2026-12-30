"""Independently reconstruct all 44 T-3326 close slots, retaining slots without a control."""

from collections import defaultdict, Counter
from fractions import Fraction
import csv
import gzip
import itertools
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import duckdb
import numpy as np
from frame import TABLE, GUIDE, MINUTE, match, timestamp, pin, PINS
from measure import RATE, RECS, samples
from raw import table, selected, HERE


def angle(a, b):
    return abs((a - b + 1800) % 3600 - 1800)


def roster(folder, d, stamps):
    rec = RECS[d]
    with gzip.open(GUIDE / "whales" / (rec + ".csv.gz"), "rt") as h:
        choose = {
            (x["recording"], int(x["whale"]))
            for x in csv.DictReader(h)
            if float(x["steady"] or 0) >= 60 and 0.5 <= float(x["uneven"] or 0) < 10
        }
    orig = folder / (rec + ".parquet")
    pin(orig, PINS[d])
    reads = defaultdict(list)
    with duckdb.connect(
        ":memory:",
        config={
            "threads": 1,
            "memory_limit": "160MB",
            "autoload_known_extensions": False,
            "autoinstall_known_extensions": False,
        },
    ) as db:
        sql = """select recording,whale,second,bearing,loud from read_parquet(?)
        where recording in (select unnest(?)) and whale>=0 and not echo
        and isfinite(loud) and isfinite(bearing) order by second"""
        for f, i, t, b, loud in db.execute(sql, [str(orig), sorted(stamps)]).fetchall():
            if (f, i) in choose:
                reads[f].append((round(t * RATE), i, round(b * 10)))
    return reads


def groups(items, start):
    tracks = defaultdict(list)
    for t, i, b in items:
        if start <= t < start + MINUTE:
            tracks[i].append((t - start, b))
    out = {}
    for i, z in tracks.items():
        if len(z) >= 12:
            t, b = np.array(z).T
            assert (np.diff(t) > 0).all()
            out[i] = (t, b)
    return out


def unique_links(W, R, block):
    def subset(x):
        t = x[0]
        keep = t[(t < block - 40000) | (t >= block + 200000)]
        return keep, np.ones((len(keep), 1))

    tmp = {}
    for i, j in itertools.product(W, R):
        z = match(subset(W[i]), subset(R[j]))
        if z:
            tmp[i, j] = round(-z[0] * RATE * 2)
    a, b = Counter(i for i, _ in tmp), Counter(j for _, j in tmp)
    return [(i, j, y) for (i, j), y in sorted(tmp.items()) if a[i] == b[j] == 1]


def anchors(x, y, lag, block):
    t, b = x
    u, e = y
    for i in range(1, len(t) - 1):
        if not block <= t[i] < block + RATE * 10:
            continue
        previous, peak, following = map(int, t[i - 1 : i + 2])
        a, c = peak - previous, following - peak
        if min(a, c) < 5600 or max(a, c) > 32000 or 5 * abs(a - c) >= a:
            continue
        first, last = (
            np.flatnonzero(abs(2 * (u - time) - lag) <= 960) for time in (previous, following)
        )
        if not len(first) == len(last) == 1:
            continue
        j, k = int(first[0]), int(last[0])
        if abs(int(u[k] - u[j]) - a - c) > 64 or angle(e[j], e[k]) == 1800:
            continue
        pred = round(int(u[j]) + Fraction(a * int(u[k] - u[j]), a + c))
        mid = (int(e[j]) + int(e[k])) / 2 + (1800 if abs(e[j] - e[k]) > 1800 else 0)
        yield dict(
            ordinal=i,
            w=peak,
            wb=int(b[i]),
            r=pred,
            rb=mid,
            left=int(u[j]),
            right=int(u[k]),
            gap=(k - j == 1),
        )


def slots(folder):
    roster0 = table(TABLE)
    assert len(roster0) == 570
    held = {
        z["path"].split("/")[-1].split(".")[1]
        for z in table(HERE.parent / "adeon-coupling-files.csv")
        if z["site"] == "BLE" and z["split"] == "held"
    }
    assert held.isdisjoint({z[k] for z in roster0 for k in ("A", "B")})
    marks = {d: roster(folder, d, {r[k] for r in roster0}) for d, k in [(384, "A"), (705, "B")]}
    old = {
        tuple(r[f] for f in ["file384", "minute", "file705", "target", "ids", "close"]): (i, r)
        for i, r in enumerate(selected()[0], 1)
    }
    cases = []
    eligible = 0
    for w in roster0:
        X, Y = w["A"], w["B"]
        origin = int(w["minute"]) * MINUTE
        start = {384: origin, 705: origin + (timestamp(X) - 51 - timestamp(Y)) * RATE}
        directions = {
            384: groups(marks[384][X], origin),
            705: groups(marks[705][Y], start[705]),
        }
        if min(map(len, directions.values())) < 2:
            continue
        for W, R in ((384, 705), (705, 384)):
            for block in range(0, MINUTE, 10 * RATE):
                pairs = unique_links(directions[W], directions[R], block)
                for first, second in itertools.combinations(pairs, 2):

                    def take(link):
                        i, j, t = link
                        return list(anchors(directions[W][i], directions[R][j], t, block))

                    for a, b in itertools.product(take(first), take(second)):
                        if abs(a["w"] - b["w"]) < 384:
                            continue
                        if min(angle(a[k], b[k]) for k in ["wb", "rb"]) < 200:
                            continue
                        if (
                            min(
                                abs(s[k] - v["r"])
                                for s in [a, b]
                                for k in ["left", "right"]
                                for v in [a, b]
                            )
                            < 2400
                        ):
                            continue
                        eligible += 1
                        sep = abs(a["r"] - b["r"])
                        if sep >= 128:
                            continue
                        ids = "/".join(map(str, first[:2] + second[:2]))
                        key = (X, w["minute"], Y, str(R), ids, f"{a['ordinal']}/{b['ordinal']}")
                        number = None
                        missing = int(a["gap"]) + 2 * int(b["gap"])
                        if key in old:
                            number, row = old[key]
                            assert int(row["sep"]) == sep and int(row["g"]) == missing
                        A, B = sorted([a, b], key=lambda t: t["w"])
                        cases.append(
                            dict(
                                file384=X,
                                file705=Y,
                                day=w["day"],
                                R=R,
                                W=W,
                                old=number,
                                gap=bool(missing),
                                witness=[v["w"] + start[W] for v in [A, B]],
                                predicted=[v["r"] + start[R] for v in [A, B]],
                                target_angles=[v["rb"] / 10 for v in [A, B]],
                                sep=sep,
                            )
                        )
    assert eligible == 28571 and len(cases) == 44
    assert sorted(x["old"] for x in cases if x["old"]) == list(range(1, 25))
    assert sum(q["gap"] for q in cases if not q["old"]) == 15
    known = {i: t for k, i, _, _, t in samples() if k == "close" and t}
    for r in cases:
        if r["old"] in known:
            pos = 0 if r["W"] == 384 else 2
            assert r["witness"] == known[r["old"]][pos : pos + 2]
    return cases


if __name__ == "__main__":
    dst = Path(sys.argv[2]).resolve()
    if dst.is_relative_to(HERE.parents[1]):
        raise ValueError("Choose an external output")
    result = slots(Path(sys.argv[1]))
    for k in (True, False):
        z = [r for r in result if bool(r["old"]) == k]
        print(
            "Prior control",
            k,
            "cases",
            len(z),
            "gaps",
            sum(v["gap"] for v in z),
            "file pairs",
            len({r["file384"] for r in z}),
            "by day",
            Counter(r["day"] for r in z),
        )
    with dst.open("x") as fp:
        json.dump(result, fp, allow_nan=False)
