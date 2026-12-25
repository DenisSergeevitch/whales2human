"""Second scorer for unanswered-plan.md, standard library only, nothing imported from the first.

    python3 -I experiments/unanswered_check.py TABLE
"""
import csv
import hashlib
import math
import random
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict

DAY = {"061": "0302", "078": "0319", "085": "0326", "090": "0331", "091": "0401", "097": "0407",
       "100": "0410", "103": "0412", "106": "0416", "114": "0424", "115": "0424-2016", "119": "0429",
       "133": "0512", "134": "0513"}


def read(path):
    if hashlib.sha256(open(path, "rb").read()).hexdigest()[:16] != "17b37605e56a21fb":
        sys.exit("checksum mismatch")
    whales = defaultdict(list)
    for row in csv.DictReader(open(path, encoding="utf-8-sig")):
        if row["Tag"] == "sw133b":
            continue
        gaps = [float(row["ICI%d" % k] or 0) for k in range(1, 41)]
        t0 = float(row["TsTo"])
        whales[row["Tag"]].append({"t0": t0, "t1": t0 + max(sum(gaps), float(row["Duration"])),
                                   "me": row["Focal"].startswith("1"), "gaps": gaps,
                                   "n": int(float(row["nClicks"])), "bout": int(float(row["Bout"])),
                                   "twins": [], "both": False, "tag": row["Tag"]})
    for codas in whales.values():
        codas.sort(key=lambda c: c["t0"])
    return whales


def pair_up(whales):
    names = sorted(whales)
    for a in names:
        for b in names:
            if a < b and a[2:5] == b[2:5]:
                for x in whales[a]:
                    for y in whales[b]:
                        if x["n"] == y["n"] and all(abs(p - q) <= .002 for p, q in zip(x["gaps"], y["gaps"])):
                            x["twins"].append(y)
                            y["twins"].append(x)
                            if x["me"] and y["me"]:
                                x["both"] = y["both"] = True


def sessions(whales):
    """Label sessions, then spread the smallest label through shared codas until nothing moves."""
    label = 0
    for tag in sorted(whales):
        quiet_from = None
        for c in whales[tag]:
            if quiet_from is None or c["t0"] - quiet_from > 60:
                label += 1
            c["s"] = c["local"] = label
            quiet_from = c["t1"] if quiet_from is None or c["t0"] - quiet_from > 60 else max(quiet_from, c["t1"])
    everything = [c for tag in whales for c in whales[tag]]
    moved = True
    while moved:
        moved = False
        low = {}
        for c in everything:
            low[c["local"]] = min([low.get(c["local"], c["s"]), c["s"]] + [d["s"] for d in c["twins"]])
        for c in everything:
            if c["s"] != low[c["local"]]:
                c["s"], moved = low[c["local"]], True


def gaps_in_record(tag, codas):
    out, seen = [], sorted({c["bout"] for c in codas})
    have = set(seen)
    for b in range(1, seen[-1] + 1):
        if b not in have:
            before = [c["t1"] for c in codas if c["bout"] < b]
            after = [c["t0"] for c in codas if c["bout"] > b]
            out.append((max(before) if before else 0.0, min(after)))
    if tag == "sw106a":
        out.append((max(c["t1"] for c in codas), math.inf))
    return out + [(-math.inf, 0.0)]


def cases(whales, back):
    rows = []
    for tag, codas in whales.items():
        holes = gaps_in_record(tag, codas)
        see = (lambda c: (-c["t1"], -c["t0"])) if back else (lambda c: (c["t0"], c["t1"]))
        if back:
            holes = [(-b, -a) for a, b in holes]
        mine = sorted(see(c) + (c["both"], c["s"], c["local"]) for c in codas if c["me"])
        theirs = sorted(see(c)[0] for c in codas if not c["me"])
        began = {}
        for c in codas:
            began[c["local"]] = min(began.get(c["local"], math.inf), see(c)[0])
        starts = [m[0] for m in mine]
        sure = [m[0] for m in mine if not m[2]]
        for s, e, both, session, local in mine:
            if both or any(a < e + 60 and b > s - 60 for a, b in holes):
                continue
            nxt = bisect_right(starts, s)
            went_on = nxt < len(starts) and starts[nxt] <= e + 60
            nxt = bisect_right(sure, s)
            if went_on != (nxt < len(sure) and sure[nxt] <= e + 60):
                continue
            # others started in (e-60, e-10] and in (e-10, e]
            far, near, now = (bisect_right(theirs, e - w) for w in (60, 10, 0))
            if near == far:
                continue
            past = [m for m in mine if m[0] < s and m[1] > s - 60]
            gap = max(s - max(m[1] for m in past), .1) if past else 60.0
            rows.append({"day": DAY[tag[2:5]], "s": session, "back": back, "stop": int(not went_on),
                         "alone": now == near, "t": s, "tag": tag,
                         "x": [math.log(gap), float(bool(past)), math.log(1 + len(past)),
                               math.log(1 + near - far), math.log(1 + s - began[local])]})
    return rows


