"""T02 #3504. Two fixed adjustments for the same recorded return. See plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
from runpy import run_path
from statistics import mean, median
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
LATER = "091b 097a 100b 115b 133a 134a".split()
MAY = ["140b", "143a"]
MULTIPLE = {"sw061b002", "sw061b003", "sw061b004", "sw100b003"}


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")


def load(folder):
    parent = ROOT / "target_clock.py"
    checked(parent, "c4603a7b3532fb6b10a7c3464c7b8723981f832809f2a39018a7eef6d5e33724")
    manifest = ROOT / "lead-runs/inputs.tsv"
    checked(manifest, "3d992d1c477052c1b1548223c45b76db4cfd07b827480d3f69cd32fdf466183a")
    for line in manifest.read_text().splitlines():
        _, digest, name, _ = line.split("\t")
        if not name.startswith("S04/sw140a"):
            checked(folder / name, digest)

    # Extend #270's tag whitelist in this isolated reader. Its last slot is S19A-only.
    original = run_path(str(parent))
    training = original["DAYS"][:-1]
    original["DAYS"][-1:-1] = LATER
    groups, disputed = original["read"]([folder / "S01/sperm-whale-dialogues.csv"])
    may = original["may"](folder / "S04")

    marks = defaultdict(list)
    with (folder / "S19A/sw103a.csv").open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Tag"] in ("sw061b", "sw100b"):
                marks[r["Tag"]].append((D(r["TsTo"]), int(r["Bout"])))
    split = defaultdict(list)
    for rec, rows in sorted(groups.items()):
        if rec not in MULTIPLE:
            split[rec] = rows
            continue
        distant, bouts = [], set()
        for c in rows:
            gap, bout = min((abs(t - c.start), b) for t, b in marks[rec[:6]])
            if gap > D(".002"):
                distant.append(c.row)
            bouts.add(bout)
            split[f"{rec}/{bout}"].append(c)
        print(rec, len(bouts), "bouts, matches over 2 ms", distant)

    def select(source, days, veto):
        files = {key: rows for key, rows in source.items() if key[2:6] in days}
        calls = {(key, c.row): c for key, rows in files.items() for c in rows}
        cases = []
        for x in original["events"](files, veto, views=days):
            if x.lag <= 1:
                continue
            b, a, _ = (calls[x.rec, i] for i in x.rows)
            lead = a.start - b.start - sum(b.gaps[:4]) if len(b.gaps) >= 4 else None
            cases.append(Case(x.rec, x.rows, x.cell, x.lag, x.span, a.start-b.start, lead, x.close))
        return cases

    train = select(split, training, disputed)
    later = select(split, LATER, disputed)
    spring = select(may, MAY, set())
    if len(train) != 103 or Counter(x.day for x in spring) != {"140b": 23, "143a": 7}:
        raise ValueError("Reconcile training or May counts with #270")
    print("Unsplit later S01")
    unsplit = select(groups, LATER, disputed)
    return train, later + spring, unsplit + spring


class Case(NamedTuple):
    rec: str
    rows: tuple
    cell: tuple
    lag: D
    span: D
    age: D
    lead: D | None
    close: bool

    @property
    def day(self):
        return self.rec[2:6]

    @property
    def early(self):
        return self.lag <= 3

    @property
    def tempo(self):
        return self.span < D(".5")

    @property
    def progress(self):
        return self.lead is not None and self.lead > 0


def losses(x, p, tempo=None):
    def adjusted(up):
        return min(1, max(0, p + (F(1, 10) if up else -F(1, 10))))
    a = adjusted(x.tempo if tempo is None else tempo)
    b = adjusted(x.progress)
    return tuple((q - x.early) ** 2 for q in (p, a, b))


def columns(rows):
    return tuple(map(mean, zip(*rows)))


def fmt(values):
    return " ".join(f"{float(v):.7f}" for v in values)


def describe(cases, prob, label, *, all_cases=False, details=False):
    dates = defaultdict(list)
    for x in cases:
        if all_cases or x.tempo != x.progress:
            dates[x.day].append(x)
    if not dates:
        print(label, "no support")
        return
    means = {}
    pooled = []
    for day, rows in dates.items():
        scores = [losses(x, prob[x.cell]) for x in rows]
        pooled.extend(scores)
        means[day] = columns(scores)
        if details:
            print(day, "n, early, A wins, ties, H/A/B loss:", len(rows),
                  sum(x.early for x in rows), sum(a < b for h, a, b in scores),
                  sum(a == b for h, a, b in scores), fmt(means[day]))
    h, a, b = columns(means.values())
    print(label, "n/dates", len(pooled), len(dates), "H/A/B", fmt((h, a, b)),
          "B-A", b-a, fmt([b-a]), "pooled", fmt(columns(pooled)))
    if not all_cases:
        deltas = {d: b-a for d, (_, a, b) in means.items()}
        swaps = [mean(sign * value for sign, value in zip(signs, deltas.values()))
                 for signs in product((-1, 1), repeat=len(deltas))]
        tail = F(sum(v >= b-a for v in swaps), len(swaps))
        floor = F(swaps.count(max(swaps)), len(swaps))
        print("  swap tail", tail, "minimum", floor)
        if details:
            for d in deltas:
                rest = [v for day, v in deltas.items() if d != day]
                if rest:
                    print("  omit", d, "B-A", fmt([mean(rest)]))


def rotations(cases, prob):
    # Count changes from the observed B-A advantage. A common date factor cancels.
    groups = defaultdict(list)
    sizes = Counter(x.day for x in cases)
    for x in cases:
        groups[x.rec, x.cell].append(x)
    dist = Counter({F(0): 1})
    movable = variable = 0
    for (_, cell), rows in groups.items():
        flags = [x.tempo for x in rows]  # already in A onset order within the group
        if len(set(flags)) == 1:
            continue
        movable += len(rows)
        errors = [sum(losses(x, prob[cell], flags[(i+k) % len(rows)])[1]
                      for i, x in enumerate(rows)) for k in range(len(rows))]
        if len(set(errors)) == 1:
            continue
        variable += len(rows)
        updated = Counter()
        for loss in errors:
            for delta, count in dist.items():
                updated[delta + (errors[0] - loss) / sizes[rows[0].day]] += count
        dist = updated
    tail = F(sum(v for k, v in dist.items() if k >= 0), dist.total())
    print("all-case rotations: movable", movable, "variable", variable,
          "tail", tail, "minimum", F(dist[max(dist)], dist.total()))


def calibration(train, test, prob):
    """Post hoc controls in after.md. Do either without knowing B's actual fifth mark."""
    spans = [x.age - x.lead for x in train if x.lead is not None]
    cutoff = median(spans)
    print("training anchors with B5", len(spans), "median seconds", cutoff)
    print("loss order: tempo / progress / down / elapsed")
    for name, rows in (("all", test), ("opposite", [x for x in test if x.tempo != x.progress])):
        by_day = defaultdict(list)
        for x in rows:
            by_day[x.day].append(x)
        pooled, dates = [], []
        for day, part in by_day.items():
            flags = [(x.tempo, x.progress, False, x.age > cutoff) for x in part]
            errors = [tuple(losses(x, prob[x.cell], flag)[1] for flag in choices)
                      for x, choices in zip(part, flags)]
            counts = [f"{sum(x.early and f for x, f in zip(part, fs))}/{sum(fs)}"
                      for fs in zip(*flags)]
            print(day, len(part), "early/raised", *counts, "progress vs elapsed differ",
                  sum(b != t for _, b, _, t in flags), "loss", fmt(columns(errors)))
            pooled.extend(errors)
            dates.append(columns(errors))
        print(name, "equal dates", fmt(columns(dates)), "pooled", fmt(columns(pooled)))
        for j, label in [(0, "tempo"), (1, "progress"), (3, "elapsed")]:
            gaps = [row[j] - row[2] for row in dates]
            omitted = [mean(gaps[:i] + gaps[i+1:]) for i in range(len(gaps))]
            print("  omit one date,", label, "minus down", fmt([min(omitted), max(omitted)]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--calibration", action="store_true", help="post hoc controls in after.md")
    args = parser.parse_args()
    train, test, unsplit = load(args.folder)
    prob = {}
    for cell in product((False, True), repeat=2):
        y = [x.early for x in train if x.cell == cell]
        prob[cell] = F(1 + sum(y), 2 + len(y))
        print("train", cell, sum(y), len(y), "p", prob[cell])
    for day in LATER + MAY:
        rows = [x for x in test if x.day == day]
        print(day, "n, short B, B5 within 4ms, close, disagree:", len(rows),
              sum(x.lead is None for x in rows),
              sum(x.lead is not None and abs(x.lead) <= D(".004") for x in rows),
              sum(x.close for x in rows), sum(x.tempo != x.progress for x in rows))
    if args.rows:
        print("REC/Bout B-A-B rows, cell, raise A/B, early, close, B5 lead ms, A5 span and lag s, H/A/B loss")
        for x in test:
            print(x.rec, x.rows, x.cell, x.tempo, x.progress, x.early, x.close,
                  None if x.lead is None else x.lead * 1000, x.span, x.lag, fmt(losses(x, prob[x.cell])))
    describe(test, prob, "all", all_cases=True, details=True)
    describe(test, prob, "disagreements", details=True)
    for name, days in (("S01", LATER), ("S04", MAY)):
        describe([x for x in test if x.day in days], prob, name)
    describe([x for x in test if not x.close], prob, "no near marks")
    describe([x for x in test if x.lead is not None and abs(x.lead) > D(".004")],
             prob, "clear order")
    describe(unsplit, prob, "unsplit")
    describe([x for x in test if x.day != "091b"], prob, "without Apr 1")
    rotations(test, prob)
    if args.calibration:
        calibration(train, test, prob)


if __name__ == "__main__":
    main()
