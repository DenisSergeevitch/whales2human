"""T03. Rebuild the #501 opportunity graph in 100 ns ticks. Python >=3.10."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import median
from typing import NamedTuple

SEC = 10_000_000
MS = SEC//1000
EARLY = "106a 114b 119a 061b 078a 085a 090a".split()
LATE = "091b 097a 100b 115b 133b 134a".split()
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


class Call(NamedTuple):
    row: int
    rec: str
    start: int
    gaps: tuple
    wearer: bool

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def end(self):
        return self.start+sum(self.gaps)


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        yield from enumerate(csv.DictReader(stream), 2)


def ticks(x):
    return round(Decimal(x)*SEC)


def decode(i, r, wearer):
    gaps = tuple(ticks(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"])))
    return Call(i, r["REC"], ticks(r["TsTo"]), gaps, wearer)


def sources(root):
    calls, blocks = [], defaultdict(list)
    other, retags, units = defaultdict(list), defaultdict(list), defaultdict(set)
    for i, r in read(root/"S01/sperm-whale-dialogues.csv", S01):
        x = decode(i, r, r["Whale"] == "1")
        calls.append(x)
        blocks[x.rec].append(x)
        other[x.tag[:3], len(x.gaps)].append(x)
    for i, r in read(root/"S19A/dswp-2014-2016-retagged-maor-2025.csv", S19):
        if r["Focal"] not in {"0.0", "1.0"}:
            continue
        if int(r["nClicks"]) > 41:
            continue  # S01 uses at most 28 intervals
        x = decode(i, r, r["Focal"] == "1.0")
        retags[x.tag, len(x.gaps)].append(x)
        if x.wearer:
            units[x.tag].add(r["Unit"])

    def close(x, y, tolerance):
        return all(abs(a-b) <= tolerance for a, b in zip(x.gaps, y.gaps))

    audit, trusted = Counter(), {}
    for x in calls:
        if x.tag not in EARLY+LATE:
            continue
        audit["selected"] += 1
        if any(y.tag != x.tag and close(x, y, 2*MS) for y in other[x.tag[:3], len(x.gaps)]):
            audit["duplicate"] += 1
            continue
        ok = [y for y in retags[x.tag, len(x.gaps)]
              if abs(y.start-x.start) <= 10*MS and close(x, y, MS)]
        if len(ok) != 1 or ok[0].wearer != x.wearer:
            audit["agreement"] += 1
            continue
        trusted[x.row] = x
    print("calls", len(calls), "eligible", len(trusted), dict(audit))
    return blocks, trusted, units


def pace2(x):
    """Twice median, to retain half ticks."""
    g = x.gaps[:8]
    if len(g) != 8 or min(g) < 15*MS or max(g[:2]) > 230*MS:
        return
    k = 1 if g[1] > g[0] else 0
    p = int(2*median(g[k+1:k+7] if g[k] >= 100*MS else g[:6]))
    if 60*MS <= p <= 120*MS:
        return p


class Edge(NamedTuple):
    tag: str
    unit: str
    alarm: int
    peer: int
    click: int
    same_rec: bool
    cost: int
    a: int
    b: int
    switch: int

    @property
    def wait(self):
        return self.b-self.a

    @property
    def key(self):
        return self.alarm, self.peer


def graph(root):
    blocks, valid, units = sources(root)
    pace = {i: pace2(c) for i, c in valid.items() if pace2(c) is not None}
    rows = [valid[i] for i in pace]

    def observe(x, k):
        t = x.start+sum(x.gaps[:k])
        block = blocks[x.rec]
        if max(y.end for y in block) < t+2*SEC:
            return "edge"
        if any(y.wearer != x.wearer and y.start <= t <= y.end for y in block):
            return "ongoing"
        later = sorted((y.start-t, y.row) for y in block if t < y.start <= t+2*SEC)
        opposite = next(((s, i) for s, i in later if side[i] != x.wearer), None)
        if opposite and opposite[1] not in valid:
            return "uncertain"
        # #510 screening can only be inferred on this specific panel after
        # checking the first successor separately on both arms of each edge.
        ok = not later or (later[0][1] in valid and (len(later) == 1 or later[0][0] != later[1][0]))
        switch = int(bool(opposite and later[0] == opposite))
        return (opposite[0] if opposite else 2*SEC), switch, ok

    side = {c.row: c.wearer for group in blocks.values() for c in group}
    edges, greedy, used = [], [], set()
    counts = {"early": Counter(), "late": Counter()}
    for x in rows:
        c = counts["early" if x.tag in EARLY else "late"]
        c["openings"] += 1
        k = next((j+1 for j in range(7, len(x.gaps)) if x.gaps[j] >= 100*MS), None)
        if not k:
            continue
        c["alarms"] += 1
        obs = observe(x, k)
        if x.row in used:
            c["already peer"] += 1
        elif isinstance(obs, str):
            c[obs] += 1
        if isinstance(obs, str):
            continue
        choices = []
        for y in rows:
            if (x.tag, x.wearer) != (y.tag, y.wearer):
                continue
            if len(y.gaps) < k or max(y.gaps[7:k]) >= 100*MS:
                continue
            dt = abs(sum(x.gaps[:k-1])-sum(y.gaps[:k-1]))
            dp2 = abs(pace[x.row]-pace[y.row])
            if dt > 100*MS or dp2 > 20*MS:
                continue
            alt = observe(y, k)
            if isinstance(alt, str):
                continue
            assert obs[2] and alt[2] and len(units[x.tag]) == 1
            e = Edge(x.tag, next(iter(units[x.tag])), x.row, y.row, k+1, x.rec == y.rec,
                     dt+2*dp2, obs[0], alt[0], obs[1]-alt[1])
            edges.append(e)
            if y.row not in used:
                choices.append(e)
        if x.row not in used:
            if not choices:
                c["no peer"] += 1
                continue
            e = min(choices, key=lambda e: (e.cost, e.peer))
            greedy.append(e)
            c["pairs"] += 1
            used.update(e.key)
    print({key: dict(c) for key, c in counts.items()})
    assert not any(e.tag in LATE for e in edges)
    assert len({e.key for e in edges}) == len(edges)
    return edges, greedy


if __name__ == "__main__":
    import sys
    edges, greedy = graph(Path(sys.argv[1]))
    print(len(edges), len(greedy), [(e.key, e.wait/MS) for e in greedy])
