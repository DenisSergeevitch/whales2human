"""Verify both sides of the 5% cutoff in any of the 12 sensitivity graphs."""

import json
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

from check import packing, require
from graph import abstract, edges_of


def design(cover, exchange, outside, size, discount):
    """Return equally likely lists of size |cover| - discount, with repetitions."""
    k = len(cover) - discount
    regular = size - discount
    require(discount * len(exchange) <= regular, "too many exchanges")
    rows = [cover.copy() for _ in range(regular)]
    rows.extend((cover - exchange) | outside for _ in range(discount))
    for i, v in enumerate(sorted(exchange) * discount):
        rows[i].remove(v)
    rest = sorted(cover - exchange)
    cursor = 0
    for row in rows:
        while len(row) > k:
            row.remove(rest[cursor % len(rest)])
            cursor += 1
        require(len(row) == k, "panel size")
    return rows


def certify(groups, fail, proof):
    g, order = abstract(groups, fail, ())
    singles = g["singles"]
    events = set(edges_of(g))
    blocks = [(i,) for i in range(singles)] + proof["blocks"]
    cost, a = packing(blocks, events)
    k = int(cost)
    scale = int(a)
    require(k == cost and scale == a, "non-integer packing")
    cover = set(range(singles)) | {v for b in proof["blocks"] for v in b[1:]}
    require(len(cover) == k and all(cover.intersection(e) for e in events), "not a cover")
    # Exchange some vertices for all their outside neighbors, excluding
    # redundant failures. The packing bounds the best possible saving.
    exchange = set(proof["exchange"])
    require(exchange <= cover - set(range(singles)), "exchange outside cover")
    outside = {v for e in events if exchange.intersection(e) for v in e if v not in cover}
    require(len(exchange) - len(outside) == scale - k, "wrong exchange")
    risk = []
    for saved in (scale // 20, scale // 20 + 1):
        plans = design(cover, exchange, outside, scale, saved)
        # Check every actual failure including supersets of singleton losses.
        hit = Counter()
        for j, rows in enumerate(plans):
            for v in rows:
                hit[order[v]] |= 1 << j
        misses = max(scale - (hit[e[0]] | hit[e[-1]]).bit_count() for e in fail)
        require(misses == saved, "lower and upper risks differ")
        risk.append(F(misses, scale))
    require(risk[0] <= F(1, 20) < risk[1], "threshold not bracketed")
    return dict(
        failures=len(fail),
        singletons=singles,
        pairs=len(events) - singles,
        zero=k,
        five=k - scale // 20,
        risk=str(risk[0]),
        risk_one_less=str(risk[1]),
    )


def verify(groups, families, name):
    table = json.loads((Path(__file__).parent / "brackets.json").read_text())
    return {
        end: certify(groups, fail, table[name + "_" + end])
        for end, fail in zip(("listed", "file", "both"), families, strict=True)
    }
