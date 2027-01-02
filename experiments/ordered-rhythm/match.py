import csv, json, sys, hashlib
from pathlib import Path
from decimal import Decimal as D

root = Path(sys.argv[1])


def read(f, h):
    p = root / f
    assert hashlib.sha256(p.read_bytes()).hexdigest() == h
    return list(csv.DictReader(p.open()))


a = read(
    "retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
)
b = read(
    "dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
)


def clicks(r, t):
    yield t
    for k in range(1, min(41, int(r["nClicks"]))):
        t += D(r["ICI" + str(k)])
        yield t


print("tag S01_role1 S19A_focal matched_1ms different_seconds internal_sequences")
for item in json.load(Path(__file__).with_name("cat.json").open()):
    tag = "sw" + item["filename"][5:9]
    shift = D("7446.3355") if tag == "sw133a" else D(0)
    A = [
        (i, r, D(r["TsTo"]))
        for i, r in enumerate(a, 2)
        if r["Tag"] == tag and r["Focal"] == "1.0"
    ]
    B = [
        (i, r, D(r["TsTo"]) - shift)
        for i, r in enumerate(b, 2)
        if r["REC"].startswith(tag) and r["Whale"] == "1"
    ]
    if not B:
        print(tag, "unavailable")
        continue
    F = {t for _, _, t in A}

    def close(t, u):
        return abs(t - u) <= D(".001")

    matched = inside = 0
    for i, r, t in B:
        if any(close(t, u) for u in F):
            matched += 1
            continue
        block = list(clicks(r, t))
        hits = []
        for j, s, u in A:
            c = list(clicks(s, u))
            for k in range(1, len(c) - len(block) + 1):
                if all(close(v, w) for v, w in zip(block, c[k:])):
                    hits.append((j, k + 1))
        inside += bool(hits)
        print(" detail", tag, i, t, r["nClicks"], hits)
    print(
        tag,
        len(B),
        len(A),
        matched,
        len({int(t) for _, _, t in B} ^ {int(t) for t in F}),
        inside,
    )
