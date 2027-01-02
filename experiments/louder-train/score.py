"""Compare the same host across all four detector treatments. Python 3.12."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
from pathlib import Path
from sys import argv
import csv
import gzip

LEVELS = ("", "2.8", "5.8", "8.8")
PAIRS = ((0,1), (1,2), (2,3), (0,2))
HASHES = {
    "Blake": {
        "odd": "50608969fbd17e86341a2dd8645eafb4341777f426d90cf4904e3480ee346344",
        "even": "49fbc8abd8c592bcae2d17df71e355c444f8a019800886500eba63eb6db488d4"},
    "Virginia": {
        "odd": "ac0699e91ae4301a5705aa838f1acf672b2d371a83df3c74f9b2aad22eeb2a11",
        "even": "fd72aaab7a764b89773d78dae4ad1c79eedf9b380a046cab549e5738d82bd3cb"},
}


@dataclass(frozen=True)
class Test:
    score: D
    off: D

    def hit(self):
        return self.score >= D("3.6") and self.off <= 5

    def strong_loss(self, after):
        return (self.score >= D("3.7") and self.off <= D("4.9")
                and (after.score <= D("3.5") or after.off >= D("5.1")))


@dataclass(frozen=True)
class Case:
    recording: str
    donor: str
    tests: tuple

    def dates(self):
        return {self.recording[:8], self.donor[:8]}

    def pattern(self):
        return tuple(int(t.hit()) for t in self.tests)


def read(root, hashes):
    panels = {}
    recordings = set()
    for half, digest in hashes.items():
        path = Path(root) / half / "planted.csv.gz"
        assert sha256(path.read_bytes()).hexdigest() == digest
        rows = defaultdict(list)
        with gzip.open(path, "rt", encoding="utf8", newline="") as f:
            for r in csv.DictReader(f):
                rows[r["host"]].append(r)
        panels[half] = []
        for tests in rows.values():
            assert len(tests) == 4
            (recording, donor), = {(x["recording"], x["donor"]) for x in tests}
            assert recording not in recordings
            recordings.add(recording)
            by = {x["level"]: Test(D(x["score"]), D(x["off"])) for x in tests}
            case = Case(recording, donor.rsplit("-", 1)[0], tuple(by[k] for k in LEVELS))
            assert all(t.score.is_finite() and t.off.is_finite() for t in case.tests)
            assert len(case.dates()) == 2
            panels[half].append(case)
    return panels


def threshold_costs(pattern):
    # First success at low, middle, high or never. Fix unplanted response.
    def cost(start):
        return sum((pattern[0] or j >= start) != pattern[j] for j in (1, 2, 3))
    return min(cost(3), cost(4)), min(cost(1), cost(2))


def curve(cases):
    # Minimum discrepancy for k middle-level thresholds attained, k=0,...,n.
    base, delta = 0, []
    for case in cases:
        no, yes = threshold_costs(case.pattern())
        base += no
        delta.append(yes-no)
    out = [base]
    for v in sorted(delta):
        out.append(out[-1]+v)
    return out


def bounds(costs):
    n = len(costs)-1
    least = min(costs)
    pairs = []
    for extra in (0, 1, (n+9)//10):
        k = [j for j, v in enumerate(costs) if v <= least+extra]
        assert k == list(range(min(k), max(k)+1))
        pairs.extend((min(k), max(k)))
    gate = (4*n+4)//5
    return least, *pairs, min(costs[:gate]), min(costs[gate:])


def reversal_counts(cases):
    out = [0]*4
    for c in cases:
        low, mid, high = c.tests[1:]
        down = low.hit() > mid.hit() or mid.hit() > high.hit()
        strict = low.strong_loss(mid) or mid.strong_loss(high) or low.strong_loss(high)
        out[0] += down
        out[1] += down and not c.tests[0].hit()
        out[2] += strict
        out[3] += strict and not c.tests[0].hit()
    return out


def details(cases):
    counts = Counter(c.pattern() for c in cases)
    print("patterns", " ".join("".join(map(str, p))+"="+str(counts[p])
                               for p in product((0, 1), repeat=4)))
    print("steps   00 01 10 11 | losses below score only, off only, both | strict losses")
    for i, j in PAIRS:
        pairs = [(c.tests[i], c.tests[j]) for c in cases]
        tab = Counter((int(x.hit()), int(y.hit())) for x, y in pairs)
        cause = Counter((int(y.score < D("3.6")), int(y.off > 5))
                        for x, y in pairs if x.hit() and not y.hit())
        print(f"{i}->{j}   ", *(tab[p] for p in product((0, 1), repeat=2)), "|",
              cause[1,0], cause[0,1], cause[1,1], "|",
              sum(t.strong_loss(u) for t, u in pairs))
    print("positive-level reversals, on negatives, strict any pair, strict on negatives:",
          *reversal_counts(cases))
    print("cost, bounds at min / +1 / +ceil(n/10), cost below .8 / at least .8:",
          *bounds(curve(cases)))


def summary(cases):
    # Remove an entire date as donor or host.
    def counts(current):
        pats = Counter(c.pattern() for c in current)
        new = sum(n for p, n in pats.items() if not p[0] and p[2])
        lost = sum(n for p, n in pats.items() if p[0] and not p[2])
        return (len(current), new, lost, *reversal_counts(current), *bounds(curve(current)))

    remain = [counts([c for c in cases if day not in c.dates()])
              for day in sorted(set.union(*(c.dates() for c in cases)))]
    print("omit date from either role, number of omissions", len(remain))
    print("ranges n, new and lost at middle, 4 reversal counts, 9 cost/bound columns:")
    print(" ".join(f"{min(v)}..{max(v)}" for v in zip(*remain)))


if __name__ == "__main__":
    print("All 4 test scores and direction errors required. No missing values.")
    for (name, hashes), root in zip(HASHES.items(), argv[1:], strict=True):
        panels = read(root, hashes)
        panels["all"] = panels["odd"] + panels["even"]
        for part, cases in panels.items():
            print("\n", name, part, len(cases), "hosts, host dates / donor records / donor dates",
                  len({c.recording[:8] for c in cases}), len({c.donor for c in cases}),
                  len({c.donor[:8] for c in cases}))
            print("findings", *map(sum, zip(*(c.pattern() for c in cases))))
            details(cases)
            summary(cases)
