"""Reweight published date summaries only. Run inside the repository."""
import datetime
import itertools
import subprocess
import sys
from fractions import Fraction as F

REV = "134c8a46e5189ab56f957459d065f6b47d9ef5fd"


def read(page):
    return subprocess.check_output(
        ["git", "show", f"{REV}:theories/{page}.md"], text=True
    ).splitlines()


def recover(rate, n):
    value = F(rate) * n
    assert abs(value - round(value)) <= F(n, 20000)
    return round(value)


def mean(values):
    values = list(values)
    return sum(values) / len(values)


# Pair suffixes in #3241, also in #2470. Keep the date as the join unit.
panel = {"14119": "ab", "15061": "bc", "15078": "ab",
         "15090": "ab", "15091": "ab"}
shared, named = set(), set()
for line in read("failed/click-motion"):
    if line.startswith(("| 119 |", "| 061 |", "| 090 |", "| 091 |")):
        day, marks, names = [s.strip() for s in line.split("|")[1:4]]
        key, = [k for k in panel if k.endswith(day)]
        shared.add(key)
        if set(names.split(", ")) & set(panel[key]):
            named.add(key)
assert len(shared) == 4 and len(named) == 3

rows = {}
for line in read("current/double-jolt"):
    if not line.startswith("| 20"):
        continue
    date, size, a, b, delta, early = map(str.strip, line.split("|")[1:7])
    key = datetime.date.fromisoformat(date).strftime("%y%j")
    n = int(size)
    x, y, d, z = [recover(r, n) for r in (a, b, delta, early)]
    assert key not in rows and x - y == d
    group = {"15091": "15090", "15100": "15097"}.get(key, key)
    rows[key] = (group, n, x, y, z)
assert len(rows) == 11 and panel.keys() <= rows.keys()


def score(keys):
    group_ids = sorted({rows[k][0] for k in keys})
    total, x, y, early = [sum(rows[k][i] for k in keys) for i in range(1, 5)]
    effects = []
    for g in group_ids:
        group = [rows[k] for k in keys if rows[k][0] == g]
        effects.append((mean(F(a-b, n) for _, n, a, b, _ in group),
                        mean(F(z, n) for _, n, _, _, z in group)))
    grouped, before = map(mean, zip(*effects))
    return (len(keys), len(group_ids), total, x, y, F(x-y, total), grouped,
            F(early, total), before, grouped * len(group_ids) / 9)


all_days = set(rows)
assert score(all_days)[1:5] == (9, 54, 22, 16)
print("panel,omit_yyddd,dates,groups,pairs,double,normal,pooled,grouped,"
      "early_pooled,early_grouped,original_contribution")
for label, keys in [("all", all_days), ("paired", set(panel)),
                    ("outside", all_days - panel.keys()),
                    ("shared", shared), ("named", named)]:
    for omit in [""] + sorted({rows[k][0] for k in keys}):
        stats = score({k for k in keys if rows[k][0] != omit})
        print(label, omit, *stats[:5], *(f"{float(v):.6f}" for v in stats[5:]), sep=",")

groups = sorted({row[0] for row in rows.values()})
reference = score(set(panel))[6]
comparisons = [score({k for k in rows if rows[k][0] in subset})[6]
               for subset in itertools.combinations(groups, 4)]
print("Four-group subsets at or below paired mean:",
      sum(x <= reference for x in comparisons), "/", len(comparisons), file=sys.stderr)
