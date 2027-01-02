"""T-3048. Phase at an outside start, not the eventual length of B."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP))
import lead_placebo as L  # T-865: checked CSVs, exact ticks and duplicate flags

S, MS, FORK = L.SEC, L.SEC//1000, 5151


def read(path, digest=None):
    if digest:
        assert sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


@dataclass(frozen=True)
class Event:
    x: object
    t: int
    a: object
    b: object
    third: bool
    block: tuple
    day: str
    who: int
    hist: tuple
    counts: tuple
    k: int
    age: int
    gap: int
    phase: str


def features(b, t, clicks, shift=0):
    past = [u for u in clicks if u < t+shift]
    if past:
        return len(past), t-b.start, t+shift-past[-1]


class Data:
    def __init__(self, root):
        self.rows, self.dates = L.load(root)
        L.flag_duplicates(self.rows, self.dates)
        meta = dict(enumerate(read(root/"S19A"/"dswp-2014-2016-retagged-maor-2025.csv"), 2))
        self.slot = {i: int(m["Whale"]) for i, m in meta.items()}
        self.blocks, self.by_tag = defaultdict(list), defaultdict(list)
        self.ids, self.spans, self.phases = {}, {}, {}
        self.times = Counter((r.tag, r.start) for r in self.rows)
        for r in sorted(self.rows, key=lambda r: (r.start, r.line)):
            m = meta[r.line]
            self.blocks[r.tag, m["REC"], int(m["Bout"])].append(r)
        wear = read(EXP/"behaviour-labels"/"deployments.csv",
                    "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
        phase = read(EXP/"behaviour-labels"/"bouts.csv",
                     "faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7")
        for k in self.blocks:
            self.by_tag[k[0]].append(k)
        for tag, day in self.dates.items():
            ids = {int(meta[r.line]["IDN"]) for r in self.rows if r.tag == tag and r.focal == 1}
            assert len(ids) <= 1
            self.ids[tag] = next(iter(ids), 0)
            name = "sw"+day[-2:]+"_"+tag[2:]
            m, = [r for r in wear if r["tag"] == name]
            self.spans[tag] = L.t_of(m["on_whale_s"]), L.t_of(m["off_whale_s"])
            self.phases[tag] = [(L.t_of(r["start_s"]), L.t_of(r["end_s"]), r["phase"])
                                for r in phase if r["tag"] == name]

    def prefix(self, key, x, t, span=7, either=False, shift=0, mask=False):
        tag = key[0]
        on, off = self.spans[tag]
        if self.ids[tag] in (0, 9999) or not (on <= t-span*S and t+4*S < off):
            return "attachment-or-id"
        prev = [r for r in self.blocks[key] if r.start < t and r != x]
        if any(r.focal is None for r in prev):
            return "unknown"
        if len({self.slot[r.line] for r in prev if not r.focal}) != 1:
            return "not-one-partner"
        hist = tuple(r for r in prev if t-span*S < r.start)
        aa = [r for r in hist if r.focal == 0]
        bb = [r for r in hist if r.focal == 1]
        if not aa or not bb:
            return "no-recent-pair"
        if hist[-1].start == hist[-2].start or (not either and not hist[-1].focal):
            return "last"
        a, b = aa[-1], bb[-1]
        if mask:
            # Read gaps only until reaching the decision. No final count or end.
            clicks = [b.start]
            for g in b.gaps:
                if clicks[-1]+g >= t:
                    break
                clicks.append(clicks[-1]+g)
        else:
            clicks = b.clicks
        f = features(b, t, clicks, shift)
        if not f:
            return "no-click"
        third = x is not None and self.slot[x.line] != self.slot[a.line]
        phase = [p for lo, hi, p in self.phases[tag] if lo <= t < hi]
        assert len(phase) <= 1
        return Event(x, t, a, b, third, key, self.dates[tag], self.ids[tag],
                     hist, (len(aa), len(bb)), *f, phase[0] if phase else "")

    def entries(self, span=7, either=False, shift=0, move=False, audit=False):
        out, flow = [], Counter()
        for k, rr in sorted(self.blocks.items()):
            for x in rr:
                if x.focal != 0:
                    continue
                if self.times[x.tag, x.start] != 1:
                    flow["tie"] += 1
                    continue
                c = self.prefix(k, x, x.start, span, either, shift)
                if audit:
                    assert c == self.prefix(k, x, x.start, mask=True)
                if isinstance(c, str):
                    flow[c] += 1
                    continue
                if move:
                    clean = [v for v in x.clicks if all(abs(v-u) > MS for u in c.b.clicks)]
                    if len(clean) < 3 or any(x.start < r.start <= clean[0] for r in rr):
                        continue
                    c = self.prefix(k, x, clean[0])
                    if isinstance(c, str):
                        continue
                out.append(c)
                flow["C" if c.third else "R"] += 1
        if audit:
            print("prefix checks", sum(flow.values()), sorted(flow.items()))
        return out

    def virtual(self, c, same):
        result = []
        for k in self.by_tag[c.b.tag]:
            if (k == c.block) != same:
                continue
            for b in self.blocks[k]:
                t = b.start+c.age
                if b.focal != 1 or b == c.b or self.times[b.tag, t]:
                    continue
                r = self.prefix(k, None, t)
                if isinstance(r, Event) and r.b == b and matches(c, r):
                    result.append(r)
        return result

    def value(self, c, kind):
        if kind in ("continue", "late", "during"):
            if not c.b.complete:
                return None
            if kind == "during":
                return int(c.b.end > c.t)
            lag = 150*MS if kind == "late" else 0
            return int(any(c.t+lag < u <= c.t+400*MS for u in c.b.clicks))
        t = c.t
        rr = self.blocks[c.block]
        if kind == "end":
            if not c.b.complete:
                return None
            t = max(c.t, c.b.end)
            if any(c.t < r.start <= t and r.focal != 0 for r in rr):
                return None
        h = {"wait": 12, "two": 2, "six": 6, "eight": 8}.get(kind, 4)
        limit = t+h*S
        if limit >= self.spans[c.b.tag][1]:
            return None
        window = [r for r in rr if t < r.start <= limit]
        first = min([r.start for r in window if r.focal == 1], default=None)
        if any(r.focal is None and (first is None or r.start <= first) for r in window):
            return None
        if first is None:
            if not any(limit < r.start <= limit+30*S for r in rr):
                return None
            return 12 if kind == "wait" else 0
        if kind == "wait":
            return Q(first-t, S)
        if kind == "Z":
            return int(sum(r.start <= first for r in window) == 1)
        return 1


def scale(c, r):
    return max(Q(abs(c.age-r.age), 250*MS), Q(abs(c.gap-r.gap), 100*MS))


def matches(c, r, test="all", factor=1):
    if test == "any":
        return True
    if test == "age":
        return abs(c.age-r.age) <= 250*MS
    if c.k != r.k:
        return False
    if test == "k":
        return True
    if test == "k-age":
        return abs(c.age-r.age) <= 250*MS
    return scale(c, r) <= factor


def pairs(entries, local=False, test="all", factor=1, same=lambda c, r: True):
    return [(c, [r for r in entries if not r.third and r.b.tag == c.b.tag
                 and (not local or r.block == c.block)
                 and matches(c, r, test, factor) and same(c, r)])
            for c in entries if c.third]


def fmt(v):
    return "-" if v is None else f"{float(v):+.6f}"


def average(diffs):
    return mean(mean(seq) for seq in diffs.values()) if diffs else None


def delta(d, panel, kind, missing=None, extreme=None):
    diffs = defaultdict(list)
    for c, refs in panel:
        z = d.value(c, kind)
        ctrl = [d.value(r, kind) for r in refs]
        if missing is not None:
            z = missing if z is None else z
            ctrl = [1-missing if v is None else v for v in ctrl]
        rest = [Q(v) for v in ctrl if v is not None]
        if z is None or not rest:
            continue
        baseline = extreme(rest) if extreme else mean(rest)
        diffs[c.day].append(z-baseline)
    return average(diffs)


def report(d, name, panel):
    support = [(c, rr) for c, rr in panel if rr]
    known = [(c, [r for r in rr if d.value(r,"Y") is not None])
             for c, rr in support if d.value(c,"Y") is not None]
    n = sum(bool(rr) for _, rr in known)
    print(name, len(panel), len(support), len({c.day for c, _ in support}),
          sum(len(rr) for _, rr in support), len({r for _, rr in support for r in rr}), n,
          *(fmt(delta(d, panel, y)) for y in ("Y","Z","end","wait")),
          *(fmt(delta(d, panel, "Y", miss)) for miss in (0, 1)))


def details(d, panel):
    for c, rr in panel:
        print(c.b.tag, "bout", c.block[-1], "k age gap (ms)", c.k,
              round(c.age/MS, 3), round(c.gap/MS, 3), "controls", len(rr))
        for k in ("Y","Z","two","six","eight","wait","end","during","continue","late"):
            vals = [d.value(r,k) for r in rr]
            print(" ", k, fmt(d.value(c,k)), "controls", *[fmt(v) for v in vals])


def diagnose(d, entries):
    print("support counts ordered any k age k+age all")
    for span in (7, 15, 30):
        for anylast in (False, True):
            rows = d.entries(span, anylast)
            for local in (True, False):
                print(span, "either" if anylast else "B-last", "block" if local else "tag",
                      sum(c.third for c in rows), *[sum(bool(rr) for _,rr in pairs(rows,local,test))
                      for test in ("any","k","age","k-age","all")])
    print("tag, bout, k, nearest multiplier in block, on tag")
    for c, rr in pairs(entries, test="k"):
        print(c.b.tag, c.block[-1], c.k,
              fmt(min((scale(c,r) for r in rr if c.block == r.block), default=None)),
              fmt(min((scale(c,r) for r in rr), default=None)))

def run(root):
    d = Data(root)
    rows = d.entries(audit=True)
    diagnose(d, rows)
    panel = pairs(rows)
    fork = [(c, rr) for c, rr in panel if c.who == FORK]
    print("name C matched days refs unique-refs scored-C Y Z end wait lower upper")
    report(d, "parent-equal-days", pairs(rows, True, "any"))
    report(d, "primary", pairs(rows, True))
    for name, test in [("matched", panel), ("FORK", fork), ("non-FORK",
                       [(c, rr) for c, rr in panel if c.who != FORK])]:
        report(d, name, test)
        print("one-control-Y", name, *(fmt(delta(d,test,"Y",extreme=v)) for v in (max, min)))
        print("horizons 2 4 6 8, remaining, continue, late", name,
              *(fmt(delta(d,test,k)) for k in ("two","Y","six","eight","during","continue","late")))
    for key, name in [(lambda c: c.day, "date"), (lambda c: c.who, "ID")]:
        for v in sorted({key(c) for c, rr in panel if rr}):
            report(d, name+"-omit-"+str(v), [(c, rr) for c,rr in panel if key(c) != v])
    for c, rr in panel:
        if rr:
            report(d, "only-"+c.b.tag, [(c, rr)])
            print("C then R (Y,Z) counts", d.value(c,"Y"), d.value(c,"Z"),
                  list(Counter((d.value(r,"Y"), d.value(r,"Z")) for r in rr).items()))
    kept = {c for c, rr in panel if rr and d.value(c,"Y") is not None
            and any(d.value(r,"Y") is not None for r in rr)}
    for local in (False, True):
        test = [(c, rr) for c, rr in pairs(rows, local, "any") if c in kept]
        label = "same-C-all-R-"+("block" if local else "tag")
        report(d, label, test)
        report(d, label+"-FORK", [(c,rr) for c,rr in test if c.who == FORK])
    for label, pred in [("same-counts", lambda c,r: c.counts == r.counts),
                        ("same-phase", lambda c,r: c.phase and c.phase == r.phase),
                        ("earlier", lambda c,r: d.blocks[r.block][-1].start < c.t),
                        ("later", lambda c,r: d.blocks[r.block][0].start > c.t)]:
        report(d, label, pairs(rows, same=pred))
    for label, pred in [
            ("two-each", lambda c: min(c.counts) >= 2),
            ("full", lambda c: d.blocks[c.block][0].start <= c.t-7*S),
            ("recent-click", lambda c: c.gap <= 400*MS),
            ("no-shared", lambda c: all(abs(i-j)>MS for r in c.hist
                                        for i in r.clicks for j in c.x.clicks)),
            ("no-duplicate", lambda c: not any(z.flag for z in (c.x,c.a,c.b)))]:
        subset = list(filter(pred,rows))
        report(d, label, pairs(subset))
        report(d, label+"-FORK", pairs([r for r in subset if r.who == FORK]))
    for v in (Q(1,2), 2):
        report(d, "factor"+str(v), pairs(rows, factor=v))
        report(d, "local-factor"+str(v), pairs(rows, True, factor=v))
    for label, sub in [("minus1", d.entries(shift=-MS)), ("plus1", d.entries(shift=MS)),
                       ("move", d.entries(move=True))]:
        report(d, label, pairs(sub))
        for c, rr in pairs(sub):
            if c.who == FORK:
                print(label, c.b.tag, "k", c.k, "controls", len(rr),
                      "moved ms", round((c.t-c.x.start)/MS, 3))
                report(d, label+"-"+c.b.tag, [(c,rr)])
    for span in (7,15,30):
        for either in (False,True):
            sub = d.entries(span,either)
            for local in (False, True):
                report(d, str((span,either,local)), pairs(sub, local))
    for same in (True, False):
        bench = [(c,d.virtual(c,same)) for c, _ in panel]
        report(d, "virtual-same" if same else "virtual-other", bench)
        for c, rr in bench:
            if c.who == FORK:
                report(d, "virtual-"+c.b.tag, [(c,rr)])
                print("virtual controls Y counts", list(Counter(d.value(r,"Y") for r in rr).items()))
    details(d, panel)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
