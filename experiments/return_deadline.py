"""T02, #381. Hold the next start fixed while changing the scoring window."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import fmean

MS = 1_000_000
DEV = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
PINS = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S19A/retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


def ns(text):
    return round(Decimal(text) * 10**9)


@dataclass(frozen=True)
class Start:
    line: int
    role: int
    time: int
    first: int
    second: int

    def span(self):
        return self.first + self.second if min(self.first, self.second) > 0 else None


def excerpts(root):
    groups = defaultdict(list)
    for name, pin in PINS.items():
        path = root / name
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError("Unexpected input " + name)
        with path.open(encoding="utf-8-sig", newline="") as src:
            for line, row in enumerate(csv.DictReader(src), 2):
                rec = row["REC"]
                if not (rec[:6] in DEV if name.startswith("S01") else row["Tag"] == "sw103a"):
                    continue
                n = int(row["nClicks"])
                groups[rec].append(Start(line, int(row["Whale"]), ns(row["TsTo"]),
                                         ns(row["ICI1"]) if n >= 2 else 0,
                                         ns(row["ICI2"]) if n >= 3 else 0))
    return groups


@dataclass(frozen=True)
class Trial:
    rec: str
    lines: tuple
    y: int
    sign: int
    count: float
    clock: float
    early: bool
    wait: bool
    prefix: bool
    full: bool
    lag: int

    @property
    def gain(self):
        return (self.count - self.y)**2 - (self.clock - self.y)**2

    def output(self):
        print(self.rec[:6], *self.lines, self.y, self.sign,
              f"{self.count:.12f}", f"{self.clock:.12f}",
              int(self.early), int(self.wait), int(self.prefix), int(self.full),
              self.lag, sep="\t")


def trials(rec, rows):
    seq = sorted(rows, key=lambda x: (x.time, x.line))
    freq = Counter(r.time for r in seq)
    for i, a in enumerate(seq[:-1]):
        past = [r for r in seq[:i] if a.time - r.time <= 30000 * MS]
        if freq[a.time] > 1 or any(freq[r.time] > 1 for r in past):
            continue
        own = [r for r in past if r.role == a.role]
        others = [r for r in past if r.role != a.role]
        if not own or not others:
            continue
        old, b = own[-1], others[-1]
        # Both forecasts use only starts up to and including A.
        recent = past[-5:] + [a]
        p = (1 + sum(x.role == b.role for x in recent)) / (2 + len(recent))
        earlier = [x for x in others[:-1] if x.role == b.role]
        sign = 0
        if earlier:
            due_a = 2 * a.time - old.time
            due_b = 2 * b.time - earlier[-1].time
            sign = int(due_b < due_a) - int(due_a < due_b)
        weight = 1.5 ** sign
        q = weight * p / (1 - p + weight * p)

        # Never restart the search at a later cutoff. Either score this
        # particular following row under a given rule or abstain.
        nxt = seq[i+1]
        lag = nxt.time - a.time
        if freq[nxt.time] > 1 or lag > 8000 * MS:
            continue
        e = (0 < a.first <= 500 * MS and 0 < old.first < a.time - old.time
             and lag >= a.first + 100 * MS)
        w = e and lag >= 1000 * MS
        three = bool(a.span() and a.span() <= 900 * MS
                     and all(x.span() and x.time + x.span() < a.time for x in (old, b)))
        full = three and lag >= 1000 * MS
        if e or full:
            yield Trial(rec, (a.line, old.line, b.line, nxt.line), int(nxt.role == b.role),
                        sign, p, q, e, w, e and three, full, lag)


def losses(rows):
    return [fmean((getattr(r, key) - r.y)**2 for r in rows) for key in ("count", "clock")]


def matched(rows):
    # Each original row in a cell has probability n_kept / n of being
    # drawn. The date denominator is fixed by the cell totals.
    cells = defaultdict(list)
    for r in rows:
        cells[r.rec, r.sign].append(r)
    total = mixed = movable = 0
    for cell in cells.values():
        kept = sum(r.wait for r in cell)
        total += kept * fmean(r.gain for r in cell)
        if 0 < kept < len(cell):
            mixed += 1
            movable += kept
    return total / sum(r.wait for r in rows), mixed, len(cells), movable


def panel(data, tags):
    masks = {"E": lambda r: r.early, "W": lambda r: r.wait,
             "P": lambda r: r.prefix, "WP": lambda r: r.wait and r.prefix,
             "full": lambda r: r.full}
    scores = {}
    for key, include in masks.items():
        daily = []
        for tag in tags:
            rows = [r for r in data if r.rec.startswith(tag) and include(r)]
            if not rows:
                raise ValueError(f"Missing {key} on {tag}")
            a, b = losses(rows)
            print(tag, key, len(rows), sum(r.y for r in rows), sum(r.sign != 0 for r in rows),
                  f"{a:.9f} {b:.9f} {a-b:+.9f}")
            daily.append((a, b))
        a, b = map(fmean, zip(*daily))
        scores[key] = [x-y for x, y in daily]
        pooled = [r for r in data if r.rec[:6] in tags and include(r)]
        print("mean", key, len(pooled), sum(r.y for r in pooled),
              sum(r.sign != 0 for r in pooled), f"{a:.9f} {b:.9f} {a-b:+.9f}")
    reference, removed = [], []
    for tag in tags:
        e = [r for r in data if r.rec.startswith(tag) and r.early]
        lost = [r for r in e if not r.wait]
        removed.append(len(lost))
        gain, mixed, cells, movable = matched(e)
        reference.append(gain)
        print("lost", tag, len(lost), sum(r.y for r in lost), "matched", f"{gain:+.9f}",
              "mixed", mixed, "of", cells, "retained in mixed cells", movable)
    print("matched mean", f"{fmean(reference):+.9f}")
    if tags != DEV:
        return  # The criterion concerns only the seven development dates.
    if sum(removed) < 40 or sum(n > 0 for n in removed) < 3:
        print("Insufficient early decisions for the comparison")
        return
    for drop in [None] + tags:
        e, w, full = [fmean(s for t, s in zip(tags, scores[k]) if t != drop)
                      for k in ("E", "W", "full")]
        if drop is None and e > full:
            print("drop ratio", f"{(e-w)/(e-full):.6%}")
        passed = e > 0 > w and e > full and 2*(e-w) >= e-full
        print("omit", drop, f"E {e:+.9f} W {w:+.9f} full {full:+.9f}", "passes", passed)


def main(root, cases):
    groups = excerpts(root)
    data = [r for rec, rows in groups.items() for r in trials(rec, rows)]
    data.sort(key=lambda r: (r.rec[:6], r.lines[0]))
    if cases:
        for r in data:
            r.output()
        return
    print("tag sample n B-next changed count projected gain")
    for tags in [DEV, ["sw103a"]]:
        local = [v for k, v in groups.items() if k[:6] in tags]
        print("excerpts", len(local), "starts", sum(map(len, local)))
        panel(data, tags)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--cases", action="store_true")
    args = cli.parse_args()
    main(args.root, args.cases)
