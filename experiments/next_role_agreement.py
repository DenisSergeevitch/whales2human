"""Retrospective audit of next marked roles on two tag views. Python 3.11+."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import median

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = dict(zip("106 114 119 061 078 085 090".split(),
                 "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
MS = 1_000_000  # nanoseconds


@dataclass(frozen=True)
class Mark:
    line: int
    rec: str
    start: int
    gaps: tuple
    role: int

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def day(self):
        return DATES[self.tag[2:5]]

    @property
    def valid(self):
        return bool(self.gaps) and min(self.gaps) > 0 and self.role > 0


def ns(value):
    return round(Decimal(value) * 10**9)


def read(path, pin):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f"Unexpected input checksum for {path.name}")
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            if row["REC"][2:5] not in DATES:
                continue
            # S19A is used only to look up two opening gaps, never its full train.
            count = int(row["nClicks"]) - 1
            if pin == S19A:
                count = min(count, 2)
            yield Mark(line, row["REC"], ns(row["TsTo"]),
                       tuple(ns(row[f"ICI{i+1}"]) for i in range(count)), int(row["Whale"]))


def group(items, key):
    out = defaultdict(list)
    for item in items:
        out[key(item)].append(item)
    return out


def gap_error(a, b):
    return max(abs(x-y) for x, y in zip(a.gaps, b.gaps, strict=True))


def crowded(marks):
    # Mark both rows in any cross-row near collision, including partial trains.
    bad = set()
    for tag in group(marks, lambda m: m.tag).values():
        clicks = sorted((t, m.line) for m in tag for t in accumulate(m.gaps, initial=m.start))
        for i, (t, row) in enumerate(clicks):
            j = i + 1
            while j < len(clicks) and clicks[j][0] - t <= 2*MS:
                if clicks[j][1] != row:
                    bad.update((row, clicks[j][1]))
                j += 1
    return bad


def anchors(marks, bad):
    tags = group(marks, lambda m: m.tag)
    links, decoys = [], Counter()
    eligible = {tag: [m for m in seq if len(m.gaps) >= 4 and min(m.gaps) > 0]
                for tag, seq in tags.items()}
    print("marks, clicks, tags, eligible", len(marks), sum(len(m.gaps)+1 for m in marks),
          len(tags), sum(map(len, eligible.values())))
    for left, right in combinations(sorted(tags), 2):
        if left[:5] != right[:5]:
            continue
        pairs = [(a, b) for a, b in product(eligible[left], eligible[right])
                 if len(a.gaps) == len(b.gaps) and gap_error(a, b) <= MS]
        freq = Counter(m for pair in pairs for m in pair)
        unique = [(a, b) for a, b in pairs if freq[a] == freq[b] == 1]
        offsets = [a.start-b.start for a, b in unique]
        window = max(([z for z in offsets if abs(z-t) <= 100*MS]
                      for t in sorted(set(offsets))), key=len, default=[])
        kept = []
        if len(window) >= 5:
            center = median(window)
            kept = [p for p, z in zip(unique, offsets) if abs(z-center) <= 100*MS]
            for shift in range(-10, 11):
                if shift:
                    decoys[shift] += sum(abs(z-center-shift*1000*MS) <= 100*MS for z in offsets)
        links.extend(kept)
        print(left, right, "candidates, unique, fitted", len(pairs), len(unique), len(kept))
    freq = Counter(m for pair in links for m in pair)
    once = [(a, b) for a, b in links if freq[a] == freq[b] == 1]
    clean = [(a, b) for a, b in once if not bad.intersection((a.line, b.line))]
    print("fitted, no reuse, clean, displaced total", len(links), len(once), len(clean), sum(decoys.values()))
    return clean


def following(m, seq):
    if sum(x.start == m.start for x in seq) != 1:
        return None, "anchor-tie"
    future = [x for x in seq if m.start < x.start <= m.start + 8000*MS]
    if not future:
        return None, "missing"
    first = min(future, key=lambda x: x.start)
    if sum(x.start == first.start for x in future) != 1:
        return None, "next-tie"
    if not first.valid:
        return None, "invalid"
    return first, "ok"


@dataclass(frozen=True)
class Case:
    a: Mark
    b: Mark
    x: Mark
    y: Mark
    flags: str

    def reason(self):
        if abs((self.x.start-self.a.start) - (self.y.start-self.b.start)) > 100*MS:
            return "lag"
        if len(self.x.gaps) != len(self.y.gaps):
            return "count"
        if gap_error(self.x, self.y) > MS:
            return "gaps"
        return "match" if self.flags[0] == self.flags[1] else "role"

    def clearance(self):
        return min(self.x.start-self.a.start-sum(self.a.gaps),
                   self.y.start-self.b.start-sum(self.b.gaps))

    def lines(self):
        return self.a.line, self.b.line, self.x.line, self.y.line


def classify(a, b, x, y):
    return ("R" if a.role == x.role else "S") + ("R" if b.role == y.role else "S")


def score(name, rows):
    joint = Counter(c.flags for c in rows)
    why = Counter(c.reason() for c in rows if "S" in c.flags)
    print(name, len(rows), *(joint[f] for f in ("RR", "RS", "SR", "SS")),
          f"confirmed {why['match']}/{why.total()}", "lag/count/gaps/role",
          *(why[r] for r in ("lag", "count", "gaps", "role")))


def rotation(name, rows):
    # Average over all circular offsets of B = sum(A) * sum(B) / n in each segment.
    groups = group(rows, lambda c: (c.a.rec, c.b.rec))
    n = actual = eligible = 0
    expected = 0.0
    for seq in groups.values():
        if len(seq) < 2:
            continue
        eligible += 1
        n += len(seq)
        actual += sum(c.flags == "SS" for c in seq)
        expected += (sum(c.flags[0] == "S" for c in seq) *
                     sum(c.flags[1] == "S" for c in seq) / len(seq))
    print("rotation", name, "groups, n, observed SS, expected SS", eligible, n, actual, f"{expected:.6f}")


def other_labels(rows, other):
    index = group(other, lambda m: m.tag)
    mapped = {}
    for m in {m for c in rows for m in (c.a, c.b, c.x, c.y)}:
        mapped[m] = [r for r in index[m.tag] if abs(m.start-r.start) <= MS
                     and len(m.gaps) >= 2 and len(r.gaps) == 2
                     and all(abs(m.gaps[i]-r.gaps[i]) <= MS for i in (0, 1))]
    print("distinct locators by S19A link count", sorted(Counter(map(len, mapped.values())).items()))
    base, alt = [], []
    for c in rows:
        hits = [mapped[m] for m in (c.a, c.b, c.x, c.y)]
        if all(len(h) == 1 for h in hits):
            base.append(c)
            flags = classify(*(h[0] for h in hits))
            alt.append(Case(c.a, c.b, c.x, c.y, flags))
            if flags != c.flags:
                print("changed flags", c.lines(), c.flags, flags)
    score("same rows S01", base)
    score("same rows S19A", alt)


def collisions(marks, rows):
    """Locate competing click marks at each switch disagreement with aligned timing."""
    for c in rows:
        if c.reason() != "role":
            continue
        print("role only", *c.lines(), "roles A then B", c.a.role, c.x.role, c.b.role, c.y.role,
              "next gap error in ms", gap_error(c.x, c.y) / MS)
        for m in (c.x, c.y):
            for z in marks:
                if z == m or z.tag != m.tag:
                    continue
                for j, t in enumerate(accumulate(m.gaps, initial=m.start), 1):
                    for k, u in enumerate(accumulate(z.gaps, initial=z.start), 1):
                        if abs(t - u) <= 2*MS:
                            print("nearby marks (line click, line click, ms)", m.line, j,
                                  z.line, k, abs(t-u)/MS)


def diagnostics(rows):
    """Post hoc sensitivity on the frozen positive set. No re-selection of starts."""
    positive = [c for c in rows if "S" in c.flags]
    for subset in (positive, [c for c in positive if c.a.day != "2015-03-31"]):
        errors = [gap_error(c.x, c.y) for c in subset
                  if c.flags == "SS" and c.reason() in ("match", "gaps")]
        print("post hoc, n", len(subset), "confirmed at 0.5/1/2/5 ms/unbounded",
              *(sum(e <= limit for e in errors) for limit in (MS//2, MS, 2*MS, 5*MS)), len(errors))
    misses = [c for c in positive if c.reason() == "gaps"]
    spans = simple = 0
    for c in misses:
        delta = [x-y for x, y in zip(c.x.gaps, c.y.gaps, strict=True)]
        large = [i for i, d in enumerate(delta) if abs(d) > MS]
        same_span = abs(sum(delta)) <= MS
        # Removing click i+2 merges intervals i and i+1 in both trains.
        one = (len(large) == 2 and large[1] == large[0]+1
               and abs(sum(delta[i] for i in large)) <= MS)
        spans += same_span
        simple += one
        print("diagnostic", *c.lines(), "duration_ok", int(same_span),
              "interior_click", large[0]+2 if one else "-")
    print("post hoc, gap misses, same duration, one interior mark", len(misses), spans, simple)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("s01", type=Path)
    p.add_argument("s19a", type=Path)
    p.add_argument("--cases", action="store_true", help="show anchor lines A B and successor lines A B")
    p.add_argument("--diagnostics", action="store_true", help="add post hoc timing checks")
    args = p.parse_args()
    marks = list(read(args.s01, S01))
    recs = group(marks, lambda m: m.rec)
    bad = crowded(marks)
    rows, status = [], Counter()
    for a, b in anchors(marks, bad):
        x, sx = following(a, recs[a.rec])
        y, sy = following(b, recs[b.rec])
        status[sx, sy] += 1
        if x and y:
            c = Case(a, b, x, y, classify(a, b, x, y))
            rows.append(c)
            if args.cases or ("S" in c.flags and c.reason() != "match"):
                print("case", a.day, *c.lines(), c.flags, c.reason(), "overlap" if c.clearance() < 0 else "apart")
        elif args.cases:
            print("skip", a.day, a.line, b.line, sx, sy)
    print("follow-up", sorted(status.items()))
    print("subset n RR RS SR SS confirmed/union and reasons for unconfirmed switches")
    score("all", rows)
    for day in sorted(DATES.values()):
        score(day, [c for c in rows if c.a.day == day])
        if any(c.a.day == day for c in rows):
            score("without "+day, [c for c in rows if c.a.day != day])
    clear = [c for c in rows if c.clearance() >= 100*MS]
    score("overlap", [c for c in rows if c.clearance() < 0])
    score("no overlap", [c for c in rows if c.clearance() >= 0])
    score("100 ms clear", clear)
    score("aligned next trains", [c for c in rows if c.reason() in ("match", "role")])
    score("no next collision", [c for c in rows if not bad.intersection(c.lines()[2:])])
    score("anchor 0.1-0.5 ms", [c for c in rows if MS//10 <= gap_error(c.a, c.b) <= MS//2])
    rotation("all", rows)
    rotation("100 ms clear", clear)
    other_labels(rows, read(args.s19a, S19A))
    if args.diagnostics:
        diagnostics(rows)
        collisions(marks, rows)


if __name__ == "__main__":
    main()
