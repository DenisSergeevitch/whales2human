"""Descriptive cross-checks only. Run after scoring. See trio-replies-links.md."""
import csv
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile


def gaps(row):
    return [D(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))]


def ratio(delta, center):
    def peak(pos):
        return np.abs(delta[pos-120:pos+121]).max(axis=0)
    bg = np.median([peak(center + k*600) for k in range(-10, 11) if k != 0], axis=0)
    return 0. if min(bg) <= 0 else min(peak(center)/bg)


def main(root, report):
    source = root/"S01/sperm-whale-dialogues.csv"
    assert sha256(source.read_bytes()).hexdigest() == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    with source.open() as stream:
        calls = dict(enumerate(csv.DictReader(stream), 2))
    print("S01 lines, roles, offset (s), max gap difference (ms)")
    for i, j in zip(range(3443, 3447), range(3537, 3541)):
        a, b = calls[i], calls[j]
        err = max(abs(x-y) for x, y in zip(gaps(a), gaps(b)))
        print(i, j, a["Whale"], b["Whale"], D(a["TsTo"])-D(b["TsTo"]), err*1000)
    rows = [line.split() for line in report.read_text().splitlines() if line.startswith("decision dev ")]
    scored = [r for r in rows if r[8] in ("B","C")]
    cues = {int(r[3]) for r in scored}
    responses = {int(r[6]) for r in scored}
    templates = {int(r[k]) for r in scored for k in (4, 5)}
    print("distinct cues/next starts/templates", len(cues), len(responses), len(templates))
    day = {"106","114","119","061","078","085","090"}
    span = {i: (1+sum(gaps(r)))*120000 for i, r in calls.items()
            if r["REC"][2:5] in day and int(r["nClicks"]) >= 5}
    manifest = Path(__file__).parent/"lead-runs/clips.sha256"
    pairs = []
    for line in manifest.read_text().splitlines():
        sha, name = line.split()
        path = root/name
        assert sha256(path.read_bytes()).hexdigest() == sha
        rate, x = wavfile.read(path, mmap=True)
        assert rate == 120000 and x.shape[1] == 2
        pairs.extend((i, path) for i in span if abs(span[i]-len(x)) <= 1)
    counts, ids = map(Counter, zip(*pairs))
    unique = [(i, f) for i, f in pairs if counts[i] == ids[f] == 1]
    print("rows, length pairs, unique", len(span), len(pairs), len(unique))
    summary = Counter()
    for i, f in unique:
        _, audio = wavfile.read(f)
        delta = np.diff(audio.astype(float), axis=0, prepend=0)
        gaps_i = gaps(calls[i])
        scores = [min(ratio(delta, round(t*120000)) for t in accumulate(g, initial=D(".5")))
                  for g in (gaps_i, gaps_i[::-1])]
        forward, backward = (v >= 4 for v in scores)
        summary["forward"] += forward
        summary["reverse"] += backward
        summary["both"] += forward and backward
        if not forward or backward:
            continue
        file_id = int(f.stem)
        for tag, match in (("cue", i in cues), ("next", i in responses), ("template", i in templates),
                           ("listen", file_id in (880, 363, 1455, 1477, 1219, 1337))):
            if match:
                print(tag, "row", i, "file", file_id, "weakest forward/reverse", np.round(scores, 3))
                summary[tag] += 1
    print("lookup", dict(summary))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