def solve(a, b):
    n = len(b)
    a = [r[:] + [v] for r, v in zip(a, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[p] = a[p], a[i]
        for r in range(n):
            if r != i:
                f = a[r][i] / a[i][i]
                a[r] = [u - f * v for u, v in zip(a[r], a[i])]
    return [a[i][n] / a[i][i] for i in range(n)]


def forecast(rows):
    for day in {r["day"] for r in rows}:
        train = [r for r in rows if r["day"] != day]
        k = 5
        mean = [sum(r["x"][j] for r in train) / len(train) for j in range(k)]
        sd = [math.sqrt(sum((r["x"][j] - mean[j]) ** 2 for r in train) / len(train)) or 1 for j in range(k)]

        def scale(r):
            return [1.0] + [(v - m) / d for v, m, d in zip(r["x"], mean, sd)]
        data = [(scale(r), r["stop"]) for r in train]
        beta = [0.0] * (k + 1)
        for _ in range(30):
            grad = [0.0] + [-b for b in beta[1:]]
            hess = [[float(i == j and i > 0) for j in range(k + 1)] for i in range(k + 1)]
            for x, y in data:
                p = 1 / (1 + math.exp(-sum(b * v for b, v in zip(beta, x))))
                for i in range(k + 1):
                    grad[i] += (y - p) * x[i]
                    for j in range(k + 1):
                        hess[i][j] += p * (1 - p) * x[i] * x[j]
            step = solve(hess, grad)
            beta = [b + d for b, d in zip(beta, step)]
            if max(map(abs, step)) < 1e-10:
                break
        for r in rows:
            if r["day"] == day:
                r["e"] = 1 / (1 + math.exp(-sum(b * v for b, v in zip(beta, scale(r)))))


def effect(cells):
    """cells: (day, alone) -> [n, sum of stop minus forecast]"""
    top = bottom = 0.0
    for day in {d for d, _ in cells}:
        n1, r1 = cells.get((day, True), (0, 0))
        n0, r0 = cells.get((day, False), (0, 0))
        if n1 and n0:
            w = n1 * n0 / (n1 + n0)
            top += w * (r1 / n1 - r0 / n0)
            bottom += w
    return top / bottom


def gather(parts):
    cells = defaultdict(lambda: [0, 0.0])
    for part in parts:
        for key, (n, r) in part.items():
            cells[key][0] += n
            cells[key][1] += r
    return effect(cells)


def score(rows, draws=4000):
    forecast(rows)
    by = defaultdict(lambda: ({}, {}))
    for r in rows:
        c = by[r["s"]][r["back"]].setdefault((r["day"], r["alone"]), [0, 0.0])
        c[0] += 1
        c[1] += r["stop"] - r["e"]
    pairs = list(by.values())
    f, b = gather(p[0] for p in pairs), gather(p[1] for p in pairs)
    rng = random.Random(7)
    hit = 0
    for _ in range(draws):
        turn = [rng.random() < .5 for _ in pairs]
        d = gather(p[t] for p, t in zip(pairs, turn)) - gather(p[not t] for p, t in zip(pairs, turn))
        hit += abs(d) >= abs(f - b) - 1e-12
    return f, b, (hit + 1) / (draws + 1)


def other_tag(whales, rows):
    """Was an 'unanswered' coda answered in the catalogue of another tag on the same clock?"""
    print("\nsecond catalogue: tag, by, offset s, spread s, shared codas | decisions covered, unanswered here,"
          " of those with a voice there | answered here, of those with a voice there")
    total = Counter()
    for a in sorted(whales):
        for b in sorted(whales):
            if a == b or a[2:5] != b[2:5]:
                continue
            shift = sorted(y["t0"] - x["t0"] for x in whales[a] for y in x["twins"] if y["tag"] == b)
            if len(shift) < 5:
                continue
            mid = shift[len(shift) // 2]
            good = [s for s in shift if abs(s - mid) < 2]
            if len(good) < .8 * len(shift):
                continue
            mine = [c["t0"] + mid for c in whales[a] if c["me"]]
            # whatever starts with one of a's own codas is that coda
            there = [c for c in whales[b] if min(abs(c["t0"] - m) for m in mine) > .2]
            first, last = whales[b][0]["t0"], whales[b][-1]["t1"]
            n = Counter()
            for r in rows:
                if r["tag"] == a and not r["back"]:
                    end = r["end"] + mid
                    if first <= end - 10 and end <= last:
                        n[r["alone"], any(end - 10 < c["t0"] <= end for c in there)] += 1
            print(a, b, "%.2f" % mid, "%.2f" % (good[-1] - good[0]), len(good), "|", sum(n.values()),
                  n[True, True] + n[True, False], n[True, True], "|", n[False, True] + n[False, False], n[False, True])
            total.update(n)
    print("all", sum(total.values()), total[True, True] + total[True, False], total[True, True], "|",
          total[False, True] + total[False, False], total[False, True])


if __name__ == "__main__":
    whales = read(sys.argv[1])
    pair_up(whales)
    sessions(whales)
    rows = cases(whales, 0) + cases(whales, 1)
    for back in (0, 1):
        some = [r for r in rows if r["back"] == back]
        print("mirrored" if back else "forward ", "decisions", len(some), "sessions", len({r["s"] for r in some}),
              *("| %s %d stopped %d" % (w, sum(r["alone"] == a for r in some), sum(r["stop"] for r in some if r["alone"] == a))
                for w, a in (("unanswered", True), ("answered", False))))
    f, b, p = score(rows)
    print("F %+.4f  R %+.4f  D %+.4f  p(D) %.3f" % (f, b, f - b, p))
    small = [dict(r) for r in rows if r["tag"] != "sw061b"]
    f, b, p = score(small)
    print("without sw061b: F %+.4f  R %+.4f  D %+.4f  p(D) %.3f" % (f, b, f - b, p))
    ends = {(c["tag"], c["t0"]): c["t1"] for t in whales for c in whales[t]}
    for r in rows:
        r["end"] = ends.get((r["tag"], r["t"]))
    other_tag(whales, rows)
