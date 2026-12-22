"""Optional post-score check: does the training transformation erase a certificate?"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product, pairwise
import csv
import json
from math import exp, expm1, log, log1p, inf, ceil, floor
from pathlib import Path
from statistics import fmean, pstdev
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from masked_overlap import PAD, read, windows  # noqa:E402

DIALOGUE = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
UNIT = 1000000


@dataclass
class Row:
    name: str
    rec: str
    role: int
    t: int
    gaps: list
    usable: bool


def recordings(p, key, limit):
    if sha256(p.read_bytes()).hexdigest() != key:
        raise ValueError("Expected pinned dialogue or retagged input")
    groups = defaultdict(list)
    with p.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            if r.get("Tag", rec[:6])[:5] not in {z[:5] for z in TAGS}:
                continue
            k = int(float(r["Whale"]))
            t = round(UNIT * float(r["TsTo"]))
            ds = [
                round(UNIT * float(r[f"ICI{j}"])) for j in range(1, min(int(r["nClicks"]), limit + 1))
            ]
            ok = (
                k > 0
                and bool(ds)
                and min(ds) > 0
                and ("Focal" not in r or float(r["Focal"]) == int(k == 1))
            )
            groups[rec[:6]].append(Row(f"S01:{i}", rec, k, t, ds, ok))
    return groups


def agrees(a, b, n, tol):
    return (
        len(a.gaps) >= n
        and len(b.gaps) >= n
        and all(abs(u - v) <= tol for u, v in zip(a.gaps[:n], b.gaps[:n]))
    )


def features(right, m, n, earlier, later, count):
    return (
        log1p(right / UNIT),
        log1p(m / UNIT),
        log1p(n / UNIT),
        log(earlier / UNIT),
        log(later / UNIT),
        count,
    )


def training(s01, roles, visit=None):
    # Independent implementation of the seven-date #114 quality and selection rules.
    calls = recordings(s01, DIALOGUE, 28)
    retag = recordings(roles, RETAG, 2)
    suspect = {"S01:2100", "S01:2152"}
    dropped = set(suspect)
    for a, b in combinations(calls, 2):
        if a[:5] != b[:5]:
            continue
        for p, q in product(calls[a], calls[b]):
            if p.role == q.role == 1 or p.name in suspect or q.name in suspect:
                n = len(p.gaps)
                if agrees(p, q, 3, 1000) or (n == len(q.gaps) and n >= 3 and agrees(p, q, n, 2000)):
                    dropped.update((p.name, q.name))
    groups = defaultdict(list)
    for tag in TAGS:
        for p in calls[tag]:
            others = [q for q in retag[tag] if abs(p.t - q.t) <= 1000 and agrees(p, q, 2, 1000)]
            p.usable = (
                p.usable
                and p.name not in dropped
                and len(others) == 1
                and others[0].usable
                and others[0].role == p.role
            )
            groups[p.rec].append(p)
    out = []
    for seq in groups.values():
        seq.sort(key=lambda q: (q.t, q.name))
        ids = [i for i, r in enumerate(seq) if r.role == 1]
        for left, i, right in zip(ids, ids[1:], ids[2:]):
            t = seq[i].t
            if i == left + 1 or right == i + 1 or max(t - seq[left].t, seq[right].t - t) > 30 * UNIT:
                continue
            span = seq[left : right + 1]
            if not all(r.usable for r in span) or min(b.t - a.t for a, b in pairwise(span)) <= 2000:
                continue
            if visit is not None:
                visit(seq, left, i, right)
            m, n = seq[i - 1], seq[i + 1]
            out.append(
                features(seq[right].t - t, t - m.t, n.t - t, sum(m.gaps), sum(n.gaps), right - i - 1)
            )
    assert len(out) == 326
    return [(fmean(col), pstdev(col) or 1) for col in zip(*out)]


def invert(transformed, parameters):
    for j, (v, (mu, sd)) in enumerate(zip(transformed, parameters)):
        value = v * sd + mu
        x = expm1(value) * UNIT if j < 3 else exp(value) * UNIT if j < 5 else value
        if v == -5:
            yield 0, ceil(x)
        elif v == 5:
            yield floor(x), inf
        else:
            yield round(x), round(x)


def certify(z, parameters):
    # Use only the clipped columns. In each comparison, take the least favorable end.
    right, m, n, dm, dn, count = invert(z, parameters)
    return (
        dm[0] >= m[1] + n[1] + PAD,
        dn[0] >= right[1] - n[0] + PAD,
        count == (1, 1) and dn[1] + n[1] + PAD <= right[0],
    )


def run(birth, dialogue, retag):
    pars = training(dialogue, retag)
    counts = {}
    masks, actual, _, _ = windows(read(birth), False, counts)
    out = Counter()
    for name, row, disjoint, v in masks:
        raw = features(v.right, v.m, v.n, v.duration_m, v.duration_n, counts[row])
        z = tuple(max(-5, min(5, (q - mu) / sd)) for q, (mu, sd) in zip(raw, pars))
        clipped = {j for j, val in enumerate(z) if abs(val) == 5}
        out["masks"] += 1
        out["clipped_first_five"] += len(clipped - {5})
        out["rows_clipped_first_five"] += int(bool(clipped - {5}))
        out["count_clipped"] += int(5 in clipped)
        lower, upper, third = certify(z, pars)
        original = certify(tuple((q - mu) / sd for q, (mu, sd) in zip(raw, pars)), pars)
        assert all(not a or b for a, b in zip((lower, upper, third), original))
        assert not (upper and (lower or third))
        out["lower"] += int(lower)
        out["upper"] += int(upper)
        out["extra"] += int(third and not lower)
        out["unclipped_only"] += int(
            (lower and not clipped & {1, 2, 3}) or (upper and not clipped & {0, 2, 4})
        )
        duration, n_start = actual[row]
        out["errors"] += int((lower or third) and duration < n_start or upper and duration >= n_start)
    return dict(training=326, transformed=out)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for k in ("birth", "dialogue", "retag"):
        ap.add_argument(k, type=Path)
    args = ap.parse_args()
    if not __debug__:
        raise RuntimeError("Run without optimization")
    print(json.dumps(run(**vars(args)), indent=2, sort_keys=True))
