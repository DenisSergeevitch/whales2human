"""T-3047 FORK anchors, retrospective crosswalk only. Never score wearer returns.

Inputs: directories S19A (Assayag et al.), S01 (Sharma et al., dialogue export),
S58B (Begus et al.), and T-1632 derivatives of S06. No sample independence.
"""
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys


def rows(path, pin, normalize=False):
    content = path.read_bytes()
    if normalize:
        content = content.replace(b"\r\n", b"\n")
    assert sha256(content).hexdigest() == pin
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def key(r):
    n = int(r["nClicks"])
    return (r["REC"], D(r["TsTo"]), n, int(r["Whale"]),
            tuple(D(r[f"ICI{i}"]) for i in range(1, n)))


def clicks(r):
    t = D(r["TsTo"])
    for i in range(1, int(r["nClicks"])+1):
        if i > 1:
            t += D(r[f"ICI{i-1}"])
        yield t, D(r[f"IPI{i}"])


def run(d):
    source = rows(d/"S19A/dswp-2014-2016-retagged-maor-2025.csv",
                  "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    dialogue = rows(d/"S01/sperm-whale-dialogues.csv",
                    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    spectral = rows(d/"S58B/codamd.csv",
                    "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899")
    phase = rows(Path("experiments/behaviour-labels/bouts.csv"),
                 "faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7", True)
    print("S58B focal values", sorted(Counter(r["focal"] for r in spectral).items()))
    names = {r["codanum"]: r["whale"] for r in spectral}
    assert len(names) == len(spectral)
    for tag in ("sw078a", "sw085a", "sw090b"):
        local = [r for r in source if r["Tag"] == tag]
        b, a = [[r["codaNUM2018"] for r in local if r["Focal"] == f] for f in ("1.0", "0.0")]
        print(tag, "name FORK / B, S58B matches / other",
              sum(names.get(i) == "FORK" for i in b), len(b), sum(i in names for i in a), len(a))
    # Header is line 1. Previous partner, wearer, strictly third slot, fixed in T-3047.
    for triad in ((1349, 1350, 1351), (1776, 1778, 1779)):
        a, b, c = picked = [source[i-2] for i in triad]
        assert len({(r["Tag"], r["REC"], r["Bout"]) for r in picked}) == 1
        t = D(c["TsTo"])
        local = [r for r in dialogue if r["REC"] == c["REC"] and D(r["TsTo"]) <= t]
        counts = [sum(key(q) == key(r) for q in local) for r in picked]
        print(c["Tag"], "exact S01 hits A B C", counts, "prior S01 slots",
              sorted({r["Whale"] for r in local if D(r["TsTo"]) < t}))
        print("S58B labels A B C", [names.get(r["codaNUM2018"]) for r in picked])
        s, = [r for r in phase if r["tag"] == "sw15_"+c["Tag"][2:]
              and D(r["start_s"]) <= t < D(r["end_s"])]
        print("retrospective S06 phase phase_b tag_position", s["phase"], s["phase_b"], s["tag_position"])
        pairs = [(abs(u-v)*1000, p == q) for u, p in clicks(b) for v, q in clicks(c)]
        print("B-C nearest ms, equal IPI pairs below 0.1 ms, pairs 1-20 ms",
              min(pairs)[0], sum(x < D(".1") and same for x, same in pairs),
              sum(1 <= x <= 20 for x, _ in pairs))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
