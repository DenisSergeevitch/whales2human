"""T02. Compare changes in span and shape toward B. See approach-three-plan.md."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import mean

import xlrd

MS = 1_000_000
DATES = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw103a sw140a sw140b sw143a".split(),
                 "20140416 20140424 20140429 20150302 20150319 20150326 20150331 20160412 20180520 20180520 20180523".split()))
DEVELOPMENT = frozenset(("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"))
PINS = {name: h for h, name in (s.split() for s in Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
PINS["S19A/retag.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def ns(x):
    return round(Decimal(str(x)) * 10**9)


@dataclass(frozen=True)
class Row:
    rec: str
    line: int
    role: int
    ticks: tuple

    @property
    def start(self):
        return self.ticks[0]

    def opening(self, before=None):
        if len(self.ticks) < 3:
            return None
        a, b, c = self.ticks[:3]
        if a < b < c and (before is None or c < before):
            return b-a, c-b


def inputs(root):
    for file, digest in sorted(PINS.items()):
        if file not in ("S01/sperm-whale-dialogues.csv", "S19A/retag.csv") and not file.startswith("S04/"):
            continue
        path = root / file
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Checksum mismatch in "+file)
        panel = file.split("/")[0]
        if panel == "S04":
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            reason = ("disputed" if path.stem in {"sw140b_Coda_27", "sw143a_Coda_8"} else
                      "role" if not set(sheet.col_values(1)[1:]) <= {0, 1} else "")
            if reason:
                print("omit sheet", path.stem, reason, sheet.nrows-1, file=sys.stderr)
                continue
            for i in range(1, sheet.nrows):
                v = sheet.row_values(i)
                yield panel, Row(path.stem, i+1, int(v[1]), tuple(ns(t) for t in v[4:] if t != ""))
        else:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                for line, r in enumerate(csv.DictReader(stream), 2):
                    if panel == "S01" and r["REC"][:6] not in DEVELOPMENT:
                        continue
                    if panel == "S19A" and r["Tag"] != "sw103a":
                        continue
                    gaps = (ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
                    yield panel, Row(r["REC"], line, int(r["Whale"]), tuple(accumulate(gaps, initial=ns(r["TsTo"]))))


def collisions(data):
    """Retrospective quality flag. Different sheets have separate time origins."""
    clocks = defaultdict(list)
    for r in data:
        clock = r.rec if "_Coda_" in r.rec else r.rec[:6]
        clocks[clock].extend((t, r.line, k, r.rec) for k, t in enumerate(r.ticks))
    blocked = set()
    for ticks in clocks.values():
        ticks.sort()
        for i, (t, line, k, rec) in enumerate(ticks):
            j = i+1
            while j < len(ticks) and ticks[j][0]-t <= 2*MS:
                _, other, m, name = ticks[j]
                if (rec, line) != (name, other):
                    if k < 3:
                        blocked.add((rec, line))
                    if m < 3:
                        blocked.add((name, other))
                j += 1
    return blocked


def shape(g):
    return Fraction(g[1]-g[0], sum(g))


def cues(old, new, b):
    def distance(g):
        return Fraction(max(sum(g), sum(b)), min(sum(g), sum(b)))
    ratio = distance(old) / distance(new)
    shift = abs(shape(old)-shape(b)) - abs(shape(new)-shape(b))
    return (int(ratio >= Fraction(11, 10))-int(ratio <= Fraction(10, 11)),
            int(shift >= Fraction(1, 10))-int(shift <= Fraction(-1, 10)))


def tilt(p, sign):
    if not sign:
        return p
    numerator = p * 1.5**sign
    return numerator / (1-p+numerator)


@dataclass
class Trial:
    a: Row
    old: Row
    b: Row
    nxt: Row
    count: float
    history: float
    cue: tuple
    clean: bool
    stale: tuple
    mirror: int
    rotate: tuple = (None, None)

    @property
    def date(self):
        return DATES[self.a.rec[:6]]

    @property
    def y(self):
        return int(self.b.role == self.nxt.role)

    def loss(self, method, k):
        if method in ("history", "count"):
            p = getattr(self, method)
        else:
            sign = self.mirror if method == "mirror" else getattr(self, method)[k]
            p = tilt(self.history, sign)
        return (self.y-p)**2

    def gain(self, k):
        return self.loss("history", k)-self.loss("cue", k)

    def export(self):
        return (self.a.rec, self.a.line, self.old.line, self.b.line, self.nxt.line, self.y,
                f"{self.history:.12f}", *self.cue, *(f"{tilt(self.history,s):.12f}" for s in self.cue),
                int(self.clean), *self.stale, self.mirror, *self.rotate)


def forecast(seq, i, freq, blocked):
    a = seq[i]
    t = a.start
    if freq[t] > 1:
        return "tied A"
    new = a.opening()
    if not new or sum(new) > 900*MS:
        return "opening"
    past = [r for r in seq[:i] if t-r.start <= 30000*MS]
    if any(freq[r.start] > 1 for r in past):
        return "tied past"
    old = next((r for r in reversed(past) if r.role == a.role), None)
    if old is None:
        return "no A"
    b = next((r for r in reversed(past) if r.role != a.role), None)
    if b is None:
        return "no B"
    prior = old.opening(t)
    if not prior:
        return "prior A opening"
    template = b.opening(t)
    if not template:
        return "prior B opening"

    bs = [r for r in past if r.role == b.role]
    recent = past[-5:] + [a]
    count = (1+sum(r.role == b.role for r in recent))/(2+len(recent))
    pace, stale = 0, (None, None)
    if len(bs) > 1:
        diff = 2*t-old.start - (2*b.start-bs[-2].start)
        pace = int(diff > 0)-int(diff < 0)
        earlier = bs[-2].opening(t)
        if earlier:
            stale = cues(prior, new, earlier)
    history = tilt(count, pace)
    both = cues(prior, new, template)
    mirror = cues(prior, new[::-1], template)[1]
    # Only now check the outcome, lag and competing marks.
    if i+1 == len(seq) or seq[i+1].start-t > 8000*MS:
        return "outside"
    nxt = seq[i+1]
    if freq[nxt.start] > 1:
        return "tied next"
    if nxt.start-t < 1000*MS:
        return "early"
    ok = all((r.rec, r.line) not in blocked for r in (a, old, b, nxt))
    return Trial(a, old, b, nxt, count, history, both, ok, stale, mirror)


def evaluate(data, skips):
    recs = defaultdict(list)
    blocked = collisions(data)
    for row in data:
        recs[row.rec].append(row)
    for rec, seq in sorted(recs.items()):
        seq.sort(key=lambda r: (r.start, r.line))
        freq = Counter(r.start for r in seq)
        valid = []
        for i, a in enumerate(seq):
            f = forecast(seq, i, freq, blocked)
            if isinstance(f, str):
                skips.append((rec, a.line, f))
            else:
                valid.append(f)
        for j, f in enumerate(valid):
            if len(valid) >= 2:
                f.rotate = valid[j-1].cue
            yield f


def summarize(label, rows, control=None):
    by_date = defaultdict(list)
    for f in rows:
        by_date[f.date].append(f)
    if not rows:
        print(label, "no cases", file=sys.stderr)
        return
    def score(method, k):
        return mean(mean(f.loss(method, k) for f in group) for group in by_date.values())
    base = score("history", 0)
    fields = [label, len(rows), len(by_date), sum(f.y for f in rows),
              f"{score('count', 0):.8f}", f"{base:.8f}"]
    for k in (0, 1):
        candidate = score("cue", k)
        fields.extend([sum(f.cue[k] == 1 for f in rows), sum(f.cue[k] == -1 for f in rows),
                       f"{candidate:.8f}", f"{base-candidate:+.8f}"])
        if control and (k or control != "mirror"):
            fields.append(f"{control}={score(control, k):.8f}")
    print(*fields, file=sys.stderr)


def inspect_2016(rows, pooled):
    """Post hoc. Separate dependence on role coding from loss of a whole excerpt."""
    for label, cases in (("original", rows), ("pooled", pooled)):
        for f in cases:
            if f.cue[0]:
                print("2016 span", label, f.a.rec, f.a.line, "A B next", f.a.role, f.b.role,
                      f.nxt.role, "gain", f"{f.gain(0):+.8f}", file=sys.stderr)
    for rec in sorted({f.a.rec for f in rows}):
        summarize("without-"+rec, [f for f in rows if f.a.rec != rec])


def report(panel, data, args):
    skips = []
    rows = list(evaluate(data, skips))
    assert len(skips)+len(rows) == len(data)
    print(panel, "series clicks excerpts", len(data), sum(len(r.ticks) for r in data),
          len({r.rec for r in data}), "skips", dict(sorted(Counter(s[2] for s in skips).items())), file=sys.stderr)
    if args.cases:
        for f in rows:
            print(*("NA" if v is None else v for v in f.export()), sep="\t")
    if args.skips:
        for s in skips:
            print(*s, sep="\t")
    print("outcomes", Counter("B" if f.y else "A" if f.a.role == f.nxt.role else "third" for f in rows),
          "excerpts with forecasts", len({f.a.rec for f in rows}), file=sys.stderr)
    print("set n dates B count history D+ D- D gain [control] q+ q- q gain [control]", file=sys.stderr)
    summarize("all", rows)
    dates = sorted({DATES[r.rec[:6]] for r in data})
    for d in dates:
        summarize(d, [f for f in rows if f.date == d])
    if len(dates) > 1:
        for d in dates:
            summarize("omit"+d, [f for f in rows if f.date != d])
    for name in ("stale", "rotate"):
        summarize(name, [f for f in rows if getattr(f, name)[0] is not None], name)
    summarize("mirror", rows, "mirror")
    summarize("clean", [f for f in rows if f.clean])
    summarize("role1B", [f for f in rows if f.b.role == 1])
    if panel == "S04":
        summarize("one-tag", [f for f in rows if not f.a.rec.startswith("sw140a")])
        summarize("30ms", [f for f in rows if all(min(r.opening()) >= 30*MS for r in (f.a, f.b, f.old))])
    else:
        pooled = [replace(r, role=int(r.role == 1)) for r in data]
        pool_trials = list(evaluate(pooled, []))
        summarize("pooled", pool_trials)
        if panel == "S19A":
            inspect_2016(rows, pool_trials)
    for k, name in enumerate(("span", "shape")):
        print(name, "wins holds losses", sum(f.gain(k)>0 for f in rows), sum(not f.cue[k] for f in rows),
              sum(f.gain(k)<0 for f in rows), file=sys.stderr)
        for which in (min, max):
            if rows:
                f = which(rows, key=lambda x: x.gain(k))
                print(name, f.a.rec, f.a.line, f.nxt.line, "y", f.y, "history", f.history,
                      "cue", tilt(f.history, f.cue[k]), "gain", f.gain(k), file=sys.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--cases", action="store_true")
    flags.add_argument("--skips", action="store_true")
    options = parser.parse_args()
    blocks = defaultdict(list)
    for source, row in inputs(options.root):
        blocks[source].append(row)
    for source in ("S01", "S19A", "S04"):
        report(source, blocks[source], options)
