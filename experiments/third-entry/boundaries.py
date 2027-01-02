"""Recount T-3047 on fixed incoming cues. See boundary-plan.md. Python 3.9+."""
import csv
import hashlib
import io
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple


class Call(NamedTuple):
    line: int
    start: D
    label: str
    wearer: str
    rec: str
    size: int


def table(path, digest, normalize=False):
    data = path.read_bytes()
    if normalize:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Wrong version: {path.name}")
    return dict(enumerate(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))), 2))


def call(i, r):
    role = r.get("Focal", "1" if r["Whale"] == "1" else "0")
    return Call(i, D(r["TsTo"]), r["Whale"], str(int(D(role))) if role else "?",
                r["REC"], int(D(r["nClicks"])))


def classify(history, cue):
    recent = [z for z in history if cue.start - 7 < z.start < cue.start]
    partners = {z.label for z in recent if z.wearer == "0"}
    if len(partners) != 1 or any(z.wearer == "?" for z in recent):
        return None
    if recent[-1].wearer != "1" or (len(recent) > 1 and recent[-1].start == recent[-2].start):
        return None
    if cue.label in partners:
        return "repeat"
    if not any(z.wearer == "0" and z.label == cue.label for z in history):
        return "first"
    return None


def score(sequence, cue, horizon):
    follow = [(z.start, z.wearer) for z in sequence if cue.start < z.start <= cue.start + horizon]
    # Process all labels at a tied start before advancing the clock.
    for t in sorted({t for t, _ in follow}):
        roles = {w for s, w in follow if s == t}
        if "?" in roles:
            return None
        if "1" in roles:
            return 1
    if any(cue.start + horizon < z.start <= cue.start + horizon + 30 for z in sequence):
        return 0
    return None


def select(rows, bounds):
    blocks, ids = defaultdict(list), defaultdict(set)
    times = Counter()
    for i, r in rows.items():
        c = call(i, r)
        tag = r["Tag"]
        blocks[tag, c.rec, r["Bout"]].append(c)
        times[tag, c.start] += 1
        if c.wearer == "1" and r["IDN"] not in ("0", "9999", ""):
            ids[tag].add(r["IDN"])
    candidates = []
    for key, seq in blocks.items():
        tag = key[0]
        if len(ids[tag]) != 1 or tag not in bounds:
            continue
        on, off, day = bounds[tag]
        seq.sort(key=lambda z: (z.start, z.line))
        for j, c in enumerate(seq):
            if c.wearer != "0" or times[tag, c.start] != 1:
                continue
            if not (on <= c.start - 7 and c.start + 4 < off):
                continue
            arm = classify(seq[:j], c)
            if arm and score(seq, c, 4) is not None:
                candidates.append((day, key, arm, c, seq))
    return candidates


def supported(rows):
    classes = defaultdict(set)
    for row in rows:
        classes[row[1]].add(row[2])
    return [r for r in rows if len(classes[r[1]]) == 2]


def report(name, rows, h=4):
    bins = defaultdict(lambda: [[], []])
    for day, key, arm, c, seq in rows:
        bins[key][arm == "repeat"].append(score(seq, c, h))
    counts = []
    for j in [0, 1]:
        values = [v for pair in bins.values() for v in pair[j]]
        counts.append((values.count(1), len(values), values.count(None)))
    # Sum all cross-arm pair differences, scaled by the block size.
    def gap(high):
        num = den = Fraction()
        for a, b in bins.values():
            den += Fraction(len(a) * len(b), len(a) + len(b))
            pos_a = a.count(1) + high * a.count(None)
            pos_b = b.count(1) + (1 - high) * b.count(None)
            num += Fraction(pos_a * len(b) - pos_b * len(a), len(a) + len(b))
        return round(float(100 * num / den), 3)
    print(name, len(bins), counts, gap(0), gap(1))
    return counts


def clicks(row):
    gaps = (D(row[f"ICI{i}"]) for i in range(1, int(D(row["nClicks"]))))
    return list(accumulate(gaps, initial=D(row["TsTo"])))


