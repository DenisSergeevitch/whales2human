"""Local entries at a marked start, T-3047. See plan.md for all decisions."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP))
import lead_placebo as L  # T-865. Hashes S19A and S01, exact ticks, duplicate flags.

S = L.SEC
FORK = 5151
FILES = {"deployments": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
         "bouts": "faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7"}


def read(path, digest=None):
    if digest:
        assert sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def groups(seq, key):
    d = defaultdict(list)
    for x in seq:
        d[key(x)].append(x)
    return d


@dataclass(frozen=True)
class Case:
    block: tuple
    date: str
    who: int
    arm: str
    now: object
    a: object
    b: object
    counts: tuple
    past: tuple
    phase: str
    y: int
    early: bool


class Archive:
    def __init__(self, root):
        self.rows, self.dates = L.load(root)
        L.flag_duplicates(self.rows, self.dates)
        self.meta = dict(enumerate(read(root / next(iter(L.HASHES))), 2))
        self.slots = {i: int(m["Whale"]) for i, m in self.meta.items()}
        self.tags = groups(self.rows, lambda r: r.tag)
        self.ids, self.bounds, self.phases = {}, {}, {}
        years = {tag: "sw" + date[-2:] + "_" + tag[2:] for tag, date in self.dates.items()}
        tables = {k: read(EXP / "behaviour-labels" / (k+".csv"), digest)
                  for k, digest in FILES.items()}
        for tag, rr in self.tags.items():
            ids = {int(self.meta[x.line]["IDN"]) for x in rr if x.focal == 1}
            assert len(ids) <= 1
            self.ids[tag] = next(iter(ids), 0)
            row, = [m for m in tables["deployments"] if m["tag"] == years[tag]]
            self.bounds[tag] = tuple(L.t_of(row[k]) for k in ("on_whale_s", "off_whale_s"))
            self.phases[tag] = [(L.t_of(m["start_s"]), L.t_of(m["end_s"]), m["phase"])
                                for m in tables["bouts"] if m["tag"] == years[tag]]
            rr.sort(key=lambda x: (x.start, x.line))
        self.blocks = groups(sorted(self.rows, key=lambda r: (r.start, r.line)), self.block)

    def block(self, r):
        m = self.meta[r.line]
        return (r.tag, m["REC"], int(m["Bout"]))

    def slot(self, r):
        return self.slots[r.line]

    def pulse(self, r):
        m = self.meta[r.line]
        p = [Q(m[f"IPI{i}"] or "0") for i in range(1, min(40, r.n)+1)]
        p = [x for x in p if 0 < x < 20]
        return median(p) if len(p) >= 3 else None

    def distance(self, c):
        a, b, x = map(self.pulse, (c.a, c.b, c.now))
        if None in (a, b, x) or min(abs(a-b), abs(x-b)) <= Q(1, 10):
            return "unclear"
        return ("near" if abs(x-a) <= Q(1, 20) else
                "far" if abs(x-a) > Q(1, 10) else "unclear")

    def prefix(self, x, rr, times, span, h, either, full, twice):
        t, tag = x.start, x.tag
        if self.ids[tag] in (0, 9999):
            return "id"
        on, off = self.bounds[tag]
        if not (on <= t-span*S and t+h*S < off):
            return "time"
        if times[t] != 1:
            return "tie"
        if full and rr[0].start > t-span*S:
            return "short"
        past = [z for z in rr if z.start < t]
        hist = tuple(z for z in past if z.start > t-span*S)
        if any(r.focal is None for r in hist):
            return "unknown"
        aa = [z for z in hist if z.focal == 0]
        bb = [z for z in hist if z.focal == 1]
        if not bb or not aa:
            return "no pair"
        if len({self.slot(z) for z in aa}) != 1:
            return "multiple others"
        if twice and min(len(aa), len(bb)) < 2:
            return "short"
        if len(hist) > 1 and hist[-1].start == hist[-2].start:
            return "last tied"
        if not either and hist[-1].focal != 1:
            return "last other"
        slot = self.slot(x)
        arm = ("repeat" if slot == self.slot(aa[-1]) else
               "back" if any(z.focal == 0 and self.slot(z) == slot for z in past)
               else "first")
        return arm, aa[-1], bb[-1], (len(aa), len(bb)), hist

    def cases(self, span=7, h=4, either=False, full=False, twice=False, audit=False):
        out, flow = [], Counter()
        for tag, rows in sorted(self.tags.items()):
            times = Counter(z.start for z in rows)
            for x in rows:
                if x.focal != 0:
                    continue
                rr, t = self.blocks[self.block(x)], x.start
                args = span, h, either, full, twice
                pre = self.prefix(x, rr, times, *args)
                if audit:
                    cut = [z for z in rows if z.start <= t]
                    pr = [z for z in cut if self.block(z) == self.block(x)]
                    ct = Counter(z.start for z in cut)
                    assert self.prefix(x, pr, ct, *args) == pre
                    # Move a later mark to the deadline, dropping the other future marks.
                    later = next((z for z in rows if z.start > t), None)
                    if later:
                        from copy import copy
                        probe = copy(later)
                        probe.start = t+h*S
                        ct[probe.start] += 1
                        if self.block(probe) == self.block(x):
                            pr.append(probe)
                        assert self.prefix(x, pr, ct, *args) == pre
                if isinstance(pre, str):
                    flow[pre] += 1
                    continue
                arm, a, b, counts, hist = pre
                flow[arm] += 1
                end = t+h*S
                window = [z for z in rr if t < z.start <= end]
                btime = min((z.start for z in window if z.focal == 1), default=end+1)
                unknown = min((z.start for z in window if z.focal is None), default=end+2)
                y = (-1 if unknown <= btime else 1 if btime <= end else
                     0 if any(end < z.start <= end+30*S for z in rr) else -1)
                phase = [p for lo, hi, p in self.phases[tag] if lo <= t < hi]
                assert len(phase) <= 1
                out.append(Case(self.block(x), self.dates[tag], self.ids[tag], arm, x,
                                a, b, counts, hist, phase[0] if phase else "", y,
                                btime <= t+S//4))
        if audit:
            print("prefix and deadline checks", sum(flow.values()), sorted(flow.items()))
        return out


def summary(cases):
    return tuple((a, sum(c.y == 1 for c in cases if c.arm == a),
                  sum(c.y >= 0 for c in cases if c.arm == a),
                  sum(c.arm == a for c in cases)) for a in ("first", "repeat", "back"))


def num(q):
    return "-" if q is None else f"{float(q):+.8f}"


def score(cases, target=("first",), key=lambda c: c.block, assign=None, rotate=False):
    cells = groups((c for c in cases if (c.arm in target or c.arm == "repeat")
                    and (c.y >= 0 or assign is not None)), key)
    used, w, delta, lo, hi, avg = [], 0, 0, 0, 0, 0
    for items in cells.values():
        treat = [int(c.arm in target) for c in items]
        n, j = len(items), sum(treat)
        if j in (0, n):
            continue
        used.extend(items)
        w += Q(j*(n-j), n)
        y = [c.y if c.y >= 0 else assign if z else 1-assign
             for c, z in zip(items, treat)]
        # n1*n0/n times the difference = hits1 - n1*hits/n.
        def term(k):
            return sum(y[(i+k) % n] for i in range(n) if treat[i]) - Q(j*sum(y), n)
        delta += term(0)
        if rotate:
            values = [term(k) for k in range(n)]
            lo += min(values)
            hi += max(values)
            avg += sum(values) / n
    if rotate and w:
        print("rotation min mean max", *(num(v/w) for v in (lo, avg, hi)))
    return (delta / w if w else None), used


def report(label, cases, target=("first",), key=lambda c: c.block, rotate=False):
    d, used = score(cases, target, key, rotate=rotate)
    extremes = [score(cases, target, key, a)[0] for a in (0, 1)]
    print(label, len(set(map(key, used))), len({c.date for c in used}),
          len({c.who for c in used}), sum(c.arm in target for c in used), len(used),
          num(d), *map(num, extremes))
    return used


def ended(r, c):
    return r.complete and r.end < c.now.start


def run(root):
    data = Archive(root)
    rows = data.cases(audit=True)
    print("all: arm hits known total", summary(rows), "blocks tags days IDs",
          len({c.block for c in rows}), len({c.now.tag for c in rows}),
          len({c.date for c in rows}), len({c.who for c in rows}))
    for tag, rr in sorted(groups(rows, lambda c: c.now.tag).items()):
        print(tag, rr[0].date, rr[0].who, summary(rr))
    print("block counts for all changes")
    for k, rr in sorted(groups(rows, lambda c: c.block).items()):
        if any(c.arm != "repeat" for c in rr):
            print(k[0], k[-1], summary(rr))
    print("comparison strata dates IDs treated N delta lower upper")
    used = report("main", rows, rotate=True)
    fork = [c for c in rows if c.who == FORK]
    report("FORK", fork, rotate=True)
    report("others", [c for c in rows if c.who != FORK])
    for tag, rr in sorted(groups(fork, lambda c: c.now.tag).items()):
        report("FORK-"+tag, rr)
    for name, key in [("day", lambda c: c.date), ("ID", lambda c: c.who),
                      ("block", lambda c: c.block)]:
        for k in sorted({key(c) for c in used}):
            label = k if name != "block" else (k[0], k[-1])
            report("omit-"+name+"-"+str(label), [c for c in rows if key(c) != k])
            if name == "day":
                report("only-"+k, [c for c in rows if key(c) == k])
    for name, cohort in [("all", rows), ("FORK", fork)]:
        report(name+"-all-changes", cohort, ("first", "back"))
        report(name+"-back", cohort, ("back",))
    for name, kwargs in [("short", dict(span=4)), ("long", dict(span=15)),
                         ("either", dict(either=True)), ("full", dict(full=True)),
                         ("twice", dict(twice=True)), ("h2", dict(h=2)), ("h6", dict(h=6))]:
        subset = data.cases(**kwargs)
        report(name, subset)
        report(name+"-FORK", [c for c in subset if c.who == FORK])
    for name, keep in [
            ("end-B", lambda c: ended(c.b, c)),
            ("end-A", lambda c: ended(c.a, c)),
            ("end-both", lambda c: ended(c.a, c) and ended(c.b, c)),
            ("no-shared", lambda c: all(abs(i-j) > S//1000 for r in c.past
                                        for i in r.clicks for j in c.now.clicks)),
            ("no-early", lambda c: not c.early),
            ("IPI", lambda c: (c.arm, data.distance(c)) in
             (("first", "far"), ("repeat", "near"))),
            ("no-flag", lambda c: not any(z.flag for z in (c.a, c.b, c.now)))]:
        subset = list(filter(keep, rows))
        report(name, subset)
        report(name+"-FORK", [c for c in subset if c.who == FORK])
    for name, cohort in [("all", rows), ("FORK", fork)]:
        print(name, "pulse", sorted(Counter((c.arm, data.distance(c)) for c in cohort).items()))
        report(name+"-elapsed", cohort, key=lambda c: (c.block, min(2, (c.now.start-c.b.start)//S)))
        report(name+"-recent", cohort, key=lambda c: (c.block, c.counts[1] > 1))
        report(name+"-phase", [c for c in cohort if c.phase], key=lambda c: (c.block, c.phase))
        report(name+"-tag", cohort, key=lambda c: c.now.tag)
    thin, ends = [], {}
    for c in rows:
        if c.block not in ends or c.now.start-7*S > ends[c.block]:
            thin.append(c)
            ends[c.block] = c.now.start+4*S
    print("disjoint", summary(thin))
    report("disjoint", thin)
    print("first cases: tag bout counts(A,B) ended(A,B) pulse flags(A,B,X) Y")
    for c in rows:
        if c.arm == "first":
            print(c.now.tag, c.block[-1], c.counts, ended(c.a, c), ended(c.b, c),
                  data.distance(c), tuple(int(x.flag) for x in (c.a, c.b, c.now)), c.y)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
