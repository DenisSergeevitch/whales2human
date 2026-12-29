import argparse
import csv
import gzip
import hashlib
import math
import random
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"


def table(name, rec=None):
    if rec is None:
        stream = (DATA / f"{name}.csv").open()
    else:
        stream = gzip.open(DATA / name / f"{rec}.csv.gz", "rt")
    with stream:
        return list(csv.DictReader(stream))


def pace(r):
    if r and r["interval"] and int(r["clicks"]) >= 15:
        return round(float(r["interval"]) * 1000)
    return None


def geometry(b, x):
    s = math.cos(math.radians(float(b["bearing"]) - float(x["bearing"])))
    p, q = (math.radians(float(r["height"])) for r in (b, x))
    dot = math.sin(p) * math.sin(q) + math.cos(p) * math.cos(q) * s
    angle = math.degrees(math.acos(max(-1, min(1, dot))))
    u, v = int(b["range"]), int(x["range"])
    dz = int(b["depth"]) - int(x["depth"])
    distance = math.sqrt(max(0, u*u + v*v - 2*u*v*s + dz*dz))
    return round(distance), round(angle, 1)


def margin(b, a, c):
    def ends(x):
        return 0.85 * int(x["range"]), 1.15 * int(x["range"])

    def part(x, u, nearest):
        s = math.cos(math.radians(float(x["bearing"]) - float(b["bearing"])))
        lo, hi = ends(x)
        dz = int(b["depth"]) - int(x["depth"])
        def cost(v):
            return v*v - 2*u*v*s + dz*dz
        if nearest:
            return cost(max(lo, min(hi, u*s)))
        return max(cost(lo), cost(hi))

    return min(part(c, u, True) - part(a, u, False) for u in ends(b))


def predict(old, now, a, c):
    h = (old + 3*now) / 4
    return dict(history=h, last=now, pool=(18*h+a+c)/20,
                space=(9*h+a)/10, angle=(9*h+c)/10)


def nominate(minutes, first, m, counts):
    t = 60 * (m + 1)
    group = {i: x for i, x in minutes.get(m, {}).items()
             if i in first and first[i] + 150 <= t and pace(x) is not None
             and all(x[k] for k in ("height", "bearing", "range", "depth"))}
    decisions = []
    for b, focal in sorted(group.items()):
        old = pace(minutes.get(m-1, {}).get(b))
        if old is None:
            continue
        choices = {i: geometry(focal, x) for i, x in group.items() if i != b}
        choices = {i: g for i, g in choices.items() if g[1] >= 15}
        counts["histories"] += 1
        if len(choices) < 2:
            counts["too few"] += 1
            continue
        a = min(choices, key=lambda i: (choices[i][0], i))
        c = min(choices, key=lambda i: (choices[i][1], i))
        da, aa = choices[a]
        dc, ac = choices[c]
        if da == dc or aa == ac:
            counts["same" if a == c else "tie"] += 1
            continue
        if geometry(group[a], group[c])[1] < 15:
            counts["crowded"] += 1
            continue
        now, near, aligned = map(pace, (focal, group[a], group[c]))
        decisions.append(dict(m=m, B=b, A=a, C=c, choices=len(choices),
                              BA_m=da, BC_m=dc, BA_deg=aa, BC_deg=ac,
                              margin=margin(focal, group[a], group[c]),
                              old=old, now=now, near=near, aligned=aligned,
                              **predict(old, now, near, aligned)))
    return decisions


def decisions(quality):
    counts = Counter()
    kinds = {(r["recorder"], r["day"]): r["kind"] for r in table("days")}
    rows = []
    for rec in sorted(r["recorder"] for r in table("recorders") if r["recorder"].startswith("BLE")):
        files = {r["recording"]: r for r in table("recordings", rec)}
        first = defaultdict(dict)
        for r in table("whales", rec):
            if not quality or (int(r["steady"]) >= 60 and .5 <= float(r["uneven"] or -1) < 10):
                first[r["recording"]][int(r["whale"])] = int(r["first"])
        data = defaultdict(lambda: defaultdict(dict))
        for r in table("minutes", rec):
            data[r["recording"]][int(r["minute"])][int(r["whale"])] = r
        for file, minutes in sorted(data.items()):
            info = files[file]
            kind = kinds[rec, file[:8]]
            counts["files with minutes"] += 1
            if float(info["fit"] or -1) < 70 or kind == "other":
                counts["excluded files"] += 1
                continue
            n = int(info["seconds"]) // 60
            for m in range(1, n-1):
                group = nominate(minutes, first[file], m, counts)
                prefix = {k: v for k, v in minutes.items() if k <= m}
                assert group == nominate(prefix, first[file], m, Counter())
                prefix[m+1] = {i: dict(x, interval="1.999", clicks="45") for i, x in minutes.get(m, {}).items()}
                assert group == nominate(prefix, first[file], m, Counter())
                for r in group:
                    y = pace(minutes.get(m+1, {}).get(r["B"]))
                    late = pace(minutes.get(m+2, {}).get(r["B"])) if m+2 < n else None
                    rows.append(dict(rec=rec, file=file, kind=kind, **r, y=y, late=late))
    start = prev = date.min
    mapping = {}
    for d in sorted({r["file"][:8] for r in rows}):
        day = date.fromisoformat(d)
        if (day - prev).days > 1:
            start = day
        mapping[d] = start.strftime("%Y%m%d")
        prev = day
    for r in rows:
        r["block"] = mapping[r["file"][:8]]
        r["gain"] = float(gain(r)) if r["y"] is not None else None
    print("screen", quality, counts, "issued", len(rows))
    return rows


