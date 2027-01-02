"""The planned count again, written from plan.md. It shares no code with score.py and extract.py.

    python check.py                 slopes, ruler and words from the tables and both.csv.gz, standard library alone
    python check.py shared          the words again with shared encounters drawn together, asked for in the review
    python check.py clicks FOLDER   both.csv.gz again from the single clicks (needs pyarrow to open them)"""
import calendar
import csv
import gzip
import math
import random
import sys
import time
from bisect import bisect_left
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
MINUTES = ROOT / "whale-minutes"
VALUE = {"pace": lambda r: math.log(float(r["interval"])) if r["interval"] else None, "bearing": lambda r: float(r["bearing"]),
         "height": lambda r: float(r["height"]) if r["height"] else None, "loud": lambda r: float(r["loud"]) if r["loud"] else None,
         "count": lambda r: math.log1p(int(r["clicks"]))}


def read(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def circle(d):
    while d >= 180:
        d -= 360
    while d < -180:
        d += 360
    return d


def good_tracks(recorder, others):
    fit = {r["recording"]: float(r["fit"] or "-1") for r in read(MINUTES / "recordings" / f"{recorder}.csv.gz")}
    for r in read(MINUTES / "whales" / f"{recorder}.csv.gz"):
        if (recorder, r["recording"][:8]) in others or fit[r["recording"]] < 70 or not r["uneven"] or not r["steady"]:
            continue
        if recorder in ("VAC2018-510", "VAC2019-510") and r["interval"] and r["low"] and float(r["interval"]) >= 1.4 and float(r["low"]) >= 0.9:
            continue
        if 0.5 <= float(r["uneven"]) < 10 and int(r["steady"]) >= 60:
            yield r["recording"], r["whale"]


def add(box, key, v):
    """running sums of 1, v and v times v"""
    s = box.setdefault(key, [[0.0] * (len(v) + 1) for _ in range(len(v) + 1)])
    w = (1.0, *v)
    for i, a in enumerate(w):
        for j, b in enumerate(w):
            s[i][j] += a * b


def total(parts):
    n = len(parts[0])
    return [[math.fsum(p[i][j] for p in parts) for j in range(n)] for i in range(n)]


def cov(s, i, j):
    return s[i][j] / s[0][0] - s[0][i] * s[0][j] / s[0][0] ** 2


def slope(s):
    """two regressors by the textbook formula: y 1, own 2, neighbour 3. And the variance of the neighbour's change beside the own one"""
    left = cov(s, 3, 3) - cov(s, 2, 3) ** 2 / cov(s, 2, 2)
    return (cov(s, 1, 3) - cov(s, 1, 2) * cov(s, 2, 3) / cov(s, 2, 2)) / left, left


def over(a, b):
    return a / b if b > 0.02 else None


def gather():
    """sums of the cases by recorder and date, their number, and sums of the ruler by date"""
    with open(MINUTES / "days.csv", encoding="utf-8", newline="") as f:
        others = {(r["recorder"], r["day"]) for r in csv.DictReader(f) if r["kind"] == "other"}
    boxes, number = {k: {} for k in VALUE}, dict.fromkeys(VALUE, 0)
    for path in sorted((MINUTES / "minutes").glob("*.csv.gz")):
        recorder = path.name.replace(".csv.gz", "")
        good, by = set(good_tracks(recorder, others)), {}
        for r in read(path):
            if (r["recording"], r["whale"]) in good:
                by.setdefault((r["recording"], int(r["minute"])), {})[r["whale"]] = {k: f(r) for k, f in VALUE.items()}
        for (name, t), now in by.items():
            b4, next_, then = (by.get((name, t + d), {}) for d in (-1, 1, 2))
            for a in now:
                if a not in b4 or a not in next_ or a not in then:
                    continue
                for b in now:
                    if b == a or b not in b4 or b not in next_ or round(abs(circle(now[a]["bearing"] - now[b]["bearing"])), 9) < 15:
                        continue
                    for k in VALUE:
                        v = [b4[a][k], now[a][k], next_[a][k], then[a][k], b4[b][k], now[b][k], next_[b][k]]
                        if None in v:
                            continue
                        d = circle if k == "bearing" else float
                        add(boxes[k], (recorder, name[:8]), (d(v[6] - v[5]), d(v[5] - v[4]), d(v[1] - v[0])))
                        number[k] += 1
    rulers = {k: {} for k in VALUE}
    lines = {(r["own"], r["recording"], r["whale"], int(r["minute"])): r for r in read(Path(__file__).parent / "both.csv.gz") if r["paced"] == "1"}
    for (own, name, w, m), r in lines.items():
        q = lines.get((own, name, w, m - 1))
        for k in VALUE:
            if q and all(x[f"{k}_{s}"] for x in (q, r) for s in ("table", "other")):
                d = circle if k == "bearing" else float
                add(rulers[k], name[:8], [d(float(r[f"{k}_{s}"]) - float(q[f"{k}_{s}"])) for s in ("table", "other")])
    return boxes, number, rulers


def main(draws=2000, joint=False):
    boxes, number, rulers = gather()
    rng, words = random.Random(1), []
    for k in VALUE:
        if joint:       # a key is a place and a date. A draw takes a key with all that is known of it, from any recorder and for the ruler
            known = {}
            for (recorder, date), s in boxes[k].items():
                known.setdefault((recorder[:3] if recorder[:3].isalpha() else recorder[:2], date), ([], []))[0].append(s)
            places = len(known)
            for date, s in rulers[k].items():
                known.setdefault(("BLE", date), ([], []))[1].append(s)
            pool = list(known.values())
        days, weeks = list(boxes[k].values()), list(rulers[k].values())
        rows = []
        for n in range(draws + 1):
            if joint:
                hand = pool if n == 0 else rng.choices(pool, k=len(pool))
                first, second_ = [s for q in hand for s in q[0]], [s for q in hand for s in q[1]]
            else:
                first, second_ = days if n == 0 else rng.choices(days, k=len(days)), weeks if n == 0 else rng.choices(weeks, k=len(weeks))
            s, left = slope(total(first))
            r = total(second_) if second_ else None
            part, error = (cov(r, 1, 2) / cov(r, 1, 1), cov(r, 1, 1) - cov(r, 1, 2)) if r else (0.0, math.inf)
            rows.append((s, part, over(s, part), over(s, 1 - error / left)))
        tops, text = [], []
        for c in (2, 3):
            v = sorted(math.inf if q[c] is None else q[c] for q in rows[1:])
            u = sorted(-math.inf if q[c] is None else q[c] for q in rows[1:])
            tops.append(v[math.ceil(.975 * (draws - 1))])
            text.append(f"{rows[0][c]:+.3f} ({u[int(.025 * (draws - 1))]:+.3f} to {tops[-1]:+.3f})")
        words.append("falls" if min(tops) >= .1 else "stands" if max(tops) < .1 else "cannot tell")
        print(f"{k:8s} {number[k]} cases, {f'{places} places and dates' if joint else f'{len(days)} recorder-days'}, {int(total(weeks)[0][0])} changes on {len(weeks)} days: slope {rows[0][0]:+.3f}, real part {rows[0][1]:+.3f}, copied {text[0]}, same error {text[1]}  {words[-1]}")
    print("falls", words.count("falls"), "stands", words.count("stands"), "cannot tell", words.count("cannot tell"))


# ---------------------------------------------------------------- the ruler from the clicks
def second(name):
    return calendar.timegm(time.strptime(name, "%Y%m%dT%H%M%SZ"))


def tracks(folder, recorder):
    import pyarrow.parquet as pq

    out = {}
    for batch in pq.ParquetFile(Path(folder) / f"{recorder}.parquet").iter_batches(columns=["recording", "whale", "echo", "second", "bearing", "height", "loud"]):
        q = batch.to_pydict() if "20191028" <= batch["recording"][-1].as_py() and batch["recording"][0].as_py() < "20191127" else {"recording": []}
        for i, name in enumerate(q["recording"]):
            if "20191028" <= name < "20191127" and q["whale"][i] >= 0 and not q["echo"][i]:
                out.setdefault(name, {}).setdefault(q["whale"][i], []).append((q["second"][i], q["bearing"][i], q["height"][i], q["loud"][i]))
    for name in out:
        for w in out[name]:
            out[name][w].sort()
    return out


def lead(a, b):
    """a, b: times on one clock each, sorted"""
    d = []
    for t in a:
        i = bisect_left(b, t - 53)
        while i < len(b) and t - b[i] > 49:
            if t - b[i] < 53:
                d.append(t - b[i])
            i += 1
    d.sort()
    n, best = [bisect_left(d, x + .012) - i for i, x in enumerate(d)], None
    if not n or max(n) < 12:
        return None
    best = n.index(max(n))
    if any(2 * c > n[best] and abs(d[i] - d[best]) > .1 for i, c in enumerate(n)):
        return None
    return n[best], median(d[best:best + n[best]])


def values(x, a):
    if a < x[0][0] or a + 60 > x[-1][0]:
        return None
    here = [q for q in x if a <= q[0] < a + 60]
    gaps = [(q[0] - p[0], p[0] - o[0]) for o, p, q in zip(x, x[1:], x[2:]) if a <= q[0] < a + 60]
    even = [g for g, h in gaps if .35 < g < 2 and .35 < h < 2 and abs(g - h) < .2 * g]
    v = {"pace": math.log(median(even)) if len(even) >= 5 else None, "count": math.log(len(here) + 1), "bearing": None, "height": None, "loud": None}
    if len(here) >= 8:
        c = math.degrees(math.atan2(sum(math.sin(math.radians(q[1])) for q in here), sum(math.cos(math.radians(q[1])) for q in here)))
        v |= {"bearing": circle(c + median(circle(q[1] - c) for q in here)), "height": median(q[2] for q in here), "loud": median(q[3] for q in here)}
    return v


def from_clicks(folder):
    A, B = tracks(folder, "BLE2018-384"), tracks(folder, "BLE2019-705")
    pairs = {}
    for i, X in A.items():
        for j, Y in B.items():
            if abs(second(i) - second(j)) < 1200:
                found = [(*q, v, w) for v, x in X.items() for w, y in Y.items() if (q := lead([c[0] + second(i) for c in x], [c[0] + second(j) for c in y]))]
                left, right = set(), set()
                for n, s, v, w in sorted(found, key=lambda q: -q[0]):
                    if v not in left and w not in right:
                        left.add(v), right.add(w)
                        pairs[i, v, j, w] = s
    print(len(pairs), "pairs of tracks on both recorders")
    worst, n, odd = dict.fromkeys(VALUE, 0.0), dict.fromkeys(VALUE, 0), 0
    seen = set()
    for r in read(Path(__file__).parent / "both.csv.gz"):
        first = r["own"] == "BLE2018-384"
        here, there = (r["recording"], int(r["whale"])), (r["other_recording"], int(r["other_whale"]))
        key = (*here, *there) if first else (*there, *here)
        seen.add(key)
        if key not in pairs:
            odd += 1
            continue
        s = pairs[key] if first else -pairs[key]
        v = values((B if first else A)[there[0]][there[1]], 60 * int(r["minute"]) + second(here[0]) - s - second(there[0]))
        for k in VALUE:
            a, b = r[f"{k}_other"], v and v[k]
            if (a == "") != (b is None):
                odd += 1
            elif a:
                n[k] += 1
                e = abs(float(a) - b)
                worst[k] = max(worst[k], min(e, 360 - e) if k == "bearing" else e)
    print("pairs in one list only", len(seen ^ set(pairs)), "; values that only one has", odd, "; compared", n, "; largest difference", {k: round(v, 4) for k, v in worst.items()})


if __name__ == "__main__":
    sys.stdout.reconfigure(newline="\n")
    from_clicks(sys.argv[2]) if sys.argv[1:2] == ["clicks"] else main(joint=sys.argv[1:2] == ["shared"])
