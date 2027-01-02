"""Audit selection among paired S01 annotations. Run from the repository root."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import mean

PAIR = "tools/coda-pairs.csv"
MOTION = "experiments/galapagos-ocean/extensions/dominica/dialogue_motion.csv"
LABELS = "experiments/behaviour-labels/"
DATES = {"119": "2014-04-29", "078": "2015-03-19", "090": "2015-03-31", "091": "2015-04-01"}
FAULTS = {
    "sw119b": [(1021.2, 1021.3), (2819.8, 2819.8)],
    "sw078a": [(3999.1, 3999.1)],
    "sw091a": [(6432, 6432)],
    "sw078c": [(16346, float("inf"))],
}


def read(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected SHA-256 for {Path(path).name}")
    return list(csv.DictReader(data.decode().splitlines()))


@dataclass
class Call:
    line: int
    tag: str
    role: int
    t: float
    gaps: tuple
    motion: dict

    @property
    def end(self):
        return self.t + sum(self.gaps)

    @property
    def depth(self):
        return float(self.motion["depth_m"])

    @property
    def speed(self):
        return float(self.motion["vertical_ms"])

    @property
    def sd(self):
        return float(self.motion["accel_norm_sd"])

    def same(self, other):
        return len(self.gaps) == len(other.gaps) and all(
            abs(x - y) <= 0.002 for x, y in zip(self.gaps, other.gaps)
        )

    def covered(self, deployment):
        lo, hi = self.t - 7, self.end
        return (
            self.motion["motion"] == "ok"
            and int(deployment["on_whale_s"]) <= lo
            and hi < int(deployment["off_whale_s"])
            and lo > 1.2
            and all(hi < x or lo > y for x, y in FAULTS.get(self.tag, []))
        )

    def stable(self, bouts):
        start, end = self.t - 7, self.end
        for lo, hi, flag in bouts:
            if hi <= start or lo > end:
                continue
            if lo > start or flag != "ok":
                return False
            if hi > end:
                return True
            start = hi
        return False

    def overlaps(self, others):
        return any(o.line != self.line and o.t <= self.end and self.t <= o.end for o in others)


@dataclass
class Link:
    a: Call
    b: Call
    passed: bool
    fixed: bool
    overlap: bool
    b_overlap: bool
    shifted: float = 0

    @property
    def group(self):
        return self.a.tag[2:5].replace("091", "090")

    @property
    def direction(self):
        return self.a.tag, self.b.tag

    def comparable(self, other):
        return (
            len(self.a.gaps) == len(other.a.gaps)
            and self.overlap == other.overlap
            and 7 <= abs(self.a.t - other.a.t) <= 120
            and abs(self.b.depth - other.b.depth) <= 10
            and (self.b.speed > 0) == (other.b.speed > 0)
        )

    def values(self):
        return self.b.sd, self.a.sd, self.shifted, abs(self.b.speed)


def cohort(path):
    raw = read(path, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    moves = read(MOTION, "ae17cbc147e729513c49da52fa6ca4f3749653a8ea756fda0e32f8ed70cc1275")
    motion = {int(r["row"]): r for r in moves}
    dep = read(
        LABELS + "deployments.csv",
        "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    )
    bouts = read(
        LABELS + "bouts.csv", "faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7"
    )
    short = {r["tag"]: "sw" + r["tag"][5:] for r in dep}
    limits = {short[r["tag"]]: r for r in dep}
    intervals = defaultdict(list)
    for r in bouts:
        intervals[short[r["tag"]]].append((int(r["start_s"]), int(r["end_s"]), r["tag_position"]))
    calls, local = {}, defaultdict(list)
    for i, r in enumerate(raw, 2):
        tag = r["REC"][:6]
        if tag[2:5] not in DATES:
            continue
        gaps = tuple(float(r.get(f"ICI{k}") or 0) for k in range(1, int(float(r["nClicks"]))))
        calls[i] = Call(i, tag, int(float(r["Whale"] or 0)), float(r["TsTo"]), gaps, motion[i])
        local[tag].append(calls[i])

    pairs = [
        p
        for p in read(PAIR, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
        if p["table"] == "dialogues"
    ]
    degree = Counter(int(p[k]) for p in pairs for k in ("line", "other_line"))
    exclusions, links = Counter(), []
    for p in pairs:
        i, j = int(p["line"]), int(p["other_line"])
        if tuple(sorted((p["tag"], p["other_tag"]))) not in {
            ("sw119a", "sw119b"),
            ("sw078a", "sw078c"),
            ("sw090a", "sw090b"),
            ("sw091a", "sw091b"),
        }:
            exclusions["outside"] += 1
            continue
        if p["part"] != "0" or max(degree[i], degree[j]) != 1:
            exclusions["multiple"] += 1
            continue
        a, b = sorted((calls[i], calls[j]), key=lambda c: c.role)
        if a.role != 1 or b.role <= 1:
            exclusions["roles"] += 1
            continue
        if any(not 2 <= len(c.gaps) <= 28 or min(c.gaps) < 0.015 for c in (a, b)):
            exclusions["gaps"] += 1
            continue
        if any(
            o.role == 1 and o.tag != a.tag and o.tag[:5] == a.tag[:5] and a.same(o)
            for o in calls.values()
        ):
            exclusions["competing"] += 1
            continue
        if not all(c.covered(limits[c.tag]) for c in (a, b)):
            exclusions["coverage"] += 1
            continue
        if min(a.depth, b.depth) < 2:
            exclusions["surface"] += 1
            continue
        passed = a.same(b)
        if passed != (p["usual_rule"] == "1"):
            raise ValueError((i, j, "rule mismatch"))
        exact = len(a.gaps) == len(b.gaps) and all(
            abs(Decimal(raw[i - 2][f"ICI{k}"]) - Decimal(raw[j - 2][f"ICI{k}"])) <= Decimal(".002")
            for k in range(1, len(a.gaps) + 1)
        )
        if exact != passed:
            print("decimal switch", i, j)
        links.append(
            Link(
                a,
                b,
                passed,
                all(c.stable(intervals[c.tag]) for c in (a, b)),
                a.overlaps(local[a.tag]),
                b.overlaps(local[b.tag]),
            )
        )
    print("reference", len(pairs), "excluded", dict(exclusions))
    return links


def summary(rows):
    if not rows:
        return "unsupported"
    return " ".join(f"{mean(col):.4f}" for col in zip(*rows))


def score(label, links, ledger=False):
    print(label, "scores B A rotatedB absSpeedB")
    directions, groups, dates = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in links:
        directions[r.direction].append(r)
    for stream in directions.values():
        stream.sort(key=lambda r: (r.a.t, r.a.line))
        for r, nxt in zip(stream, stream[1:] + stream[:1]):
            r.shifted = nxt.b.sd
        for r in stream:
            if r.passed:
                continue
            controls = [
                q for q in stream if q.passed and (label == "direction only" or r.comparable(q))
            ]
            votes = [
                [(x > y) + 0.5 * (x == y) for x, y in zip(r.values(), q.values())] for q in controls
            ]
            if votes:
                result = list(map(mean, zip(*votes)))
                groups[r.group].append(result)
                dates[r.a.tag[2:5]].append(result)
            if ledger:
                print(
                    f"reject {r.a.line}/{r.b.line}",
                    summary(votes),
                    "controls",
                    ",".join(str(q.a.line) for q in controls) or "-",
                )
    for day, date in DATES.items():
        subset = [r for r in links if r.a.tag[2:5] == day]
        print(
            date,
            "pass/reject/supported",
            sum(r.passed for r in subset),
            sum(not r.passed for r in subset),
            len(dates[day]),
            summary(dates[day]),
        )
    scores = {g: list(map(mean, zip(*rows))) for g, rows in groups.items()}
    for key in sorted(scores):
        print(
            "group",
            key,
            len(groups[key]),
            summary(groups[key]),
            "omit",
            summary([s for g, s in scores.items() if g != key]),
        )
    print("equal groups", summary(list(scores.values())))


if __name__ == "__main__":
    sample = cohort(sys.argv[1])
    print(
        "clicks A B", sum(len(r.a.gaps) + 1 for r in sample), sum(len(r.b.gaps) + 1 for r in sample)
    )
    print(
        "unequal A/B (B count minus A)",
        [
            (r.a.line, r.b.line, len(r.b.gaps) - len(r.a.gaps))
            for r in sample
            if len(r.a.gaps) != len(r.b.gaps)
        ],
    )
    score("matched", sample, True)
    score("direction only", sample)
    score("stable", [x for x in sample if x.fixed])
    score("isolated", [x for x in sample if not (x.overlap or x.b_overlap)])
