"""Independent recount from the plan at 6e656c626. Run with S01.csv S19A.csv."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
from pathlib import Path


def source(path, digest):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError("Input checksum mismatch")
    return csv.DictReader(data.decode().splitlines())


dialogue, labels = sys.argv[1:]
marks = []
for row in source(labels, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
    if row["Tag"] == "sw061b":
        marks.append((D(row["TsTo"]), int(row["Bout"])))

tags = "106a 114b 119b 061b 078a 085a 090b".split()
files = defaultdict(list)
veto = defaultdict(list)
dialogues = source(dialogue, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
for i, row in enumerate(dialogues, 2):
    rec = row["REC"]
    tag = rec[2:6]
    if tag[:3] not in {t[:3] for t in tags}:
        continue
    gaps = tuple(D(row[f"ICI{j}"]) for j in range(1, int(row["nClicks"])))
    focal = row["Whale"] == "1"
    if tag in tags:
        files[rec].append((D(row["TsTo"]), i, focal, gaps))
    elif focal and gaps:
        veto[tag[:3], len(gaps)].append(gaps)


def credited(day, gaps):
    return not any(all(abs(x-y) <= D(".002") for x, y in zip(gaps, other))
                   for other in veto[day, len(gaps)])


bout = {}
far = set()
ties = 0
for rec, calls in files.items():
    calls.sort()
    for t, i, *_ in calls:
        bout[i] = 0
        if rec in ("sw061b002", "sw061b003", "sw061b004"):
            nearest = min(abs(t-s) for s, _ in marks)
            choices = {b for s, b in marks if abs(t-s) == nearest}
            bout[i] = min(choices)
            ties += len(choices) > 1
            if nearest > D(".002"):
                far.add(i)
print("Across-bout ties, distant labels:", ties, len(far))


def cases(rebuild):
    result = []
    for rec, calls in files.items():
        day = rec[2:5]
        streams = defaultdict(list)
        for call in calls:
            streams[bout[call[1]] if rebuild else 0].append(call)
        for stream in streams.values():
            counts = Counter(c[0] for c in stream)
            bs = [j for j, c in enumerate(stream) if c[2]]
            for left, right in pairwise(bs):
                if right == left + 1:
                    continue
                start, _, _, first = stream[left]
                t, i, _, gaps = stream[left+1]
                end, _, _, last = stream[right]
                if not (0 < t-start <= 8 and 0 < end-t <= 8):
                    continue
                if len(gaps) < 4 or sum(gaps[:4]) > 1:
                    continue
                if any(counts[x] > 1 for x in (start, t, end)):
                    continue
                if credited(day, first) and credited(day, last):
                    cell = (t-start < 2, sum(t-8 <= s < t for s, *_ in stream) < 3)
                    result.append((rec, cell, t, i, sum(gaps[:4]), end-t))
    return result


def distribution(costs, flags, rotate):
    if rotate:
        return Counter(sum(pair[f] for pair, f in zip(costs, flags[k:]+flags[:k]))
                       for k in range(len(flags)))
    # Retain assignment counts by number of fast flags spent and exact score.
    states = Counter({(0, F(0)): 1})
    quota = sum(flags)
    for pair in costs:
        nxt = Counter()
        for (used, score), ways in states.items():
            for f, gain in enumerate(pair):
                if used+f <= quota:
                    nxt[used+f, score+gain] += ways
        states = nxt
    return Counter({s: w for (u, s), w in states.items() if u == quota})


def audit(rows, mode, omit=None):
    rows = [r for r in rows if r[0][2:5] != omit]
    groups = defaultdict(list)
    sizes = Counter(r[0][2:5] for r in rows)
    for rec, cell, t, i, opening, lag in rows:
        label = 0 if mode == "REC" else bout[i]
        if mode == "strict" and i in far:
            label = -i-1
        groups[rec, cell, label].append((t, i, opening < D(".5"), lag <= 3))

    observed = F(0)
    law = Counter({F(0): 1})
    support = Counter()
    for (rec, cell, label), group in groups.items():
        day = rec[2:5]
        train = [lag <= 3 for r, h, *_, lag in rows if r[2:5] != day and h == cell]
        p = F(1 + sum(train), 2 + len(train))
        costs, flags = [], []
        for _, _, fast, y in sorted(group):
            pair = []
            for delta in (-F(1, 10), F(1, 10)):
                q = max(0, min(1, p + delta))
                pair.append(((p-y)**2 - (q-y)**2) / (sizes[day]*len(sizes)))
            costs.append(pair)
            flags.append(fast)
            observed += pair[fast]
        local = distribution(costs, flags, mode == "rotate")
        if len(local) > 1:
            support[day] += len(group)
        combined = Counter()
        for a, n in law.items():
            for b, m in local.items():
                combined[a+b] += n*m
        law = combined
    tail = F(sum(w for s, w in law.items() if s >= observed), law.total())
    floor = F(law[max(law)], law.total())
    if omit:
        print("Omit", omit, mode, tail, "floor", floor)
        return
    print(mode, "gain", float(observed), "tail", tail, float(tail),
          "floor", floor, "variable rows", dict(support))


fixed = cases(False)
rebuilt = cases(True)
print("Triples with changed membership or history (symmetric difference):",
      len(set(fixed) ^ set(rebuilt)))
for rebuild, triples in enumerate((fixed, rebuilt)):
    scored = [r for r in triples if r[-1] > 1]
    print("Rebuilt" if rebuild else "Fixed", "triples, by A5, by .5, both, scored, distant scored")
    print(len(triples), sum(d <= a for *_, a, d in triples), sum(d <= D(".5") for *_, d in triples),
          sum(d <= min(a, D(".5")) for *_, a, d in triples), len(scored), sum(r[3] in far for r in scored))
    for tag in tags:
        sample = [r for r in scored if r[0][2:6] == tag]
        print(tag, len(sample), sum(r[-2] < D(".5") for r in sample), sum(r[-1] <= 3 for r in sample))
    for mode in ("bout", "rotate") if rebuild else ("REC", "bout", "strict", "rotate"):
        audit(scored, mode)
    if not rebuild:
        for day in sorted({r[0][2:5] for r in scored}):
            for mode in ("REC", "bout"):
                audit(scored, mode, day)
