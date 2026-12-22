"""T02: predict the next marked wearer start when another local role begins."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations
from pathlib import Path
from random import Random
from statistics import mean


DEV = "106a 114b 119b 061b 078a 085a 090a".split()
SECOND = 10**7  # S01 resolution; stay in ticks until printing ms
MS = SECOND // 1000


@dataclass(frozen=True)
class Call:
    row: int
    tag: str
    role: int
    t: int
    gaps: tuple

    def regular(self):
        x = self.gaps[:4]
        return (len(x) == 4 and 360*MS <= sum(x) <= 600*MS
                and 2*max(x) <= 3*min(x))

    def split(self):
        x = self.gaps
        return (len(x) == 4 and all(200*MS <= g <= 320*MS for g in x[:2])
                and all(100*MS <= g <= 200*MS for g in x[2:])
                and 5*sum(x[:2]) >= 7*sum(x[2:]))


def load(csv_path, manifest, selected):
    table = ("S01/sperm-whale-dialogues.csv" if selected == DEV
             else "dswp-2014-2016-retagged-maor-2025.csv")
    digest = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    if not any(line.split() == [digest, table] for line in
               Path(__file__).with_name(manifest).read_text().splitlines()):
        raise ValueError(f"Unexpected input: {csv_path.name}")
    records, credits = defaultdict(list), defaultdict(list)
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if not any(t[:3] == tag[:3] for t in selected):
                continue
            gaps = tuple(round(float(r[f"ICI{k}"])*SECOND) for k in range(1, int(r["nClicks"])))
            if any(g <= 0 for g in gaps):
                raise ValueError(f"Check clicks at row {row}")
            c = Call(row, tag, int(r["Whale"]), round(float(r["TsTo"])*SECOND), gaps)
            if c.role < 1 or ("Focal" in r and float(r["Focal"]) != (c.role == 1)):
                raise ValueError(f"Check role at row {row}")
            if tag in selected:
                records[r["REC"]].append(c)
            if c.role == 1 and len(gaps) >= 3:
                credits[tag[:3], len(gaps)].append(c)
    disputed = set()
    for group in credits.values():
        for a, b in combinations(group, 2):
            if a.tag != b.tag and all(abs(x-y) <= 2*MS for x, y in zip(a.gaps, b.gaps)):
                disputed.update((a.row, b.row))
    return records, disputed


@dataclass
class Trial:
    rec: str
    a: list
    b: list
    target: Call
    adjacent: bool
    conflict: bool

    @property
    def wait(self):
        return self.target.t - self.a[-1].t

    def forecast(self, change):
        p = self.b[-1].t - self.b[-2].t
        delay = max(-p/4, min(p/4, change/2))
        return max(0, min(8*SECOND, self.b[-1].t + p + delay - self.a[-1].t))

    def w03(self):
        a, b = self.a[-2], self.b[-1]
        return (self.adjacent and self.wait <= 1500*MS
                and self.target.t-b.t <= 16*SECOND
                and all(c.regular() and c.t+sum(c.gaps) < self.a[-1].t for c in (a, b)))


def select(records, disputed):
    trials = []
    counts = Counter()
    for rec, calls in sorted(records.items()):
        calls.sort(key=lambda c: (c.t, c.row))
        marks = [(t, c.row) for c in calls for t in accumulate(c.gaps, initial=c.t)]
        counts.update(rec=1, calls=len(calls), clicks=len(marks))

        def contested(c, stop):
            return any(row != c.row and abs(t-c.t) <= 2*MS and t <= stop for t, row in marks)

        history = defaultdict(list)
        for i, current in enumerate(calls):
            history[current.role].append(current)
            if current.role == 1:
                counts["wearer"] += 1
                if i+1 == len(calls) or calls[i+1].role == 1:
                    counts["no_cue"] += 1
                continue
            if not i or calls[i-1].role != 1:
                continue
            a, b = history[current.role][-3:], history[1][-3:]
            if min(len(a), len(b)) < 3 or min(a[0].t, b[0].t) < current.t-16*SECOND:
                counts["history"] += 1
                continue
            if any(contested(c, current.t) for c in a+b):
                counts["collision"] += 1
                continue
            # Only now open the future rows for scoring and retrospective screens.
            target = next((c for c in calls[i+1:] if c.role == 1), None)
            if target is None:
                counts["missing"] += 1
                continue
            if target.t-current.t > 8*SECOND:
                counts["late"] += 1
                continue
            conflict = (any(c.row in disputed for c in b+[target]) or
                        contested(target, target.t + 2*MS))
            counts["source" if conflict else "used"] += 1
            trials.append(Trial(rec, a, b, target, target == calls[i+1], conflict))
    assert counts["wearer"] == sum(counts[k] for k in
        ("no_cue", "history", "collision", "missing", "late", "source", "used"))
    print("inventory", dict(counts))
    return trials


def delta(calls):
    return calls[2].t - 2*calls[1].t + calls[0].t


def errors(t):
    return [abs(t.wait-t.forecast(d))/MS for d in (0, delta(t.b), delta(t.a))]


def summary(label, trials):
    by_day = defaultdict(list)
    for trial in trials:
        by_day[trial.target.tag].append(errors(trial))
    if not by_day:
        print(label, "n=0")
        return
    averages = [[mean(x) for x in zip(*day)] for day in by_day.values()]
    repeat, trend, cue = [mean(x) for x in zip(*averages)]
    print(label, f"n={len(trials)} REC={len(set(t.rec for t in trials))} dates={len(by_day)}",
          f"repeat/trend/cue={repeat:.4f}/{trend:.4f}/{cue:.4f} gain={repeat-cue:+.4f}")
    return repeat-cue


def rotations(trials):
    rng = Random(620)
    groups = defaultdict(list)
    sizes = Counter(t.target.tag for t in trials)
    for t in trials:
        groups[t.rec].append(t)
    # Precompute each rotation's cue error, normalized to equal date weights.
    losses = []
    for rec, group in sorted(groups.items()):
        losses.append([sum(abs(t.wait-t.forecast(delta(group[(i+k) % len(group)].a)))
                           for i, t in enumerate(group)) / sizes[group[0].target.tag]
                       for k in range(len(group))])
    observed = sum(row[0] for row in losses)
    hits = sum(sum(rng.choice(row) for row in losses) <= observed+1e-6 for _ in range(999))
    print("rotation", f"movable={sum(len(r) for r in losses if len(r)>1)}",
          f"tail={1+hits}/1000")


def run(path, manifest, tags, details):
    trials = select(*load(path, manifest, tags))
    clean = [t for t in trials if not t.conflict]
    for tag in tags:
        summary(tag, [t for t in clean if t.target.tag == tag])
    summary("primary", clean)
    summary("no retrospective exclusions", trials)
    summary("adjacent >=100ms", [t for t in clean if t.adjacent and t.wait >= 100*MS])
    if len({t.target.tag for t in clean}) > 1:
        for tag in tags:
            summary("omit "+tag, [t for t in clean if t.target.tag != tag])
    if clean:
        rotations(clean)
        change = [errors(t)[0]-errors(t)[2] for t in clean]
        print("wins losses ties", sum(x > 0 for x in change),
              sum(x < 0 for x in change), change.count(0))
        largest, n = Counter(t.rec for t in clean).most_common(1)[0]
        summary(f"post hoc omit {largest} ({n})", [t for t in clean if t.rec != largest])
    w03 = [t for t in clean if t.w03()]
    print("regular histories", len(w03), "joint switches",
          [(t.a[-1].row, t.target.row) for t in w03 if t.a[-1].split() and t.target.split()])
    if details:
        for t in trials:
            print("trial", t.rec, *(c.row for c in t.a+t.b+[t.target]), int(t.conflict),
                  int(t.adjacent), t.wait/MS, *(t.forecast(d)/MS for d in
                  (0, delta(t.b), delta(t.a))), *errors(t))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    run(args.dialogues, "inputs.sha256", DEV, args.details)
    run(args.retagged, "paired-opening.sha256", ["103a"], args.details)