def loss(r, key, outcome="y"):
    return Fraction(abs(round(40*r[key]) - 40*r[outcome]), 40)


def gain(r, outcome="y"):
    return loss(r, "pool", outcome) - loss(r, "space", outcome)


def reverse(r):
    back = predict(r["y"], r["now"], r["near"], r["aligned"])
    return gain(dict(back, y=r["old"]))


def ceiling(r):
    return Fraction(abs(r["near"] - r["aligned"]), 20)


def blocks(rows, fn):
    by_day, by_block = defaultdict(list), defaultdict(list)
    for r in rows:
        by_day[r["block"], r["file"][:8]].append(fn(r))
    for (block, day), values in sorted(by_day.items()):
        by_block[block].append(mean(values))
    return {k: mean(v) for k, v in by_block.items()}


def average(rows, fn):
    return mean(blocks(rows, fn).values())


def show(name, rows, fn=gain):
    if not rows:
        print(name, "empty")
        return
    vals = blocks(rows, fn).values()
    print(name, len(rows), len(vals), sum(x > 0 for x in vals), f"{float(mean(vals)):.6f}")


def report(all_rows):
    def order(r):
        return "faster" if r["near"] < r["aligned"] else "slower" if r["near"] > r["aligned"] else "tie"

    rows = [r for r in all_rows if r["y"] is not None]
    for sample in (all_rows, rows):
        print("rows, file-times, tracks, files, dates", len(sample),
              *(len({(r["rec"], r["file"], r[k]) for r in sample}) for k in ("m", "B")),
              len({(r["rec"], r["file"]) for r in sample}), len({r["file"][:8] for r in sample}))
    print("coverage", sorted(Counter((order(r), r["y"] is not None) for r in all_rows).items()))
    errors = {k: average(rows, lambda r: loss(r, k)) for k in ("history", "last", "pool", "space", "angle")}
    print("loss", {k: float(v) for k, v in errors.items()})
    values = blocks(rows, gain)
    sizes = Counter(r["block"] for r in rows)
    print("sample rows blocks wins gain_ms")
    show("all", rows)
    for b in values:
        show(b, [r for r in rows if r["block"] == b])
    for rec in sorted({r["rec"] for r in rows}):
        show(rec, [r for r in rows if r["rec"] == rec])
    show("sperm", [r for r in rows if r["kind"] == "sperm"])
    show("5+", [r for r in rows if sizes[r["block"]] >= 5])
    show("no shared block", [r for r in rows if r["block"] != "20191030"])
    for state in (True, False):
        show(f"stable={state}", [r for r in rows if (r["margin"] > 0) == state])
        show(f"prior={state}", [r for r in rows if ((r["now"]-r["old"])*(r["near"]-r["aligned"]) > 0) == state])
    show("reverse", rows, reverse)
    show("later", [r for r in all_rows if r["late"] is not None], lambda r: gain(r, "late"))
    print("ceiling", float(average(rows, ceiling)))
    for s in (-1, 1):
        bound = average(all_rows, lambda r: gain(r) if r["y"] is not None else s*ceiling(r))
        print("all issued bound", float(bound))
    print("wins, losses, ties", sum(gain(r)>0 for r in rows), sum(gain(r)<0 for r in rows), sum(gain(r)==0 for r in rows))
    for fn in (min, max):
        print(fn(rows, key=gain))
    v = list(values.values())
    n, wins = len(v), sum(x > 0 for x in v)
    tail = Fraction(sum(math.comb(n, k) for k in range(wins, n+1)), 2**n)
    rng = random.Random(2904)
    draws = sorted(sum(rng.choices(list(map(float, v)), k=n))/n for _ in range(20000))
    drop = [(sum(v)-x)/(n-1) for x in v]
    equal = mean(map(gain, rows))
    print("equal rows, drop one, interval", float(equal), float(min(drop)), float(max(drop)), draws[499], draws[19499])
    candidate = (mean(v) >= 1 and wins >= 11 and draws[499] > 0 and min(drop) > 0 and equal > 0
                 and errors["space"] < min(errors[k] for k in ("angle", "history", "last"))
                 and mean(v) > average(rows, reverse))
    print("gain, tail, verdict", mean(v), tail, "retire" if mean(v) <= 0 else "candidate" if candidate else "inconclusive")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((HERE.parents[1] / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    rows = decisions(True)
    report(rows)
    show("without quality", [r for r in decisions(False) if r["y"] is not None])
    with args.rows.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
