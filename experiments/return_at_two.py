"""Does a within-role change at click two predict who starts next? Python 3.11+."""
import argparse
import csv
import sys
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import next_role_agreement as audit

MS = audit.MS
PRIMARY = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
DATES = {**audit.DATES, "103": "2016-04-12"}


def transfer(path):
    if sha256(path.read_bytes()).hexdigest() != audit.S19A:
        raise ValueError("Wrong S19A checksum")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            if row["Tag"] == "sw103a":
                gaps = tuple(audit.ns(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"])))
                yield audit.Mark(line, row["REC"], audit.ns(row["TsTo"]), gaps, int(row["Whale"]))


def tilt(p, sign):
    if not sign:
        return p
    odds = p / (1-p) * 1.5**sign
    return odds / (1+odds)


def sign(x):
    return int(x > 0) - int(x < 0)


@dataclass
class Forecast:
    a: audit.Mark
    prior: audit.Mark
    b: audit.Mark
    nxt: audit.Mark
    count: float
    history: float
    cue: int
    clean: bool
    rotated: int | None = None

    def label(self):
        return "B" if self.nxt.role == self.b.role else "A" if self.nxt.role == self.a.role else "third"

    def loss(self, method, outcome=None):
        if outcome is None:
            outcome = self.label() == "B"
        if method in ("count", "history"):
            p = getattr(self, method)
        else:
            change = {"cue": self.cue, "reverse": -self.cue, "rotate": self.rotated}[method]
            p = tilt(self.history, change)
        return (outcome-p)**2

    def gain(self, y=None):
        return self.loss("history", y) - self.loss("cue", y)


def first_two_collisions(marks):
    """A retrospective check. An initial click can collide with any other row's click."""
    blocked = set()
    for rows in audit.group(marks, lambda x: x.tag).values():
        ticks = sorted((t, x.line, k) for x in rows
                       for k, t in enumerate(accumulate(x.gaps, initial=x.start)))
        for i, (t, row, k) in enumerate(ticks):
            j = i+1
            while j < len(ticks) and ticks[j][0]-t <= 2*MS:
                _, other, index = ticks[j]
                if other != row:
                    if k < 2:
                        blocked.add(row)
                    if index < 2:
                        blocked.add(other)
                j += 1
    return blocked


def predict(seq, i, freq, blocked):
    a = seq[i]
    if freq[a.start] != 1:
        return "tie"
    if not a.gaps or not 0 < a.gaps[0] <= 500*MS:
        return "gap"
    past = [x for x in seq[:i] if a.start-x.start <= 30000*MS]
    if any(freq[x.start] > 1 for x in past):
        return "history tie"
    last = next((x for x in reversed(past) if x.role == a.role), None)
    if not last or not last.gaps or not 0 < last.gaps[0] < a.start-last.start:
        return "no prior opening"
    b = next((x for x in reversed(past) if x.role != a.role), None)
    if b is None:
        return "no other"
    # The forecasts are frozen before consulting any following row.
    recent = past[-5:] + [a]
    count = (1+sum(x.role == b.role for x in recent)) / (2+len(recent))
    bs = [x for x in past if x.role == b.role]
    pace = sign(2*a.start-last.start - (2*b.start-bs[-2].start)) if len(bs) >= 2 else 0
    history = tilt(count, pace)
    new, old = a.gaps[0], last.gaps[0]
    cue = 1 if 10*new >= 11*old else -1 if 11*new <= 10*old else 0
    if i+1 == len(seq) or seq[i+1].start-a.start > 8000*MS:
        return "no follow-up"
    nxt = seq[i+1]
    if freq[nxt.start] != 1:
        return "next tie"
    if nxt.start-a.start < new+100*MS:
        return "already or too soon"
    clean = all(m.line not in blocked for m in (a, last, b, nxt))
    return Forecast(a, last, b, nxt, count, history, cue, clean)


def calculate(marks):
    blocked = first_two_collisions(marks)
    result = {}
    for seq in audit.group(marks, lambda x: x.rec).values():
        seq.sort(key=lambda x: (x.start, x.line))
        freq = Counter(x.start for x in seq)
        valid = []
        for i, a in enumerate(seq):
            f = predict(seq, i, freq, blocked)
            result[a.line] = f
            if isinstance(f, Forecast):
                valid.append(f)
        if len(valid) > 1:
            for i, f in enumerate(valid):
                f.rotated = valid[i-1].cue
    return result


def day(f):
    return DATES[f.a.tag[2:5]]


def summary(label, rows, rotate=False):
    by_day = audit.group(rows, day)
    if not rows:
        print(label, "no cases")
        return
    def average(fn):
        return mean(mean(fn(f) for f in group) for group in by_day.values())
    methods = ["count", "history", "cue", "reverse"] + (["rotate"] if rotate else [])
    print(label, "n", len(rows), "days", len(by_day), "changed", sum(f.cue != 0 for f in rows),
          "A/B/third", *(sum(f.label() == x for f in rows) for x in ("A", "B", "third")),
          *(f"{m}={average(lambda f: f.loss(m)):.8f}" for m in methods),
          f"gain={average(lambda f: f.gain()):+.8f}")


def report(marks, result, details):
    sample = [result[x.line] for x in marks]
    rows = [f for f in sample if isinstance(f, Forecast)]
    print("input rows, clicks, excerpts", len(sample), sum(len(m.gaps)+1 for m in marks),
          len({m.rec for m in marks}), "excluded", sorted(Counter(x for x in sample if isinstance(x, str)).items()))
    if details:
        for m in marks:
            f = result[m.line]
            if isinstance(f, str):
                print("skip", m.tag, m.line, f)
            else:
                print("prediction", m.tag, m.line, f.prior.line, f.b.line, f.nxt.line,
                      f.label(), f.cue, int(f.clean), f.rotated, f"{f.count:.10f}", f"{f.history:.10f}",
                      f"{tilt(f.history, f.cue):.10f}", f"{f.gain():+.10f}")
    summary("all", rows)
    for d, group in sorted(audit.group(rows, day).items()):
        summary(d, group)
        if len(group) < len(rows):
            summary("omit "+d, [f for f in rows if day(f) != d])
    for direction in (-1, 0, 1):
        summary("change "+str(direction), [f for f in rows if f.cue == direction])
    summary("rotatable", [f for f in rows if f.rotated is not None], True)
    summary("common deadline", [f for f in rows if f.nxt.start-f.a.start >= 600*MS])
    summary("clean", [f for f in rows if f.clean])
    print("wins/ties/losses", *(sum(sign(f.gain()) == x for f in rows) for x in (1, 0, -1)))
    if rows:
        for f in (min(rows, key=lambda f: f.gain()), max(rows, key=lambda f: f.gain())):
            print("example", f.a.line, f.nxt.line, f.label(), f.cue, f.history, tilt(f.history, f.cue), f.gain())


def paired(marks, result, details):
    links = audit.anchors(marks, audit.crowded(marks))
    pairs = [(result[a.line], result[b.line]) for a, b in links]
    print("both scorable A/B", Counter((isinstance(a, Forecast), isinstance(b, Forecast)) for a, b in pairs))
    pairs = [(a, b) for a, b in pairs if isinstance(a, Forecast) and isinstance(b, Forecast)]
    def aligned(a, b):
        return abs((a.a.start-a.b.start) - (b.a.start-b.b.start)) <= 100*MS
    if details:
        for a, b in pairs:
            print("linked", a.a.line, b.a.line, a.b.line, b.b.line, a.nxt.line, b.nxt.line,
                  a.label(), b.label(), int(aligned(a, b)), a.cue, b.cue)
    for name, group in (("paired", pairs), ("prior B aligned", [(a,b) for a,b in pairs if aligned(a,b)])):
        if not group:
            print(name, "no cases")
            continue
        print(name, len(group), "dates", sorted(Counter(day(a) for a, b in group).items()),
              "equal B target", sum((a.label()=="B") == (b.label()=="B") for a,b in group),
              "gains AA BB AB BA", *(f"{mean(p[i].gain(p[j].label()=='B') for p in group):+.8f}"
                                    for i,j in ((0,0),(1,1),(0,1),(1,0))))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("s01", type=Path)
    cli.add_argument("s19a", type=Path)
    cli.add_argument("--cases", action="store_true")
    args = cli.parse_args()
    dev = list(audit.read(args.s01, audit.S01))
    forecasts = calculate(dev)
    report([m for m in dev if m.tag in PRIMARY], forecasts, args.cases)
    paired(dev, forecasts, args.cases)
    extra = list(transfer(args.s19a))
    report(extra, calculate(extra), args.cases)
