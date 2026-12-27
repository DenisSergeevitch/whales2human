"""After the second score, no plan. Is a recording quick or slow as a whole, or are there only quick and slow whales in it?
Two callers of one recording against two callers of different recordings of the same day, in the dialogue table of S01.

Usage: python3 -I experiments/two-forms-apart/voices.py sperm-whale-dialogues.csv DominicaCodas.csv     Standard library only."""
import csv
import hashlib
import math
import random
import statistics as st
import sys
from collections import defaultdict
from itertools import combinations

SHA = ("1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
SEVERAL = {"sw061b002", "sw061b003", "sw061b004", "sw100b003"}      # files with several conversations, where a number is not one whale


def rows(path, sha):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != sha:
        sys.exit("unexpected input file")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def key(r):
    return int(r["nClicks"]), tuple(int(round(1000 * float(r[f"ICI{i}"] or 0))) for i in range(1, 6))


talk, names = rows(sys.argv[1], SHA[0]), rows(sys.argv[2], SHA[1])
kind, pace = {}, defaultdict(list)
for r in names:
    if "NOISE" not in r["CodaType"] and int(r["nClicks"]) >= 3 and float(r["Duration"]) > 0:
        kind.setdefault(key(r), r["CodaType"])
        pace[r["CodaType"]].append(math.log(float(r["Duration"]) / (int(r["nClicks"]) - 1)))
pace = {k: st.median(v) for k, v in pace.items() if len(v) >= 30}
voice, lost = defaultdict(list), 0
for r in talk:
    file, k = r["REC"].split("_")[0], kind.get(key(r))
    if k not in pace:
        lost += 1
    elif file not in SEVERAL:
        voice[file, r["Whale"]].append(k)
voice = {k: v for k, v in voice.items() if len(v) >= 5}
day = defaultdict(list)
for (file, whale), v in voice.items():
    day[file[:5]].append((file, st.mean(pace[k] for k in v), v))
day = {d: v for d, v in day.items() if len({f for f, *_ in v}) >= 2 and len(v) > len({f for f, *_ in v})}
print(f"{len(talk)} calls, {lost} without a type or of a rare one; {sum(map(len, day.values()))} callers with 5 calls or more in {len({f for v in day.values() for f, *_ in v})} files on {len(day)} days that have both kinds of pairs")




def score(d, how):
    diff = []
    for v in d.values():
        same = [how(x, y) for x, y in combinations(v, 2) if x[0] == y[0]]
        other = [how(x, y) for x, y in combinations(v, 2) if x[0] != y[0]]
        same, other = ([z for z in q if z is not None] for q in (same, other))
        if same and other:
            diff.append(st.mean(other) - st.mean(same))
    return st.mean(diff), sum(x > 0 for x in diff), len(diff)


rng = random.Random(20261227)
for name, how in (("mean pace of the kinds a caller uses", lambda x, y: abs(x[1] - y[1])), ("share of calls of unlike type", lambda x, y: 1 - sum(p == q for p in x[2] for q in y[2]) / len(x[2]) / len(y[2]))):
    real, up, n = score(day, how)
    hit = 0
    for _ in range(4000):                 # callers of a day are dealt anew to its files
        new = {}
        for d, v in day.items():
            f = [x[0] for x in v]
            rng.shuffle(f)
            new[d] = [(g, *x[1:]) for g, x in zip(f, v)]
        hit += score(new, how)[0] >= real - 1e-12
    print(f"{name}: callers of different files differ by {real:+.3f} more than callers of one file, on {up} of {n} days, p {(hit + 1) / 4001:.4f}")
