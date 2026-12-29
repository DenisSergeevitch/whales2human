"""Recount pressure contributions at the pulse-supported #3004 links."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from math import floor, fsum, isfinite
from pathlib import Path
import sys

from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "experiments/recheck-reciprocal-range"))
import coda_pairs
import score as reciprocal


def pressure(data):
    manifest = (ROOT / "experiments/inputs.sha256").read_text().splitlines()
    pins = {row[1]: row[0] for line in manifest if len(row := line.split()) == 2}
    result = []
    for tag in "ab":
        name = f"sw15_091{tag}prh10.mat"
        path = data / name
        if sha256(path.read_bytes()).hexdigest() != pins["S06/" + name]:
            raise ValueError(f"{name} checksum mismatch")
        mat = loadmat(path, variable_names=["fs", "p"], squeeze_me=True)
        if mat["fs"] != 10 or mat["p"].ndim != 1:
            raise ValueError(f"Incorrect pressure format in {name}")
        result.append(mat["p"].astype(float))
    return result


def select(data):
    streams, counts, incomplete = reciprocal.load(data / "codas.csv")
    candidates, _, within, links = reciprocal.matches(streams)
    _, _, eligible, passed, reasons = reciprocal.attribution(
        streams, candidates, links)
    print("marks", sum(counts.values()), "incomplete", len(incomplete),
          "candidates", len(candidates), "in anchor", len(within), "unique", len(links))
    print("exclusive", len(eligible), "supported", len(passed), dict(Counter(reasons.values())))
    matches = coda_pairs.other("S19A")
    removed = Counter()
    cases = []
    for block, group in enumerate(reciprocal.block_links(links), 1):
        for link in group:
            if link.lines not in passed:
                continue
            x, y = link.a.start, link.b.start
            if any(m.end - m.start > 2 for m in (link.a, link.b)):
                removed["duration"] += 1
            elif min(link.a.gaps + link.b.gaps) < reciprocal.D(".015"):
                removed["duplicate"] += 1
            elif any(matches.get(i) != {j} for i, j in (link.lines, link.lines[::-1])):
                removed["alternate or missing"] += 1
            elif x > 31520 - 8 or y > 29540 - 8:
                removed["follow-up"] += 1
            elif min(x, y) < 14 or abs(x - 6432) <= 14:
                removed["edge"] += 1
            elif min(x, y) < 22 or abs(x - 6432) <= 19:
                removed["extra edge"] += 1
            elif cases and (x - cases[-1][1].a.start < 20 or y - cases[-1][1].b.start < 20):
                removed["spacing"] += 1
            else:
                cases.append((block, link))
    print("further exclusions", dict(removed), "kept", len(cases))
    overlaps = []
    for (_, prev), (_, cur) in zip(cases, cases[1:]):
        if any(floor(m.start * 10) - 189 <= floor(n.start * 10) + 70
               for m, n in ((cur.a, prev.a), (cur.b, prev.b))):
            overlaps.append((prev.a.line, cur.a.line))
    print("shifted history span overlaps preceding primary span", overlaps)
    return cases


def winner(a, b):
    if b > abs(a):
        return "B"
    if a > abs(b):
        return "A"
    return "-"


@dataclass(frozen=True)
class Change:
    d: float
    a: float
    b: float
    past: str
    before: float
    after: float

    @property
    def outcome(self):
        return winner(self.a, self.b)

    @property
    def threshold(self):
        return self.d * (self.b - abs(self.a)) / 2


def measure(link, sensors, shifts=(0, 0, 0), earlier=0):
    levels = []
    for i, mark in enumerate((link.a, link.b)):
        zero = floor(mark.start * 10) + shifts[i] + earlier * 10
        means = []
        for t in (-10, -5, 0, 2, 7):
            end = zero + t * 10
            window = sensors[i][end - 9:end + 1]
            if len(window) != 10 or not all(map(isfinite, window)):
                raise ValueError(f"Bad pressure window at {mark.line}")
            means.append(fsum(window) / 10 + (shifts[2] if i == 0 else 0))
        levels.append(means)
    caller, listener = levels[::link.direction]
    gap = caller[3] - listener[3]
    sign = (gap > 0) - (gap < 0)

    def speeds(z, direction):
        return tuple(direction * (z[j] - z[i]) / 5 for i, j in ((0, 1), (1, 2), (3, 4)))

    a0, a1, a2 = speeds(caller, -sign)
    b0, b1, b2 = speeds(listener, sign)
    return Change(abs(gap), a2 - a1, b2 - b1, winner(a1 - a0, b1 - b0),
                  a1 + b1, a2 + b2)


def scores(rows):
    return (sum(c.outcome == "B" for c, _ in rows), sum(c.outcome == "A" for c, _ in rows),
            sum(c.outcome == c.past for c, _ in rows), sum(e.outcome == "B" for _, e in rows))


def main(data):
    cases = select(data)
    sensors = pressure(data)
    panel = {s: [(measure(link, sensors, s), measure(link, sensors, s, -8))
                 for _, link in cases] for s in product((-1, 0, 1), repeat=3)}
    rows = panel[0, 0, 0]
    print("block lines(a/b) caller d a b before after history result early HU_boundary possible_results")
    for i, ((block, link), (c, e)) in enumerate(zip(cases, rows)):
        variants = sorted({p[i][0].outcome for p in panel.values()})
        print(block, f"{link.a.line}/{link.b.line}", "a" if link.direction == 1 else "b",
              *(f"{x:.6f}" for x in (c.d, c.a, c.b, c.before, c.after)),
              c.past, c.outcome, e.outcome, f"{c.threshold:.6f}", "".join(variants))
    print("scores n B A history early")
    print("all", len(rows), *scores(rows))
    for block in sorted({k for k, _ in cases}):
        rest = [r for (k, _), r in zip(cases, rows) if k != block]
        print("omit", block, len(rest), *scores(rest))
    print("27 scenarios (B,A,history,early): frequency")
    for value, n in sorted(Counter(map(scores, panel.values())).items()):
        print(value, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    main(parser.parse_args().data)
