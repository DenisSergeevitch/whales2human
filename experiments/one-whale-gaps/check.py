#!/usr/bin/env python3
"""T-4043, second program. Standard library, reads the tables itself, shares no code with score.py.

  python3 -I check.py DominicaCodas.csv      compares with result.txt next to it
"""

import csv
import datetime
import hashlib
import math
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
data = pathlib.Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(data).hexdigest() == "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
table = list(csv.reader(data.decode("utf-8-sig").splitlines()))
at = {name: i for i, name in enumerate(table[0])}
every = {}
for number, row in enumerate(table[1:], 2):
    if row[at["nClicks"]] == "5" and all(float(row[at[f"ICI{i}"]]) > 0 for i in (1, 2, 3, 4)):
        day = datetime.datetime.strptime(row[at["Date"]].replace("/", "-"), "%d-%m-%Y").date()
        whale = row[at["IDN"]] if len(row[at["IDN"]]) == 4 and row[at["IDN"]] != "9999" else None
        gap = [float(row[at[f"ICI{i}"]]) for i in (1, 2, 3, 4)]
        every[number] = day, row[at["Unit"]], whale, (gap[0], gap[3]), row[at["CodaType"]], min(gap[:2]) / max(gap[2:])
with (HERE.parents[1] / "tools/coda-pairs.csv").open(encoding="utf-8") as f:
    twins = [p for p in csv.DictReader(f) if p["table"] == "DominicaCodas"]
later = {int(p["click_twice"] or 0) or max(int(p["line"]), int(p["other_line"])) for p in twins}


def cells(numbers, key):
    out = {}
    for n in sorted(numbers):
        out.setdefault(key(every[n]), []).append(n)
    return {k: v for k, v in out.items() if len(v) >= 10}


def value(numbers):
    first, last = ([math.log(every[n][3][i]) for n in numbers] for i in (0, 1))
    return 0.5 * math.log(st.variance(last) / st.variance(first))


def by_day(scores):
    days = {}
    for k, v in scores:
        days.setdefault(k[0], []).append(v)
    return [st.fmean(v) for v in days.values()]


def study(numbers):
    codas = {n: every[n] for n in numbers}
    group = {n: {n} for n in codas}  # rows of one coda
    for p in twins:
        a, b = int(p["line"]), int(p["other_line"])
        if a in codas and b in codas:
            union = group[a] | group[b]
            for n in union:
                group[n] = union

    def one_row_each(some):
        some = set(some)
        return {min(group[n] & some, key=lambda x: (x in later, x)) for n in some}

    named = [n for n in codas if codas[n][2]]
    unsure = {n for n in named if len({codas[m][2] for m in group[n]} - {None}) > 1}
    single = cells(one_row_each(named) - unsure, lambda c: c[:3])
    pooled = cells(one_row_each(codas), lambda c: c[:2])
    score = {k: value(v) for k, v in single.items()}
    total = {k: value(v) for k, v in pooled.items()}
    early = [(k, v) for k, v in score.items() if k[0].year <= 2012]
    late = [(k, v) for k, v in score.items() if k[0].year > 2012]
    inside = {}
    for k, v in single.items():
        mine = set().union(*(group[n] for n in v))
        if k[:2] in pooled and len(set(pooled[k[:2]]) - mine) >= 5:
            inside.setdefault(k[:2], []).append(score[k])
    main = st.fmean(by_day(score.items()))
    gap = st.fmean(by_day((k, total[k] - st.fmean(v)) for k, v in inside.items()))
    return single, pooled, score, total, early, late, inside, main, gap


single, pooled, score, total, early, late, inside, main, gap = study(n for n in every if every[n][4] == "1+1+3")
codas_in = sum(map(len, single.values()))
lines = [
    f"One whale {len(single)} cells, {codas_in} codas, {len({k[0] for k in single})} dates, {len({k[2] for k in single})} whales",
    f"{len(pooled)} cells, {sum(map(len, pooled.values()))} codas, {len({k[0] for k in pooled})} dates, {st.fmean(by_day(total.items())):+.4f}",
    f"{len(single)} cells, {codas_in} codas, {len({k[0] for k in single})} dates, {main:+.4f}",
    f"2005-2012 {st.fmean(by_day(early)):+.4f}, 2014-2016 {st.fmean(by_day(late)):+.4f}",
    f"cells below zero {sum(v < 0 for v in score.values())} of {len(score)}",
    f"Matched, {len(inside)} pooled cells on {len({k[0] for k in inside})} dates",
    f"pooled minus one whale {gap:+.4f}",
]
# added after scoring: the 1.25 cut in place of the label, with and without another rhythm
top = max(score, key=score.get)
wide = [n for n in every if every[n][5] > 1.25]
for some in (wide, [n for n in wide if every[n][4] != "5R1"]):
    cut = study(some)
    members = [n for v in cut[0].values() for n in v]
    kinds = [every[n][4] for n in members]
    lines += [
        f"one whale {cut[7]:+.4f}, {len(cut[0])} cells, {len(members)} codas: {', '.join(f'{kinds.count(t)} {t}' for t in ('1+1+3', '5R1', '5-NOISE') if t in kinds)}",
        f"2005-2012 {st.fmean(by_day(cut[4])):+.4f}, 2014-2016 {st.fmean(by_day(cut[5])):+.4f}",
        f"pooled minus one whale {cut[8]:+.4f}",
        f"{cut[2][top]:+.2f} with {len(cut[0][top])} codas",
    ]
result = (HERE / "result.txt").read_text(encoding="utf-8")
for line in lines:
    print("same" if line in result else "DIFFERENT", "·", line)

random.seed(9)
days = by_day(score.items())
draws = sorted(st.fmean(random.choices(days, k=len(days))) for _ in range(20000))
print(f"own draws of dates [{draws[500]:+.3f}, {draws[19499]:+.3f}]")
names = sorted({k[2] for k in score})
draws = sorted(st.fmean(by_day((k, score[k]) for w in random.choices(names, k=len(names)) for k in score if k[2] == w)) for _ in range(20000))
print(f"own draws of whales [{draws[500]:+.3f}, {draws[19499]:+.3f}]")
print(f"highest cell: {top[0]}, whale {top[2]}, {len(single[top])} codas, {score[top]:+.2f}. SD of all cell scores {st.stdev(score.values()):.2f}")
sys.exit(any(line not in result for line in lines))
