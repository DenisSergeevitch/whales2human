"""T-3212. One roster per onset. The next mark is consulted only afterwards."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP))
import lead_placebo as L  # T-865

S = L.SEC
MS = S // 1000
FORK = {"sw078a", "sw085a", "sw090b"}


def read(path, digest=None):
    if digest:
        assert sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


@dataclass(frozen=True)
class Row:
    line: int
    block: tuple
    slot: int
    clicks: tuple
    duplicate: bool = False

    @property
    def t(self):
        return self.clicks[0]

    @property
    def tag(self):
        return self.block[0]

    @property
    def key(self):
        return self.tag, self.t, self.slot


class Inputs:
    def __init__(self, root):
        raw, self.days = L.load(root)
        L.flag_duplicates(raw, self.days)
        self.owner = {}
        self.spans = {}
        wear = read(EXP/"behaviour-labels/deployments.csv",
                    "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
        for tag, day in self.days.items():
            full = "sw"+day[-2:]+"_"+tag[2:]
            m, = [row for row in wear if row["tag"] == full]
            self.spans[tag] = L.t_of(m["on_whale_s"]), L.t_of(m["off_whale_s"])
        self.a, self.b = [], []
        meta = read(root/"S19A/dswp-2014-2016-retagged-maor-2025.csv")
        for w, r in zip(raw, meta, strict=True):
            if w.focal == 1:
                who = int(r["IDN"])
                assert self.owner.setdefault(w.tag, who) == who
                assert r["Whale"] == "1"
            self.a.append(Row(w.line, (w.tag, r["REC"], int(r["Bout"])),
                              int(r["Whale"]), tuple(w.clicks), w.flag))
        source = root/"S01/sperm-whale-dialogues.csv"
        assert sha256(source.read_bytes()).hexdigest() == (
            "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
        for i, r in enumerate(read(source), 2):
            tag = r["REC"][:6]
            clicks = [L.t_of(r["TsTo"])]
            for j in range(1, int(r["nClicks"])):
                gap = L.t_of(r.get(f"ICI{j}") or "0")
                if gap <= 0:
                    break
                clicks.append(clicks[-1]+gap)
            self.b.append(Row(i, (tag, r["REC"]), int(r["Whale"]), tuple(clicks)))
        self.no_one = [r for r in self.b if len(r.clicks) > 1]
        assert FORK == {tag for tag, who in self.owner.items() if who == 5151}


@dataclass(frozen=True)
class Turn:
    x: Row
    r: Row
    o: Row
    day: str
    wearer: int
    counts: tuple
    fresh: bool
    follower: str
    gap: int
    target: str

    @property
    def triple(self):
        return self.x, self.r, self.o

    @property
    def key(self):
        return tuple(z.key for z in self.triple)

    @property
    def clean(self):
        return all(abs(a-b) > MS for u, v in combinations(self.triple, 2)
                   for a in u.clicks for b in v.clicks)


def assemble(d, rows, span=7, label=None):
    blocks = defaultdict(list)
    for z in sorted(rows, key=lambda z: (z.t, z.line)):
        blocks[z.block].append(z)
    times = Counter((z.tag, z.t) for z in rows)
    out, flow = [], Counter()
    for group in blocks.values():
        starts = Counter(z.t for z in group)
        for i, x in enumerate(group):
            t = x.t
            on, off = d.spans[x.tag]
            if times[x.tag, t] != 1:
                flow["tie"] += 1
                continue
            if t-span*S < on or t+4*S >= off:
                flow["bounds"] += 1
                continue
            past = group[:i]
            other = [z for z in past if z.t > t-span*S and z.slot != x.slot]
            last = {z.slot: z for z in other}
            if len(last) != 2:
                flow["others-"+str(len(last))] += 1
                continue
            r, o = sorted(last.values(), key=lambda z: -z.t)
            if starts[r.t] > 1 or starts[o.t] > 1:
                flow["candidate-tie"] += 1
                continue
            counts = tuple(sum(z.slot == v.slot for z in other) for v in (r, o))
            own = [j for j, z in enumerate(past) if z.slot == x.slot]
            follower = "R"
            if own and own[-1]+1 < i:
                y = past[own[-1]+1]
                if starts[y.t] == 1 and y.slot == o.slot:
                    follower = "O"
            # Freeze both candidates before looking for a target.
            gap, target = 4*S, "none"
            if i+1 < len(group) and group[i+1].t <= t+4*S:
                y = group[i+1]
                gap = y.t-t
                target = "tie" if starts[y.t] > 1 else {
                    r.slot: "R", o.slot: "O", x.slot: "X"}.get(y.slot, "fourth")
            out.append(Turn(x, r, o, d.days[x.tag], d.owner.get(x.tag, 0),
                            counts, not own, follower, gap, target))
            flow["kept"] += 1
    if label:
        print(label, "rows, clicks, blocks, tags, days", len(rows),
              sum(len(z.clicks) for z in rows), len(blocks),
              len({z.tag for z in rows}), len({d.days[z.tag] for z in rows}))
        print("flow", sorted(flow.items()))
        print("kept blocks, tags, days, wearers", len({c.x.block for c in out}),
              len({c.x.tag for c in out}), len({c.day for c in out}),
              sorted({c.wearer for c in out}))
    return out


def decide(series, k, mode="ordered"):
    def feature(clock):
        prefix = clock[:k]
        span = prefix[-1]-prefix[0]
        if mode == "span":
            return [span]
        if mode == "sorted":
            return sorted(Q(b-a, span) for a, b in zip(prefix, prefix[1:]))
        return [Q(u-prefix[0], span) for u in prefix[1:-1]]

    x, r, o = map(feature, series)
    def dist(y):
        return sum(abs(a-b) for a, b in zip(x, y, strict=True))
    return "O" if dist(o) < dist(r) else "R"


def stage(c, k=3, lag=100, mode="ordered", early=False, cheat=False, gap=None):
    x, r, o = (row.clicks for row in c.triple)
    if len(x) < k:
        return "short", "R"
    when = x[k-1]+lag*MS
    if not cheat:
        if when >= x[0]+4*S:
            return "deadline", "R"
        if when >= x[0]+(c.gap if gap is None else gap):
            return "late", "R"
        cutoff = x[0]-1 if early else when
        r, o = [[t for t in clock if t <= cutoff] for clock in (r, o)]
    if min(len(r), len(o)) < k:
        return "prior", "R"
    return "ok", decide((x, r, o), k, mode)


def test_clocks(turns):
    count = 0
    for c in turns:
        for k in (3, 5):
            st, y = stage(c, k)
            if st == "ok":
                when = c.x.clicks[k-1]+100*MS
                assert stage(c, k, gap=when-c.x.t) == ("late", "R")
                masked = [[u for u in z.clicks if u <= when] for z in c.triple]
                assert decide(masked, k) == y
                count += 1
    print("pass: truncated and exact-time checks", count)