def main(folder):
    s = table(folder / "S01/sperm-whale-dialogues.csv",
              "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    r = table(folder / "S19A/dswp-2014-2016-retagged-maor-2025.csv",
              "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    limits = table(Path(__file__).resolve().parents[1] / "behaviour-labels/deployments.csv",
                   "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    bounds = {}
    for v in limits.values():
        tag = v["tag"]
        day = datetime.strptime(tag[2:4] + tag[5:8], "%y%j").date().isoformat()
        bounds["sw" + tag[-4:]] = D(v["on_whale_s"]), D(v["off_whale_s"]), day
    raw = select(r, bounds)
    fixed = supported(raw)
    print("Known before requiring both arms:", sorted(Counter(x[2] for x in raw).items()))
    print("Blocks, first/repeat (positive, total, unknown), gap bounds in points")
    assert len({v[1] for v in fixed}) == 7
    baseline = report("S19A", fixed)
    assert baseline == [(3, 8, 0), (48, 61, 0)]
    recs, by_clock = defaultdict(list), defaultdict(list)
    for i, row in s.items():
        z = call(i, row)
        recs[z.rec].append(z)
        by_clock[z.rec[:6], z.start].append(z)
    for seq in recs.values():
        seq.sort(key=lambda z: (z.start, z.line))
    alternate, changed, size_changes = [], [], []
    filtered = {1: [], 2: []}
    for day, key, arm, cue, seq in fixed:
        other, = by_clock[key[0], cue.start]
        assert other.label == cue.label and other.wearer == "0"
        if other.size != cue.size:
            size_changes.append(cue.line)
        original = recs[other.rec]
        entry = (day, key, arm, other, original)
        alternate.append(entry)
        if score(original, other, 4) != score(seq, cue, 4):
            changed.append((cue.line, other.line))
        for n in filtered:
            past = [z for z in original if seq[0].start <= z.start < cue.start and z.size >= n]
            if classify(past, other) == arm:
                filtered[n].append(entry)
    print("S19A cue lines with different sizes:", sorted(size_changes))
    print("Changed scores (S19A, S01):", changed)
    assert changed == [(861, 869)]
    counts = report("S01", alternate)
    assert counts == [(4, 8, 0), (48, 61, 0)]
    for d in sorted({v[0] for v in fixed}):
        for name, sample in [("S19A", fixed), ("S01", alternate)]:
            report(d + " " + name, [x for x in sample if x[0] == d])
            report("omit " + d + " " + name, [x for x in sample if x[0] != d])
    for n, subset in filtered.items():
        report(f"S01 history >= {n} clicks", supported(subset))
    for h in (5, 8, 12):
        assert all(score(a[4], a[3], h) == score(b[4], b[3], h)
                   for a, b in zip(fixed, alternate))
        report(f"both {h}s", fixed, h)
    x, y = clicks(s[868]) + clicks(s[871]), clicks(r[860])
    assert len(x) == len(y) == 11
    assert s[868]["Whale"] == s[871]["Whale"] == r[860]["Whale"] == "1"
    print("Largest click difference (us):", float(max(abs(a-b) for a, b in zip(x, y)) * 10**6))
    t = D(s[869]["TsTo"])
    for data, cue in [(s, 869), (r, 861)]:
        nxt = min(D(z["TsTo"]) for z in data.values() if z["REC"] == data[cue]["REC"]
                  and z["Whale"] == "1" and D(z["TsTo"]) > t)
        print("Next wearer start (s):", float(nxt - t))
    delta = min(abs(D(s[871]["TsTo"]) - v) for row in s.values()
                if row["REC"] == s[869]["REC"] and row["Whale"] != "1" for v in clicks(row))
    print("Nearest competing click (us):", float(delta * 10**6))
    assert s[866]["Whale"] == s[869]["Whale"] and len(clicks(s[866])) == 1
    print("Previous singleton (s):", float(D(s[866]["TsTo"]) - t))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
