"""Separate count of both.py: names by gaps rounded to 1 ms, conversations by the nearest listed call in time. Shares no code with it.

Usage: python3 -I experiments/listed-types/both_check.py retag.csv sperm-whale-dialogues.csv agreement_scale|joint_switch|call_memory|arrow
Every caller but 1, the wearer, gets a new number in each conversation. Files stay whole."""
import bisect
import csv
import hashlib
import io
import itertools
import pathlib
import random
import sys
import tempfile
from collections import Counter, defaultdict

SHAS = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
table, talk, what = sys.argv[1:4]
for path, sha in zip((table, talk), SHAS):
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != sha:
        sys.exit("unexpected input file")
names, clock = {}, defaultdict(list)
for row in csv.DictReader(io.StringIO(pathlib.Path(table).read_text(encoding="utf-8-sig"))):
    n = int(float(row["nClicks"]))
    clock[row["Tag"].lower()].append((float(row["TsTo"]), row["Bout"]))
    if n >= 3:
        names.setdefault(tuple(round(float(row[f"ICI{i}"] or 0) * 1000) for i in range(1, min(n, 29))), row["guy_coda_type"])
for v in clock.values():
    v.sort()


def bout(tag, t):
    v = clock[tag]
    k = bisect.bisect(v, (t, ""))
    return min(v[max(k - 1, 0):k + 1], key=lambda x: abs(x[0] - t))[1]


rows = list(csv.DictReader(io.StringIO(pathlib.Path(talk).read_text(encoding="utf-8-sig"))))
for r in rows:
    if float(r["Whale"]) != 1:
        tag = r["REC"][:6]
        b = bout(tag, float(r["TsTo"]) - (7446.3 if tag == "sw133a" else 0))
        r["Whale"] = str(int(float(b)) * 1000 + int(float(r["Whale"])) + 1000)
print("callers", len({(r["REC"], r["Whale"]) for r in rows}))


def listed(g, old):
    return names.get(tuple(round(x * 1000) for x in g[:28])) or old


if what != "arrow":
    path = pathlib.Path(__file__).parents[1] / f"{what}_check.py"
    text = path.read_text(encoding="utf-8")
    marks = [m for m in ('    c = {"ep": r["REC"]', '    c = (r["REC"], r["Whale"]', '    calls.append({"rec": line["REC"]') if text.count(m) == 1]
    assert len(marks) == 1
    name = "kind" if "calls.append" in marks[0] else "form"
    text = text.replace(marks[0], f"    {name} = _listed(g, {name})\n{marks[0]}")
    with tempfile.TemporaryDirectory() as d:
        new = pathlib.Path(d) / "calls.csv"
        with open(new, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0])
            w.writeheader()
            w.writerows(rows)
        text = text.replace(SHAS[1], hashlib.sha256(new.read_bytes()).hexdigest())
        sys.argv = [str(path), str(new)]
        exec(compile(text, str(path), "exec"), {"__name__": "__main__", "__file__": str(path), "_listed": listed})
    sys.exit()

# the direction of pairs of kinds: plain loops, one block per file, whole blocks played backwards by a coin
seen, voices = [], defaultdict(list)
for r in rows:
    g = [float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
    if len(g) < 2 or min(g) <= 0:
        continue
    t = float(r["TsTo"])
    if any(len(g) == len(h) and q[:5] == r["REC"][:5] and max(abs(a - b) for a, b in zip(g, h)) < .002 and (q[5] != r["REC"][5] or q == r["REC"] and abs(t - u) < .5) for h, q, u in seen):
        continue
    seen.append((g, r["REC"], t))
    top, low = max(g), min(g)
    old = "long" if len(g) > 9 else (len(g),) if top / low < 1.5 else (len(g), *[x * x > top * low for x in g])
    voices[r["REC"], r["Whale"]].append((t, str(listed(g, old))))
steps = defaultdict(Counter)                                  # file -> (first, second) -> times
for (rec, _), v in voices.items():
    v.sort()
    for (_, a), (_, b) in itertools.pairwise(v):
        if a != b:
            steps[rec][a, b] += 1


def right(back):
    day = defaultdict(Counter)
    for rec, c in steps.items():
        for (a, b), k in c.items():
            day[rec[:5]][(b, a) if rec in back else (a, b)] += k
    whole = sum(day.values(), Counter())
    net = weight = pairs = 0
    for c in day.values():
        for a, b in {tuple(sorted(p)) for p in c}:
            here = c[a, b] - c[b, a]
            size = c[a, b] + c[b, a]
            rest = whole[a, b] + whole[b, a] - size
            if rest:
                lean = (whole[a, b] - whole[b, a] - here) / (rest + 4)
                net += here * lean
                weight += size * abs(lean)
                pairs += size
    return 50 + 50 * net / weight, pairs


real, pairs = right(set())
coin = random.Random(3)
null = sorted(right({r for r in steps if coin.random() < .5})[0] for _ in range(2000))
print(f"T-1751 Dominica: {pairs} unlike neighbors, {real:.1f}% right, chance up to {null[1899]:.1f}%, p {(1 + sum(x >= real for x in null)) / 2001:.4f}")
