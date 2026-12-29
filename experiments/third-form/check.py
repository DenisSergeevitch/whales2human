"""Recount the original issues, returns and movable switches independently."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import pairwise
from pathlib import Path


def load(name, sha):
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == sha
    with open(name, encoding="utf-8-sig") as src:
        return list(csv.DictReader(src))


def timing(value):
    return Decimal(value or 0).quantize(Decimal("0.000001"))


source = load(sys.argv[1], "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
bounds = load(
    "experiments/behaviour-labels/deployments.csv",
    "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
)
pairs = load(
    "tools/coda-pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
)
omit = set()
for p in pairs:
    if p["table"] == "S19A":
        pair = int(p["line"]), int(p["other_line"])
        if all(source[k - 2]["Focal"] == "1.0" for k in pair):
            omit.update(pair)

tags = [
    "106a",
    "114b",
    "119b",
    "061b",
    "078a",
    "085a",
    "090b",
    "091b",
    "097a",
    "100b",
    "103a",
    "115b",
    "133a",
    "134a",
]
groups = defaultdict(list)
start, end, role, form, gaps, times = {}, {}, {}, {}, {}, {}
good = set()
for k, r in enumerate(source, 2):
    tag = r["Tag"][2:]
    if tag not in tags:
        continue
    bound = next(b for b in bounds if b["tag"].endswith(tag))
    s = start[k] = timing(r["TsTo"])
    part = 0 if tag != "061b" or s < 15000 else 1 if s < 24000 else 2
    groups[tag, r["Bout"], r["REC"], part].append(k)
    role[k], form[k] = r["Whale"], r["guy_coda_type"].strip()
    n = int(r["nClicks"])
    times[k] = [s]
    gaps[k] = []
    for j in range(1, min(n, 41)):
        d = timing(r["ICI" + str(j)])
        gaps[k].append(d)
        times[k].append(times[k][-1] + d)
    end[k] = times[k][-1]
    if (
        k not in omit
        and 2 <= n <= 41
        and form[k]
        and "NOISE" not in form[k].upper()
        and min(gaps[k]) >= timing(".015")
        and max(gaps[k]) <= timing(".6")
        and int(bound["on_whale_s"]) <= s
        and end[k] <= int(bound["off_whale_s"])
    ):
        good.add(k)


def clear(i, indices):
    eps = Decimal(".002")
    for j in indices:
        if i == j:
            continue
        if (
            abs(start[i] - start[j]) <= 2
            and len(gaps[i]) == len(gaps[j])
            and max(abs(x - y) for x, y in zip(gaps[i], gaps[j])) <= eps
        ):
            return False
        if (
            start[j] - eps <= end[i]
            and start[i] - eps <= end[j]
            and min(abs(x - y) for x in times[i] for y in times[j]) <= eps
        ):
            return False
    return True


def follows(i, j):
    return i in good and j in good and start[j] - start[i] <= 15 and start[j] > end[i]


actual = []
habits = defaultdict(list)
for key, ids in groups.items():
    ids.sort(key=start.get)
    history = defaultdict(list)
    for pos, v in enumerate(ids):
        a = history[role[v]][:]
        history[role[v]].append(v)
        if not a or not pos:
            continue
        u = ids[pos - 1]
        b = history[role[u]]
        if len(b) < 2 or role[u] == role[v] or form[u] == form[v]:
            continue
        q, w = b[-2], a[-1]
        if not follows(q, u) or not follows(w, v) or form[q] != form[u]:
            continue
        if start[v] - start[u] > 10 or max(map(end.get, ids[:pos])) >= start[v]:
            continue
        t = end[v] + Decimal(".6")
        later = ids[pos + 1 :]
        if later and start[later[0]] < t:
            continue
        if not all(clear(k, ids[: pos + 1]) for k in (q, u, w, v)):
            continue
        switch = int(form[v] != form[w])
        x = next((k for k in later if role[k] == role[u] and start[k] <= t + 10), 0)
        if not x:
            label = "edge" if start[ids[-1]] < t + 10 else "gap"
        elif x not in good or not clear(x, ids):
            label = "unclear"
        else:
            label = {form[u]: "keep", form[v]: "copy"}.get(form[x], "third")
            if switch:
                changes = [form[i] == form[j] for i, j in pairwise(a) if follows(i, j)]
                habits[key, role[u], role[v]].append(Fraction(sum(changes) + 1, len(changes) + 2))
        actual.append((q, u, w, v, x, switch, label))

expected = []
for line in Path(__file__).with_name("result.txt").read_text().splitlines():
    if line.startswith("case "):
        fields = line.split()
        expected.append((*map(int, fields[1:-1]), fields[-1]))
assert sorted(expected) == sorted(actual)
print(len(actual), "issues agree", Counter(r[-2:] for r in actual))
print(
    len(habits), "switch cells", sum(len(h) for h in habits.values() if len(set(h)) > 1), "movable"
)
print(
    "thirds equal to earlier A:",
    [x for _, _, w, _, x, _, y in actual if y == "third" and form[x] == form[w]],
)
print(
    "switch and third (line, B role, A role, W match):",
    [
        (x, role[u], role[v], form[w] == form[x])
        for _, u, w, v, x, s, y in actual
        if s and y == "third"
    ],
)
