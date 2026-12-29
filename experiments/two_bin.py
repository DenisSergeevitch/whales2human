"""Two-bin forecast. Build nominations and donor neighborhoods before scoring."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
import runpy
import sys
from typing import NamedTuple


MS = 10**18
UNIT = 500 * MS
FIRST = "106a 114b 119a 061b 078a 085a 090b".split()
END = {tag: (t-30)*1000*MS for tag, t in zip(FIRST, (30655,23390,33470,26830,35600,34260,32485))}
LATER = "091a 097a 100a 103a 115b 133a 134a".split()
MAY = ["140b", "143a"]
PANELS = {"earlier": FIRST, "later": LATER, "May": MAY, "May-alt": ["140a", "143a"]}
for a, b in (("b", "a"), ("a", "b"), ("b", "b")):
    PANELS[a+b] = ["091"+a, "097a", "100"+b] + LATER[3:]


def ticks(seconds):
    x = Decimal(str(seconds or 0)) * (1000*MS)
    if not x.is_finite():
        return 0
    assert x == int(x)
    return int(x)


def read(root):
    """Fixed numeric sheet reader and release tables only."""
    lib = Path(__file__).with_name("burst_input.py")
    digest = "6d3024d4c1286accfd717e5d11deb7fa92abad295d91fa4a39c1dba7f4b06c26"
    if (not __debug__ or lib.is_symlink() or lib.stat().st_size > 100_000
            or sha256(lib.read_bytes()).hexdigest() != digest):
        raise ValueError("Check interpreter and reader")
    api = runpy.run_path(str(lib))
    # Pin only the 29 rows read below. Other studies can extend the manifest.
    names = api["manifest"]("inputs.sha256", {
        "S01/sperm-whale-dialogues.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv",
        *("S04/" + stem + ".xls" for stem in api["FILES"])},
        "7c0737943680b0745d6747b26b7516267ce4f155821cf188bc165861ceba996c")

    def csv(name, path=None):
        data = api["checked"](root / (path or name), names[name])
        return DictReader(data.decode("utf-8-sig").splitlines())

    segments, keys = defaultdict(dict), defaultdict(set)
    for r in csv("S01/sperm-whale-dialogues.csv"):
        if r["REC"].startswith("sw061b"):
            keys[ticks(r["TsTo"])].add(r["REC"])
    restored = 0
    for line, r in enumerate(csv("S19A/dswp-2014-2016-retagged-maor-2025.csv", "S19A/retagged.csv"), 2):
        tag = r["Tag"][2:]
        if tag == "133b":
            continue
        onset = ticks(r["TsTo"])
        rec = r["REC"]
        if rec == "sw061b00":
            rec, = keys[onset]
            restored += 1
        gaps = []
        for j in range(1, min(int(r["nClicks"]), 41)):
            gap = ticks(r["ICI"+str(j)])
            if gap <= 0:
                break
            gaps.append(gap)
        assert r["Focal"] in ("0.0", "1.0")
        segments[tag, rec][line] = int(float(r["Focal"])), tuple(accumulate(gaps, initial=onset))
    assert restored == 838

    for stem in api["FILES"]:
        path = "S04/" + stem + ".xls"
        raw = api["checked"](root / path, names[path])
        cells = api["cells"](api["workbook"](raw))
        if stem in api["OMIT"] or not all(v.get(1) in (0, 1) for v in cells.values()):
            continue
        for line, v in cells.items():
            seq = []
            for j in range(4, 4+int(v[0])):
                if j not in v:
                    break
                t = ticks(v[j])
                if seq and t <= seq[-1]:
                    break
                seq.append(t)
            assert seq
            segments[stem[2:6], stem][line+1] = int(v[1]), tuple(seq)
    return segments


def valid(seq):
    return all(15*MS <= b-a <= UNIT for a, b in pairwise(seq))


def profile(seq):
    """Pre-scale so each distance component saturates at UNIT."""
    gaps = [b-a for a, b in pairwise(seq)]
    missing = -UNIT
    return (min(len(seq), 7) * (UNIT//2), (seq[-1]-seq[0])*2,
            gaps[0]*10 if gaps else missing, gaps[-1]*10 if gaps else missing,
            gaps[-2]*10 if len(gaps) >= 2 else missing)


class Issue(NamedTuple):
    key: tuple       # tag, segment, B line, one-based B rank
    anchor: tuple    # A line and one-based A rank
    time: int
    vector: tuple
    count: int
    early: int       # -1 for no continuation
    b_first: bool

    @property
    def tag(self):
        return self.key[0]

    @property
    def present(self):
        return int(self.count > 0)


def nominate(rows, tag, rec, lag, confirm=False):
    """Only prefix-derived state. Keep each kind of exclusion."""
    losses = Counter()
    marks = [[], []]
    starts = [[], []]
    for i, (role, seq) in rows.items():
        starts[role].append(seq[0])
        marks[role].extend((t, i, j) for j, t in enumerate(seq, 1))
    for group in starts + marks:
        group.sort()
    outside, inside = marks
    repeated = Counter(t for t, _, _ in inside)
    out = []
    for t, b, j in inside:
        if j == 1:
            continue
        losses["attempts"] += 1
        prefix = rows[b][1][:j]
        if tag in END and t+UNIT > END[tag]:
            losses["release"] += 1
            continue
        if repeated[t] != 1 or not valid(prefix):
            losses["ambiguous_or_bad_B"] += 1
            continue
        s = t-lag*MS
        idx = bisect_left(outside, (s+1,)) - 1
        if idx < 0 or outside[idx][0] < s-300*MS:
            losses["absent"] += 1
            continue
        when, a, r = outside[idx]
        left = rows[a][1][:r]
        if (idx and outside[idx-1][0] == when) or not valid(left):
            losses["ambiguous_or_bad_A"] += 1
            continue
        counts = tuple((bisect_right(v, s)-bisect_right(v, s-2000*MS)) * (UNIT//2)
                       for v in starts)
        vector = profile(prefix) + profile(left) + ((s-when)*5,) + counts
        seq = rows[a][1]
        m = bisect_right(seq, s+200*MS) - r
        x = int(seq[r] <= s+100*MS) if m else -1
        out.append(Issue((tag, rec, b, j), (a, r), t, vector, m, x, prefix[0] < left[0]))
        if confirm:
            # Fresh clipped histories. Reconstruct the winner and both reveal bins.
            clipped = {i: (role, chain[:bisect_right(chain, t if role else s)])
                       for i, (role, chain) in rows.items()}
            a_marks = [(v, i, k) for i, (role, chain) in clipped.items() if not role
                       for k, v in enumerate(chain, 1) if s-300*MS <= v <= s]
            assert max(a_marks) == (when, a, r)
            assert sum(v == when for v, _, _ in a_marks) == 1 and clipped[b][1] == prefix
            reveal = [v for v in seq if s < v <= s+200*MS]
            assert len(reveal) == m and (int(reveal[0] <= s+100*MS) if reveal else -1) == x
            assert counts == tuple(sum(role == k and bool(z) and s-2000*MS < z[0] <= s
                                       for role, z in clipped.values()) * (UNIT//2) for k in (0, 1))
    rejected = sum(v for k, v in losses.items() if k != "attempts")
    assert len(out) + rejected == losses["attempts"]
    return out, losses


def roster(groups, lag=250):
    result, totals = [], defaultdict(Counter)
    selected = set().union(*PANELS.values())
    for (tag, rec), rows in sorted(groups.items()):
        if tag in selected:
            cases, lost = nominate(rows, tag, rec, lag, True)
            result.extend(cases)
            totals[tag].update(lost)
    return result, totals


def select(cases, mode):
    seen = set()
    for c in cases:
        k = c.key[:2]+c.anchor if mode == "first-A" else c.key[:3]
        if k not in seen:
            yield c
            seen.add(k)


def distance(x, y):
    return sum(min(UNIT, abs(i-j)) for i, j in zip(x, y))


def neighbors(pool, mode):
    """No outcome is accessed here. Cache earlier donor distances by query."""
    def stratum(c):
        return 0 if mode == "B" else min(c.count, 2) if mode == "density" else c.present

    def features(c):
        return c.vector[:5] if mode == "B" else c.vector

    data = defaultdict(list)
    for c in sorted(pool, key=lambda a: a.key):
        if c.tag in FIRST:
            data[stratum(c)].append((features(c), c))

    def predict(q):
        v = features(q)
        options = [(distance(v, u), d) for u, d in data[stratum(q)] if d.tag != q.tag]
        options.sort(key=lambda pair: pair[0])  # stable, already in key order
        return [d for _, d in options[:40]]
    return predict


def census(cases, losses, mode):
    get = neighbors(cases, mode)
    depth = {c.key: get(c) for c in cases}
    for tag in sorted(set().union(*PANELS.values())):
        block = [c for c in cases if c.tag == tag]
        hist = Counter(c.early for c in block)
        coverage = [depth[c.key] for c in block if c.present]
        calls = [len({c.key[:3] for c in block if c.early == x}) for x in (1, 0)]
        print(mode, tag, dict(sorted(losses[tag].items())), len(block),
              len({c.key[:3] for c in block}), len({c.key[1] for c in block}),
              len({(c.key[1], c.anchor) for c in block}), hist[-1], hist[1], hist[0],
              *calls, min((len(depth[c.key]) for c in block), default=0),
              sum(len({v.early for v in ds}) == 2 for ds in coverage))
    for name, tags in PANELS.items():
        sub = [c for c in cases if c.tag in tags]
        print(mode, name, len(sub), "B calls", len({c.key[:3] for c in sub}),
              "anchors", len({(c.key[:2], c.anchor) for c in sub}),
              "timing", sorted(Counter(c.early for c in sub).items()))


def self_test():
    def stream(a, extra=(), suffix=()):
        records = {1: (1, tuple(v*MS for v in (-400, 0, *suffix))),
                   2: (0, tuple(v*MS for v in a))}
        records.update({i: (0, tuple(v*MS for v in marks)) for i, marks in enumerate(extra, 3)})
        return [c for c in nominate(records, "mock", "x", 250, True)[0] if c.time == 0]
    assert stream([-510, -250, -150, -50], [[-260]])[0].anchor == (2, 2)
    assert not stream([-250], [[-250]])
    assert not stream([-260, -250], [[-280]])
    a, = stream([-250, -150])
    b, = stream([-250, -50])
    assert (a.early, b.early) == (1, 0) and a._replace(early=0) == b
    assert stream([-250, -150, -49], suffix=[230]) == [a]
    assert stream([-550])[0].early == -1 and not stream([-551])
    donors = [a._replace(key=("106a", "r", i, 2)) for i in reversed(range(45))]
    get = neighbors(donors, "main")
    assert get(a) == get(b) and [d.key[2] for d in get(b)] == list(range(40))


if __name__ == "__main__":
    self_test()
    data = read(Path(sys.argv[1]))
    print("issues B-calls segments A-marks absent early late early-B late-B min-donors mixed")
    for lag in (250, 650):
        queries, lost = roster(data, lag)
        census(queries, lost, "main" if lag == 250 else "stale")
