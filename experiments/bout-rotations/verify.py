"""Direct enumeration from the S19A table and published --who block."""
import csv
import re
import sys
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import mean


def pinned(name, digest):
    path = Path(name)
    assert path.stat().st_size < 3000000
    data = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(data).hexdigest() == digest
    return data.decode().splitlines()


source = pinned(sys.argv[1], "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
published = pinned(sys.argv[2], "875af1df65b5039fa59bf122712987248c669f2b8d8e590cb3be0f81af530216")
roster = {}
for line in published:
    if line.startswith("the second listener"):
        break
    hit = re.search(r"(sw\w+) (\w+): (\d+) codas, (\d+) exchanges", line)
    if hit:
        tag, name, size, blocks = hit.groups()
        roster[tag] = name, int(size), int(blocks)
assert len(roster) == 14
rows = list(csv.DictReader(source))
assert len(rows) == 3933


def select(tag, rounded):
    ix = sorted((i for i, r in enumerate(rows) if r["Tag"] == tag),
                key=lambda i: float(rows[i]["TsTo"]))
    times = [float(rows[i]["TsTo"]) for i in ix]
    starts = [0]
    for j in range(1, len(ix)):
        delta = times[j] - times[j-1]
        if (round(delta, 6) if rounded else delta) >= .010:
            starts.append(j)
    cuts = [0] + [k for k in range(1, len(starts))
                  if times[starts[k]] - times[starts[k-1]] > 60] + [len(starts)]
    groups = []
    for a, b in zip(cuts, cuts[1:]):
        heard = []
        for j in starts[a:b]:
            r = rows[ix[j]]
            if int(r["Whale"]) != 1 and float(r["Focal"] or 0) != 1:
                heard.append(ix[j])
        if len(heard) >= 5:
            groups.append(heard)
    return groups


listeners = {}
locked = exposed = remaining = pieces = 0
results = {}
for tag, (name, count, number) in roster.items():
    groups = select(tag, False)
    assert groups == select(tag, True)
    assert len(groups) == number and sum(map(len, groups)) == count
    cross = Fraction(0)
    for indices in groups:
        seq = [rows[i]["Bout"] for i in indices]
        moves = [sum(x != y for x, y in zip(seq, seq[s:]+seq[:s])) for s in range(len(seq))]
        cross += Fraction(sum(moves), len(seq))
        if max(moves):
            exposed += len(seq)
            locked += moves.count(0) == 1
        for _, run in groupby(seq):
            n = len(list(run))
            if n >= 5:
                remaining += n
                pieces += 1
    results[tag] = count, cross
    n, x = listeners.get(name, (0, 0))
    listeners[name] = n+count, x+cross
    print(tag, count, number, f"{float(cross):.4f}")
print("identity only, exposed, retained, pieces", locked, exposed, remaining, pieces)
for omit in (None, "sw061b"):
    n, x = map(sum, zip(*(v for t, v in results.items() if t != omit)))
    print("omit", omit, n, f"{float(x):.4f}", f"{float(x/n):.6f}")
print("listeners", len(listeners), f"{float(mean(x/n for n,x in listeners.values())):.6f}")
