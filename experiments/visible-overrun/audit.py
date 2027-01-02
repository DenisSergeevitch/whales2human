"""Trace March 2 by CSV line and bound the effect of using each return once."""
import csv
import hashlib
import runpy
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

MARCH = "sw061b"
TAGS = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split()
RAW = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
ONCE = "58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071"
SPLIT = "d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f"


def read(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def recordings(rows, sections):
    groups = defaultdict(list)
    for line, row in enumerate(rows, 2):
        tag = row["Tag"]
        if tag[2:] not in TAGS:
            continue
        t = Decimal(row["TsTo"])
        rec = row["REC"]
        if rec == MARCH + "00":
            (rec,) = sections[t]
        count = int(Decimal(row["nClicks"]))
        marks = [t]
        for j in range(1, min(41, count)):
            gap = Decimal(row[f"ICI{j}"] or 0)
            if gap <= 0:
                break
            marks.append(marks[-1] + gap)
        groups[tag, rec].append((t, line, count, marks, Decimal(row["Focal"]), row["Bout"]))
    return groups


def histories(rows):
    own = sorted(row for row in rows if row[4] == 1)
    for prior, target in zip(own, own[1:]):
        t = target[0]
        before = [u for u in prior[3] if u < t]
        left = before[-1]
        if t - left > 30 or len(before) >= 8:
            continue
        marks = [(u, line, j) for _, line, _, times, role, _ in rows if role == 0
                 for j, u in enumerate(times, 1) if left < u < t]
        if marks:
            _, line, visible = max(marks)
            yield max(3, len(before)), (prior[1], line, target[1]), visible, target[2]


def matches(recordings, excluded=(), by_bout=False):
    blocked = set(excluded)
    groups = defaultdict(lambda: ([], []))
    for section, rows in recordings.items():
        bouts = {row[1]: row[-1] for row in rows}
        for previous, triple, visible, answer in histories(rows):
            if not blocked.isdisjoint(triple):
                continue
            key = (section, previous)
            if by_bout:
                if len({bouts[i] for i in triple}) != 1:
                    continue
                key += (bouts[triple[2]],)
            groups[key][visible > previous].append((triple, max(3, answer) > previous))
    return groups


def extremes(outcomes, size):
    """Minimum and maximum successes from choosing size of the returns."""
    hits = sum(outcomes)
    return max(0, hits - (len(outcomes) - size)), min(size, hits)


def bounds(region):
    """Match as many targets as possible. On equal sizes every target must enter."""
    size = low = high = 0
    for controls, exposed in region:
        n = min(len(controls), len(exposed))
        size += n
        lo, hi = extremes([y for _, y in exposed], n)
        base_lo, base_hi = extremes([y for _, y in controls], n)
        low += lo - base_hi
        high += hi - base_lo
    return size, low, high


def score(region, trace=False):
    wins = losses = pairs = 0
    for (section, previous, *_), (controls, exposed) in region.items():
        for (a, x), (b, y) in product(exposed, controls):
            pairs += 1
            wins += x > y
            losses += x < y
            if trace and x < y:
                print(section[1], previous, *a, "vs", *b)
    return wins, losses, pairs


def report(label, groups):
    march = {key: value for key, value in groups.items() if key[0][0] == MARCH}
    rest = {key: value for key, value in groups.items() if key[0][0] != MARCH}
    counts, limits = [], []
    for region in (march, groups, rest):
        totals = score(region, label == "raw" and region is march)
        counts.append("/".join(map(str, totals)))
        size, low, high = bounds(region.values())
        limits.append(f"{size}:{low}..{high}")
    print(label, *counts)
    print("one use", *limits)


def repaired_tables(data):
    with TemporaryDirectory() as work:
        for label, digest, options in [("clicks", ONCE, ["--clicks"]),
                                       ("split", SPLIT, ["--s01", data / "dialogues.csv"])]:
            out = Path(work) / "repair.csv"
            check_output([sys.executable, "-I", "experiments/s19a-rows/mend.py",
                          data / "retag.csv", out, *options])
            yield label, read(out, digest)


def check_audio(data):
    """Optional T-2698 replay. Positive lag means the click came after B began."""
    study = runpy.run_path("experiments/ending-sound/ending_sound.py")
    calls = study["table"](data / "dialogues.csv")
    digests = {1257: "c5b2bc63bebe1c6f2803050937237e7c2beaf18cbf83c952031a9796c63b86fd",
               1335: "1eb0744ded38b557e307bf3b87121fa8a8a29156ed5d3d2aabe25abdc9e9b9dc"}
    for clip, line in study["OTHERS"].items():
        path = data / f"{clip}.wav"
        if hashlib.sha256(path.read_bytes()).hexdigest() != digests[clip]:
            raise ValueError(path)
        findings = study["study"](clip, line, calls, data)
        first = calls[line][2][0] - study["LEAD"]
        target = {52: 54, 129: 130}[line]
        for hit in findings["unmarked"]:
            lag = first + hit["at"] - calls[target][2][0]
            print("clip, line, lag ms, similarity", clip, line, round(float(lag * 1000), 3),
                  round(float(hit["like"]), 3))


def audit(data):
    sections = defaultdict(set)
    for row in read(data / "dialogues.csv", DIALOGUES):
        if row["REC"].startswith(MARCH):
            sections[Decimal(row["TsTo"])].add(row["REC"])
    raw = data / "retag.csv"
    original = recordings(read(raw, RAW), sections)
    print("wins/losses/pairs and one-use pairs:low..high. March | all | rest")
    report("raw", matches(original))
    report("same bout", matches(original, by_bout=True))
    disputed = runpy.run_path("experiments/visible-overrun/score.py")["disputed"]()
    with open("experiments/s19a-rows/rows.csv") as stream:
        repairs = {int(row["line"]) for row in csv.DictReader(stream)}
    with open("tools/shared-clicks.csv") as stream:
        shared = {int(row[field]) for row in csv.DictReader(stream)
                  if row["table"] == "S19A" for field in ("line", "other_line")}
    for label, rows in [("shared marks", shared), ("without 779", {779}), ("without both anchors", {586, 780}),
                        ("repair flags", repairs), ("parent exclusions", disputed),
                        ("plus omissions", disputed | {52, 129})]:
        report(label, matches(original, rows))
    for label, rows in repaired_tables(data):
        repaired = recordings(rows, sections)
        report(label, matches(repaired))
        report(label + " same bout", matches(repaired, by_bout=True))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    audit(folder)
    if "--audio" in sys.argv[2:]:
        check_audio(folder)
