"""Independent Decimal reconstruction of B-next and fixed-count rotations."""
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import read, FORK

Row = namedtuple("Row", "t i role slot clicks complete eligible")
Case = namedtuple("Case", "block day who line first y z anycall over shared twice")


def prepare(root):
    raw = read(root/"S19A"/"dswp-2014-2016-retagged-maor-2025.csv",
               "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    ids = read(root/"S01"/"DominicaCodas.csv",
               "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    wear = read(Path("experiments/behaviour-labels/deployments.csv"),
                "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    spans = {r["tag"]: (D(r["on_whale_s"]), D(r["off_whale_s"])) for r in wear}
    dates = {r["codaNUM2018"]: r["Date"].replace("/", "-") for r in ids}
    tags, who, hist = defaultdict(list), {}, defaultdict(Counter)
    for i, r in enumerate(raw):
        tag = r["Tag"]
        tags[tag].append((i, r))
        if r["Focal"] == "1.0":
            who[tag] = int(r["IDN"])
        key = r["codaNUM2018"].removesuffix(".0")
        if key in dates:
            hist[tag][dates[key]] += 1
    for tag, records in sorted(tags.items()):
        if who.get(tag, 0) in (0, 9999):
            continue
        day = hist[tag].most_common(1)[0][0]
        lower, upper = spans["sw" + day[-2:] + "_" + tag[2:]]
        count = Counter(D(r["TsTo"]) for i, r in records)
        local = defaultdict(list)
        for i, r in records:
            t, n = D(r["TsTo"]), int(r["nClicks"])
            clicks = [t]
            for j in range(1, min(n, 41)):
                delta = D(r[f"ICI{j}"] or 0)
                if delta <= 0:
                    break
                clicks.append(clicks[-1]+delta)
            valid = t-7 >= lower and t+4 < upper and count[t] == 1
            role = int(D(r["Focal"] or -1))
            local[tag, r["REC"], int(r["Bout"])].append(Row(
                t, i, role, int(r["Whale"]), clicks, n == len(clicks), valid))
        for block, rr in local.items():
            yield block, day, who[tag], sorted(rr)


def trials(block, day, who, rr, strict, offset):
    aa = [r for r in rr if not r.role]
    labels = {a.i: v.slot for a, v in zip(aa, aa[offset:]+aa[:offset])}
    overlap = sum(a.complete and b.complete and a.clicks[-1] >= b.t
                  and labels[a.i] == labels[b.i] for a, b in combinations(aa, 2))
    out = []
    for r in aa:
        if not r.eligible:
            continue
        before = [q for q in rr if q.t < r.t]
        past = [q for q in before if q.t > r.t-7]
        if not past or min(q.role for q in past) != 0 or past[-1].role != 1:
            continue
        b = past[-1]
        if sum(q.t == b.t for q in past) != 1:
            continue
        previous = {labels[q.i] for q in before if not q.role}
        recent = {labels[q.i] for q in past if not q.role}
        if len(recent) != 1 or (strict and (len(previous) != 1 or any(q.role < 0 for q in before))):
            continue
        first = labels[r.i] not in previous
        if not first and labels[r.i] not in recent:
            continue
        future = [q for q in rr if r.t < q.t <= r.t+4]
        events = [(q.t, q.role) for q in future if q.role]
        if events and min(events)[1] < 0:
            continue
        if not events and not any(r.t+4 < q.t <= r.t+34 for q in rr):
            continue
        nxt = bool(future and future[0].role == 1 and
                   sum(q.t == future[0].t for q in future) == 1)
        over = b.clicks[-1] >= r.t if b.complete else None
        shared = any(abs(x-u) <= D(".001") for x in r.clicks for q in past for u in q.clicks)
        twice = min(sum(q.role == j for q in past) for j in (0, 1)) >= 2
        out.append(Case(block, day, who, r.i, first, int(bool(events)), int(nxt),
                        bool(future), over, shared, twice))
    return out, overlap


def part(rr):
    a, b = [[r for r in rr if r.first == f] for f in (True, False)]
    k, j = len(a), len(b)
    if k*j == 0:
        return None
    def value(attr):
        return F(sum(getattr(c, attr) for c in a)*j-sum(getattr(c, attr) for c in b)*k, k+j)
    return (k, j), (value("y"), value("z")), F(k*j, k+j)


def show(label, rows, phase=False):
    cells = defaultdict(list)
    for r in rows:
        cells[r.block, r.over if phase else 0].append(r)
    selected = [rr for rr in cells.values() if part(rr)]
    weight = sum(part(rr)[2] for rr in selected)
    total = [sum(part(rr)[1][j] for rr in selected) for j in (0, 1)]
    table = []
    for a in (True, False):
        seq = [r for rr in selected for r in rr if a == r.first]
        table.append((sum(r.y for r in seq), sum(r.z for r in seq), len(seq)))
    print(label, len(selected), *table, *(f"{float(t/weight):+.8f}" if weight else "-" for t in total))


def distribution(options, actual, screen):
    dist = Counter({(0, 0): 1})
    variants = 1
    for shifts in options:
        valid = [(rows, v) for rows, v, allowed in shifts if allowed or not screen]
        variants *= len({rows for rows, _ in valid})
        new = Counter()
        for (y, z), count in dist.items():
            for _, (a, b) in valid:
                new[y+a, z+b] += count
        dist = new
    y, z = actual
    print("screen" if screen else "all", "offsets first-sets contrasts(y,z) at-or-below(y,z)",
          dist.total(), variants, *(len(set(keys)) for keys in zip(*dist)),
          sum(n for (a, b), n in dist.items() if a <= y),
          sum(n for (a, b), n in dist.items() if b <= z))


def run(root):
    source = list(prepare(root))
    for strict in (False, True):
        print("strict third" if strict else "original", "strata first/rep (by4, next, n) by4 next")
        cases, choices = [], {}
        for k, day, who, rr in source:
            orig, cap = trials(k, day, who, rr, strict, 0)
            cases.extend(orig)
            if not part(orig):
                continue
            shifts = []
            for off in range(sum(r.role == 0 for r in rr)):
                alt, collisions = trials(k, day, who, rr, strict, off)
                if part(alt) and part(alt)[0] == part(orig)[0]:
                    shifts.append((tuple(c.line for c in alt if c.first), part(alt)[1], collisions <= cap))
            choices[k] = shifts
        for name, filt in [("all", lambda c: True), ("FORK", lambda c: c.who == FORK),
                           ("others", lambda c: c.who != FORK)]:
            panel = [c for c in cases if filt(c)]
            keys = sorted({c.block for c in panel if c.block in choices})
            opts = [choices[k] for k in keys]
            actual = tuple(map(sum, zip(*(v[0][1] for v in opts))))
            show(name, panel)
            for screen in (False, True):
                distribution(opts, actual, screen)
            for key in ("anycall", "ended", "phase", "clean", "twice"):
                subset = [r for r in panel if {"anycall": r.anycall, "ended": r.over is False,
                          "phase": r.over is not None, "clean": not r.shared, "twice": r.twice}[key]]
                show(name+" "+key, subset, key == "phase")
            for day in sorted({c.day for c in panel if c.block in keys}):
                show(name+" omit "+day, [c for c in panel if c.day != day])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
