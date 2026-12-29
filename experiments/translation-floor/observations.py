"""Independently read the T-3495 sample. Durations and distances in SI units."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

from scipy.io import loadmat

# The T-3435 map has intercept in ms in the original implementation.
OFFSET = F(29786908090383526662348837183541179206057099, 20545125743756161823323224537000000000) / 1000
RATE = F(205450067768625183022964074073, 205451257437561618233232245370)
CLOCK = ((F(0), F(1)), (OFFSET, RATE))
TOL = F(1, 2000)
TAGS = ("sw090a", "sw090b")
TABLES = {
    "s19a.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "pairs3074.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}
DEPTHS = {
    "sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
}


def inputs(path, source):
    for name, digest in source.items():
        p = path / name
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        yield p


@dataclass(frozen=True)
class Mark:
    line: int
    index: int
    t: F
    side: int

    def when(self, shift=F(0)):
        b, q = CLOCK[self.side]
        return b + q * (self.t + shift)


@dataclass(frozen=True)
class Pair:
    a: Mark
    b: Mark
    credited: bool

    def ends(self, error=TOL):
        return self.a.when(-error), self.b.when(error)


def records(p):
    with p.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def marks(row, line, side):
    t = F(row["TsTo"])
    out = [Mark(line, 0, t, side)]
    for j in range(1, int(row["nClicks"])):
        try:
            gap = F(row.get(f"ICI{j}") or "0")
        except (ValueError, ZeroDivisionError):
            break
        if gap <= 0:
            break
        t += gap
        out.append(Mark(line, j, t, side))
    return out


def allowed(m, near):
    return not any(x.line != m.line and abs(m.t - x.t) <= F(1, 1000) for x in near)


def read(data, show=False, rejected=None):
    first, second = inputs(data, TABLES)
    table = {j: r for j, r in enumerate(records(first), 2) if r["Tag"] in TAGS}
    clicks = {j: marks(r, j, TAGS.index(r["Tag"])) for j, r in table.items()}
    bins = defaultdict(list)
    for seq in clicks.values():
        for point in seq:
            bins[point.side, int(1000 * point.t)].append(point)

    def isolated(m):
        k = int(m.t * 1000)
        return all(allowed(m, bins[m.side, i]) for i in [k - 1, k, k + 1])

    links = []
    for row in records(second):
        if row["table"] != "S19A" or {row["tag"], row["other_tag"]} != set(TAGS):
            continue
        i, j = int(row["line"]), int(row["other_line"])
        links.append((i, j) if row["tag"] == TAGS[0] else (j, i))
    num = Counter(i for edge in links for i in edge)

    def group(j):
        return tuple(table[j][k] for k in ("Tag", "REC", "Bout"))

    keep = [
        (i, j)
        for i, j in sorted(links)
        if num[i] == num[j] == 1 and group(i) == group(2173) and group(j) == group(2460)
    ]
    assert len(keep) == 42 and [sum(len(clicks[z[s]]) for z in keep) for s in (0, 1)] == [282, 283]
    out = []
    total = 0
    for i, j in keep:
        a, b = clicks[i], clicks[j]
        candidates = [(x, y) for x in a for y in b if abs((x.t - a[0].t) - (y.t - b[0].t)) <= F(1, 1000)]
        if i == 2186:
            assert j == 2473 and len(a) == len(b) == 5 and candidates == [(a[0], b[0])]
        count = Counter(x for z in candidates for x in z)
        for x, y in candidates:
            if count[x] != 1 or count[y] != 1:
                continue
            total += 1
            assert F(table[j]["Focal"]) != 1
            pair = Pair(x, y, F(table[i]["Focal"]) == 1)
            if not (isolated(x) and isolated(y)):
                if rejected is not None:
                    rejected.append(pair)
                continue
            out.append(pair)
    assert total == 238 and len(out) == 226 and len({p.a.line for p in out}) == 42
    assert sum(p.credited for p in out) == 70 and len({p.a.line for p in out if p.credited}) == 16
    assert {q.a.line for q in out if q.a.line == 2186} == {2186}
    if show:
        print(
            "links",
            len(keep),
            "one-to-one",
            total,
            "after guard",
            len(out),
            "positive",
            sum(p.credited for p in out),
        )
    return out


def depths(path, pairs):
    out = []
    for side, file in enumerate(inputs(path, DEPTHS)):
        array = loadmat(file, variable_names=["p", "fs"], squeeze_me=True)
        assert array["fs"] == 10
        local = [(p.a, p.b)[side].t for p in pairs]
        start = (min(local) - TOL) * 10 // 1 - 1
        stop = -(-(max(local) + TOL) * 10 // 1) + 1
        series = array["p"][start : stop + 1]
        assert start > 0 and len(series) == 1149
        b, q = CLOCK[side]
        out.append([(b + q * F(j, 10), F(float(z))) for j, z in enumerate(series, start)])
    return out


def report(data, prh):
    pairs = read(data, True)
    p = depths(prh, pairs)
    origin = pairs[139].a.when()
    for seq in p:
        print("depths", len(seq), float(seq[0][0] - origin), float(seq[-1][0] - origin))
    for j in [135, 138, 139, 140, 143]:
        q = pairs[j]
        a, b = q.ends()
        print(
            "pair",
            j,
            q.a.line,
            q.a.index,
            q.b.line,
            q.b.index,
            "focal",
            int(q.credited),
            "A",
            float(q.a.when() - origin),
            "B",
            float(q.b.when() - origin),
            "b-a",
            float(b - a),
        )


if __name__ == "__main__":
    report(*map(Path, sys.argv[1:]))
