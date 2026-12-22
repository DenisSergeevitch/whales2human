"""Anonymous return contrasts on hash-checked S19A and S04 marks."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as F
import hashlib
from pathlib import Path
from statistics import mean
import sys
from typing import NamedTuple

import xlrd

PANELS = {
    "early": "106a 114b 119a 061b 078a 085a 090a".split(),
    "later": "091b 097a 100b 115b 133b 134a".split(),
    "May": ["140", "143"],
    "EC2": ["103a"],
}
DAYS = sum(PANELS.values(), [])
NS = 10**9
MS = 10**6
OMIT = {"sw061b00", "sw140b_Coda_27", "sw143a_Coda_8"}


class Mark(NamedTuple):
    day: str
    rec: str
    row: int
    role: int
    t: int
    end: int | None
    count: int
    gaps: tuple


def group(xs, key):
    groups = defaultdict(list)
    for x in xs:
        groups[key(x)].append(x)
    return groups


def load(root):
    pins = {}
    for name in ("audience-identity.sha256", "inputs.sha256"):
        for line in Path(__file__).with_name(name).read_text().splitlines():
            digest, path = line.split()
            pins.setdefault(path, digest)

    def checked(path, key=None):
        f = root / path
        if hashlib.sha256(f.read_bytes()).hexdigest() != pins[key or path]:
            raise ValueError(path)
        return f

    with checked("S01/DominicaCodas.csv").open(encoding="utf-8-sig") as f:
        labels = {r["codaNUM2018"]: (r["Date"], r["Clan"]) for r in csv.DictReader(f)}
    marks, metadata = [], defaultdict(Counter)
    key = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    with checked("retagged/codas.csv", key).open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            d, n = r["Tag"][2:], int(r["nClicks"])
            if r["codaNUM2018"] in labels:
                metadata[d][labels[r["codaNUM2018"]]] += 1
            t = round(Decimal(r["TsTo"])*NS)
            gaps = tuple(round(Decimal(r[f"ICI{j}"])*NS) for j in range(1, min(n, 41)))
            end = t+sum(gaps) if n <= 40 and all(g > 0 for g in gaps) else None
            marks.append(Mark(d, r["REC"], i, int(r["Whale"]), t, end, n, gaps))
    dates = set()
    for d, g in sorted(group(marks, lambda x: x.day).items()):
        (date, clan), support = metadata[d].most_common(1)[0]
        print("view", d, date, clan, support, len(g), len({x.rec for x in g}),
              min(x.t for x in g)/NS, max(x.t for x in g)/NS, d in DAYS)
        if d in DAYS:
            assert date not in dates and clan == ("EC2" if d == "103a" else "EC1")
            dates.add(date)
    assert len(dates) == 14
    marks = [x for x in marks if x.day in DAYS]
    files = [p for p in pins if p.startswith("S04/")]
    assert len(files) == 27
    for path in files:
        f = checked(path)
        sh = xlrd.open_workbook(str(f)).sheet_by_index(0)
        d = "140" if f.stem.startswith("sw140") else "143"
        keep = set(sh.col_values(1, 1)) == {0, 1}
        print("sheet", d, f.stem, sh.nrows-1, keep)
        if keep:
            for i in range(1, sh.nrows):
                ts = [round(v*NS) for v in sh.row_values(i)[4:] if v != ""]
                gaps = tuple(b-a for a, b in zip(ts, ts[1:]))
                assert gaps and min(gaps) > 0
                marks.append(Mark(d, f.stem, i+1, int(sh.cell_value(i, 1)),
                                  ts[0], ts[-1], len(ts), gaps))
    return marks


def select(seq, dt, skip, target=None):
    prior = {}
    returns = []
    for b in seq:
        p = prior.get(b.role)
        prior[b.role] = b
        if target is not None and b.row != target:
            continue
        if p is None or b.t-p.t > 60*NS:
            skip["no_recent"] += 1
            continue
        if p.end is None or p.end > b.t or p.t == b.t:
            skip["bad_prior"] += 1
            continue
        others = [x for x in seq if x.role != b.role]
        inside = [x for x in others if p.t < x.t+dt < b.t]
        if any(x.end is None for x in inside):
            skip["unknown"] += 1
            continue
        eligible = [x for x in inside if x.end+dt <= b.t-250*MS]
        if not eligible:
            skip["no_cue"] += 1
            continue
        a = max(eligible, key=lambda x: x.end)
        if (sum(x.end == a.end for x in eligible) > 1
                or any(x.t+dt in (p.t, b.t) for x in others)):
            skip["tie"] += 1
            continue
        returns.append((p, a, b))
    return returns


def paths(triples):
    edges = {(p, a): b for p, a, b in triples}
    assert len(edges) == len(triples)
    heads = set(edges) - {(a, b) for _, a, b in triples}
    for p, a in sorted(heads, key=lambda pair: (pair[0].t, pair[0].row)):
        path = [p, a]
        while tuple(path[-2:]) in edges and len(path) < 5:
            path.append(edges[tuple(path[-2:])])
        if len(path) == 5:
            yield tuple(path)


def clear(seq, p, a, b):
    return a.t >= p.end and not any(
        x.role != b.role and x.t < b.t and (x.end is None or x.end >= b.t)
        for x in seq)


def direction(p, a, b):
    delta = abs(p-a)-abs(b-a)
    return int(delta > 0)-int(delta < 0), int(min(p, a) < b < max(p, a))


def single(rows, n):
    for g in group(rows, lambda r: (r[0].role, r[1].role, n[r[0]])).values():
        cues = [n[a] for _, a, _ in g]
        for p, a, b in g:
            actual, partial = direction(n[p], n[a], n[b])
            control = [direction(n[p], cue, n[b]) for cue in cues]
            null, between = [F(sum(v), len(g)) for v in zip(*control)]
            yield (p, a, b), (actual-null, partial-between, actual, null, partial,
                              between, int(len(set(cues)) > 1))


def trajectory(seq, windows, n, wrap):
    streams = group(seq, lambda x: x.role)

    def continuations(x, length):
        s = streams[x.role]
        return [tuple(n[s[(i+j) % len(s)]] for j in range(length))
                for i, y in enumerate(s)
                if n[y] == n[x] and (wrap or i+length <= len(s))]

    for path in windows:
        actual = [abs(n[x]-n[y]) for x, y in zip(path, path[1:])]
        left, right = continuations(path[0], 3), continuations(path[1], 2)
        assert tuple(n[x] for x in path[::2]) in left
        assert tuple(n[x] for x in path[1::2]) in right
        # Weight distinct continuation pairs by their original multiplicity.
        sums = [0]*4
        finals = set()
        for (p, b, d), u in Counter(left).items():
            for (a, c), v in Counter(right).items():
                for j, gap in enumerate((abs(p-a), abs(a-b), abs(b-c), abs(c-d))):
                    sums[j] += gap*u*v
                finals.add(abs(c-d))
        null = [F(s, len(left)*len(right)) for s in sums]
        assert actual[0] == null[0] and actual[3] in finals
        excess = null[3]-actual[3]
        yield path, (excess, excess+actual[1]-null[1], *actual, *null, int(len(finals)>1))


def average(rows):
    return [mean(map(F, col)) for col in zip(*rows)]


def fmt(vals):
    return " ".join(f"{float(x):.5f}" for x in vals)


def report(label, kind, data):
    for panel, days in PANELS.items():
        supported = [d for d in days if data[d]]
        vals = [average(data[d]) for d in supported]
        pooled = [v for d in days for v in data[d]]
        if not vals:
            print(label, kind, panel, "none")
            continue
        info = sum(any(v[-1] for v in data[d]) for d in supported)
        print(label, kind, panel, len(pooled), len(vals), info, sum(v[-1] for v in pooled),
              fmt(average(vals)[:-1]), "pooled", fmt(average(pooled)[:2]))
        if label == "main":
            scores = [v[0] for v in vals]
            flips = [F()]
            for x in scores:
                flips = [a+b for a in flips for b in (x, -x)]
            drop = [(sum(scores)-x)/(len(scores)-1) for x in scores] if len(scores)>1 else []
            print("tail", kind, panel, sum(x >= sum(scores) for x in flips), len(flips),
                  "drop", fmt([min(drop), max(drop)]) if drop else "-")
            for d, v in zip(supported, vals):
                changes = [x[2]-x[5] if kind == "path" else x[2] for x in data[d]]
                print("date", kind, d, len(data[d]), sum(x[-1] for x in data[d]),
                      fmt(v[:-1]), "signs", sum(x>0 for x in changes),
                      changes.count(0), sum(x<0 for x in changes))


def run(marks, label, threshold=0, dt=0):
    step, path = defaultdict(list), defaultdict(list)
    n = {x: x.count-sum(0 <= g <= threshold for g in x.gaps) if threshold
         else x.count for x in marks}
    skips = defaultdict(Counter)
    for (day, rec), seq in group(marks, lambda x: (x.day, x.rec)).items():
        if label == "omit" and rec in OMIT:
            continue
        seq.sort(key=lambda x: (x.t, x.row))
        rows = select(seq, dt, skips[day])
        if label == "main":
            for p, a, b in rows:
                prefix = [x._replace(end=b.t+1, count=0, gaps=())
                          if x.end is not None and x.end > b.t else x
                          for x in seq if x.t < b.t]
                masked = b._replace(end=None, gaps=(), count=0)
                assert select(prefix+[masked], 0, Counter(), b.row) == [(p, a, masked)]
        windows = list(paths(rows))
        if label == "clear":
            rows = [r for r in rows if clear(seq, *r)]
            windows = [w for w in windows if all(clear(seq, *w[j:j+3]) for j in range(3))]
        if label == "disjoint":
            used, keep = set(), []
            for w in windows:
                if not used.intersection(w):
                    used.update(w)
                    keep.append(w)
            windows = keep
        for kind, target, scores in (
                ("step", step, single(rows, n)),
                ("path", path, trajectory(seq, windows, n, label != "nowrap"))):
            for items, values in scores:
                target[day].append(values)
                if "--rows" in sys.argv and (label == "main" or threshold):
                    print("row", label, kind, day, rec, *(x.row for x in items),
                          *(n[x] for x in items), *values[:2])
    if label == "main":
        for d in DAYS:
            seq = [x for x in marks if x.day == d]
            print("audit", d, len(seq), sum(x.count for x in seq), len(step[d]),
                  len(path[d]), dict(skips[d]))
    if threshold:
        print("collapsed", label, sum(x.count-n[x] for x in marks), sum(x.count!=n[x] for x in marks))
    if label not in ("nowrap", "disjoint"):
        report(label, "step", step)
    report(label, "path", path)


if __name__ == "__main__":
    calls = load(Path(sys.argv[1]))
    run(calls, "main")
    for ms in (0.5, 2, 10):
        run(calls, str(ms), threshold=int(ms*MS))
    for mode in ("nowrap", "omit", "clear", "disjoint"):
        run(calls, mode)
    for offset in (-100, 100):
        run(calls, str(offset), dt=offset*MS)
