#!/usr/bin/env python3
"""Ornaments and chorus change: the published test, then position held fixed.

Reproduces the ornament analysis of Sharma et al. (2024) from the dialogue
table and the authors' ornament labels, then asks whether the result survives
when a coda's position in its block and its own overlap state are held fixed,
and whether the same test run backwards in time gives the same answer.

Plan: experiments/ornament-change-plan.md. Standard library only.
"""
import argparse
import csv
import hashlib
import math
import pickle
import pickletools
import random
import sys
from collections import Counter, namedtuple

SHA_DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SHA_ORNAMENTS = "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d"

SEED = 1034
PERMS = 10000
CALIBRATION_PERMS = 2000
ALPHA = 0.05
MIN_INFORMATIVE = 50
MIN_DATE_ORNAMENTS = 5

BLOCK_GAP = 12.0      # published: a block breaks at 12 s between consecutive starts
PAIR_GAP = 2.0        # published: two codas starting within 2 s are both flagged
SEQUENCE_GAP = 8.0    # published: a call sequence breaks at 8 s (position tables)
LABEL_WINDOW = 10.0   # the paper's sentence: nearest neighbour within ten seconds

DATES = {
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
    "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
    "sw090b": "2015-03-31", "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-07", "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
    "sw114b": "2014-04-24", "sw115b": "2016-04-24", "sw119a": "2014-04-29",
    "sw119b": "2014-04-29", "sw133a": "2016-05-12", "sw133b": "2016-05-12",
    "sw134a": "2016-05-13",
}
DEVELOPMENT = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
               "2015-03-19", "2015-03-26", "2015-03-31"}

Row = namedtuple("Row", "book whale t clicks")
Rec = namedtuple("Rec", "idx book orn change flag pos final")


# ---------------------------------------------------------------- inputs

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_dialogues(path):
    with open(path, newline="") as f:
        return [Row(r["REC"][:6], int(r["Whale"]), float(r["TsTo"]), int(r["nClicks"]))
                for r in csv.DictReader(f)]


SAFE_OPS = {"PROTO", "FRAME", "EMPTY_LIST", "BINPUT", "LONG_BINPUT", "MEMOIZE",
            "MARK", "BININT1", "APPENDS", "APPEND", "STOP"}


def load_labels(path):
    """Read a pickled flat list of 0/1 without unpickling it.

    pickletools.genops only parses the opcode stream; it builds no object and
    imports nothing. Any opcode other than those that make a flat list of
    small integers is refused.
    """
    with open(path, "rb") as f:
        data = f.read()
    labels = []
    for op, arg, _ in pickletools.genops(data):
        if op.name not in SAFE_OPS:
            raise ValueError(f"unexpected pickle opcode {op.name}; refusing to read")
        if op.name == "BININT1":
            if arg not in (0, 1):
                raise ValueError(f"label {arg!r} is not 0 or 1")
            labels.append(arg)
    return labels


# ---------------------------------------------------------------- published algorithm

def file_blocks(rows, gap=BLOCK_GAP):
    """Consecutive rows of one deployment with less than `gap` s between starts."""
    blocks, cur = [], [0]
    for i in range(1, len(rows)):
        if rows[i].book == rows[i - 1].book and rows[i].t - rows[i - 1].t < gap:
            cur.append(i)
        else:
            blocks.append(cur)
            cur = [i]
    blocks.append(cur)
    return blocks


def pair_flags(rows, ids, two_roles=False):
    """Scan from the block start; two consecutive codas within 2 s are both 1."""
    flags, j = [], 0
    while j < len(ids):
        if j == len(ids) - 1:
            flags.append(0)
            j += 1
            continue
        a, b = rows[ids[j]], rows[ids[j + 1]]
        if b.t - a.t < PAIR_GAP and (not two_roles or a.whale != b.whale):
            flags += [1, 1]
            j += 2
        else:
            flags.append(0)
            j += 1
    return flags


def pos_class(j, n):
    if j == 0:
        return "first"
    if j == n - 1:
        return "last"
    if j <= 3:
        return "early"
    if j >= n - 5:
        return "late"
    return "middle"


def records(rows, labels, blocks, two_roles=False, backwards=False):
    """One record per coda that enters the published comparison.

    Ornamented codas: all, in blocks of non-zero duration. Others: only those
    with no ornament at positions j-4..j+3 (final position excluded), as in
    the notebook. `backwards` mirrors the block in time after the flags are
    computed, so outcome, control window and position class are all mirrored.
    """
    out = []
    for ids in blocks:
        n = len(ids)
        if rows[ids[-1]].t - rows[ids[0]].t == 0:
            continue
        flags = pair_flags(rows, ids, two_roles)
        if backwards:
            ids, flags = ids[::-1], flags[::-1]
        for j in range(n):
            orn = labels[ids[j]] == 1
            if not orn:
                window = [labels[k] for k in ids[max(0, j - 4):min(n - 1, j + 4)]]
                if not window or max(window) != 0:
                    continue
            change = (1 - flags[j]) in flags[j:min(n - 1, j + 5)] or j == n - 1
            out.append(Rec(ids[j], rows[ids[j]].book, orn, change, flags[j],
                           pos_class(j, n), j == n - 1))
    return out


def next_same_whale(rows, i):
    """The notebook's getNextCoda, including its one-row look past a deployment."""
    whale, book = rows[i].whale, rows[i].book
    last = len(rows) - 1
    book_next = rows[min(last, i + 1)].book
    while i < last and book == book_next:
        i += 1
        book_next = rows[i].book
        if rows[i].whale == whale:
            return i
    return -1


def sequence_blocks(rows):
    """The notebook's per-whale call sequences (8 s), for the position tables."""
    blocks, cur = [], []
    remaining = [True] * len(rows)
    prev_book, prev_t = rows[0].book, rows[0].t
    for start in range(len(rows)):
        if not remaining[start]:
            continue
        i = start
        remaining[i] = False
        while i != -1:
            if rows[i].book == prev_book and rows[i].t - prev_t < SEQUENCE_GAP:
                cur.append(i)
            else:
                blocks.append(cur)
                cur = [i]
            prev_book, prev_t = rows[i].book, rows[i].t
            i = next_same_whale(rows, i)
            if i != -1:
                if not remaining[i]:
                    raise RuntimeError("row reached twice")
                remaining[i] = False
        blocks.append(cur)
        cur = []
    return blocks


def position_tables(rows, labels):
    orn, base = [], []
    for ids in sequence_blocks(rows):
        if len(ids) < 2:
            continue
        span = rows[ids[-1]].t - rows[ids[0]].t
        for i in ids:
            if labels[i] == 1:
                orn.append(0 if span == 0 else (rows[i].t - rows[ids[0]].t) / span)
            elif span != 0:
                base.append((rows[i].t - rows[ids[0]].t) / span)
    start = (sum(x == 0 for x in orn), sum(x == 0 for x in base),
             sum(x != 0 for x in orn), sum(x != 0 for x in base))
    end = (sum(x == 1 for x in orn), sum(x == 1 for x in base),
           sum(x != 1 for x in orn), sum(x != 1 for x in base))
    return start, end


# ---------------------------------------------------------------- statistics

def lcomb(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher(a, b, c, d):
    """Two-sided Fisher exact p for [[a, c], [b, d]], as scipy defines it."""
    n1, n2, m = a + b, c + d, a + c
    lo, hi = max(0, m - n2), min(n1, m)
    if lo == hi:
        return 1.0
    total = lcomb(n1 + n2, m)
    logp = lambda x: lcomb(n1, x) + lcomb(n2, m - x) - total
    obs = logp(a)
    return min(1.0, sum(math.exp(logp(x)) for x in range(lo, hi + 1)
                        if logp(x) <= obs + 1e-7))


def ratio(a, b, c, d):
    return float("inf") if b * c == 0 and a * d > 0 else (
        float("nan") if b * c == 0 else a * d / (b * c))


def table(recs):
    a = sum(r.orn and r.change for r in recs)
    b = sum(r.orn and not r.change for r in recs)
    c = sum(not r.orn and r.change for r in recs)
    d = sum(not r.orn and not r.change for r in recs)
    return a, b, c, d


Strat = namedtuple("Strat", "obs expected p mh informative strata")


def stratified(recs, seed, perms=PERMS):
    """Permute the ornament label within position x own-flag strata.

    Statistic: ornamented codas followed by a change. Two-sided p: the share
    of permutations at least as far from the permutation mean as the observed
    count, counting the observed arrangement itself.
    """
    groups = {}
    for r in recs:
        groups.setdefault((r.pos, r.flag), []).append(r)
    obs, expected, num, den, informative = 0, 0.0, 0.0, 0.0, 0
    pools, rows_out = [], []
    for key in sorted(groups):
        a, b, c, d = table(groups[key])
        n, k, m = a + b + c + d, a + b, a + c
        obs += a
        expected += k * m / n
        num += a * d / n
        den += b * c / n
        if c > 0 and d > 0:
            informative += k
        if 0 < k < n and 0 < m < n:
            pools.append(([1] * m + [0] * (n - m), k))
        else:
            pools.append((None, a))
        rows_out.append((key, a, b, c, d))
    rng = random.Random(seed)
    distance = abs(obs - expected) - 1e-9
    extreme = 0
    for _ in range(perms):
        t = 0
        for pool, k in pools:
            t += k if pool is None else sum(rng.sample(pool, k))
        if abs(t - expected) >= distance:
            extreme += 1
    mh = float("inf") if den == 0 and num > 0 else (float("nan") if den == 0 else num / den)
    return Strat(obs, expected, (1 + extreme) / (1 + perms), mh, informative, rows_out)


def verdict(forward, backward):
    if forward.informative < MIN_INFORMATIVE:
        return "ABSTAIN"
    if forward.p >= ALPHA:
        return "POSITION ACCOUNTS FOR IT"
    if forward.obs > forward.expected and backward.p >= ALPHA:
        return "SURVIVES"
    if backward.p < ALPHA and backward.obs > backward.expected:
        return "MARKS AN UNSTABLE STRETCH, NO DIRECTION"
    return "MIXED"


def recompute_labels(rows, either=False):
    """The paper's sentence: one more click than the nearest preceding or
    following coda of the same role within ten seconds, same deployment.
    `either` is the looser reading: one more than the preceding or the
    following one."""
    chains = {}
    for i, r in enumerate(rows):
        chains.setdefault((r.book, r.whale), []).append(i)
    labels = [0] * len(rows)
    for ids in chains.values():
        ids = sorted(ids, key=lambda i: (rows[i].t, i))
        for p, i in enumerate(ids):
            near = []
            for q in (p - 1, p + 1):
                if 0 <= q < len(ids):
                    gap = abs(rows[ids[q]].t - rows[i].t)
                    if gap <= LABEL_WINDOW:
                        near.append((gap, q, ids[q]))
            if not near:
                continue
            near.sort()
            chosen = near if either else near[:1]
            if any(rows[i].clicks == rows[k].clicks + 1 for _, _, k in chosen):
                labels[i] = 1
    return labels


# ---------------------------------------------------------------- report

def fmt(x):
    return "n/a" if x != x else ("inf" if x == float("inf") else f"{x:.2f}")


def show_table(name, t):
    a, b, c, d = t
    share = lambda x, y: f"{x}/{x + y} = {x / (x + y):.3f}" if x + y else "0/0"
    print(f"{name}: ornamented {share(a, b)} followed by a change; "
          f"others {share(c, d)}; odds ratio {fmt(ratio(*t))}, Fisher p {fisher(*t):.4f}")


def show_strat(name, s, detail=True):
    print(f"{name}: {s.obs} ornamented codas followed by a change, {s.expected:.1f} expected "
          f"within strata; Mantel-Haenszel odds ratio {fmt(s.mh)}, permutation p {s.p:.4f}; "
          f"{s.informative} ornamented codas in informative strata")
    if detail:
        for (pos, flag), a, b, c, d in s.strata:
            print(f"    {pos:<6} flag {flag}: ornamented {a}/{a + b}, others {c}/{c + d}")


def analyse(rows, labels, seed, perms=PERMS, two_roles=False, quiet=False):
    blocks = file_blocks(rows)
    fwd = records(rows, labels, blocks, two_roles)
    bwd = records(rows, labels, blocks, two_roles, backwards=True)
    return fwd, bwd, stratified(fwd, seed, perms), stratified(bwd, seed + 1, perms)


def report(rows, labels):
    print(f"rows {len(rows)}, ornament labels {len(labels)} with {sum(labels)} ones, "
          f"deployments {len({r.book for r in rows})}, "
          f"dates {len({DATES[r.book] for r in rows})}")
    blocks = file_blocks(rows)
    print(f"blocks {len(blocks)}; with more than one coda {sum(len(b) > 1 for b in blocks)}")

    fwd, bwd, c2, c3 = analyse(rows, labels, SEED)
    print("\nR0 reproduction")
    show_table("  change after", table(fwd))
    print("  published      : 93/150 and 1524/2985, odds ratio 1.56, p 0.0094")
    start, end = position_tables(rows, labels)
    print(f"  sequence start : {start}, odds ratio {fmt(ratio(*start))}, p {fisher(*start):.4f}"
          "   published (41, 594, 100, 2893)")
    print(f"  sequence end   : {end}, odds ratio {fmt(ratio(*end))}, p {fisher(*end):.4f}"
          "   published (37, 598, 104, 2889)")

    print("\nC1 without the block-end clause")
    orn_final = sum(r.final for r in fwd if r.orn)
    oth_final = sum(r.final for r in fwd if not r.orn)
    n_orn, n_oth = sum(r.orn for r in fwd), sum(not r.orn for r in fwd)
    print(f"  block-final: ornamented {orn_final}/{n_orn} = {orn_final / n_orn:.3f}, "
          f"others {oth_final}/{n_oth} = {oth_final / n_oth:.3f}")
    show_table("  block-final codas removed", table([r for r in fwd if not r.final]))

    print("\nC2 position and own flag held fixed (primary)")
    show_strat("  forward", c2)
    print("\nC3 the same test backwards in time")
    show_table("  raw backwards", table(bwd))
    show_strat("  backwards", c3)
    print(f"\nREADING: {verdict(c2, c3)}")

    print("\nC4 unit")
    by_date = {}
    for r in fwd:
        by_date.setdefault(DATES[r.book], []).append(r)
    for k, date in enumerate(sorted(by_date)):
        recs = by_date[date]
        a, b, c, d = table(recs)
        line = (f"  {date} {'dev  ' if date in DEVELOPMENT else 'later'} "
                f"ornamented {a}/{a + b}, others {c}/{c + d}, raw odds ratio {fmt(ratio(a, b, c, d))}")
        if a + b >= MIN_DATE_ORNAMENTS:
            s = stratified(recs, SEED + 100 + k, 1)
            line += f", within strata {s.obs} vs {s.expected:.1f}, MH odds ratio {fmt(s.mh)}"
        print(line)
    dev = [r for r in fwd if DATES[r.book] in DEVELOPMENT]
    later = [r for r in fwd if DATES[r.book] not in DEVELOPMENT]
    show_strat("  seven development dates", stratified(dev, SEED + 10), detail=False)
    show_strat("  six later dates        ", stratified(later, SEED + 11), detail=False)
    size = Counter(r.book for r in rows)
    keep = {}
    for book in sorted(size):
        date = DATES[book]
        if date not in keep or size[book] > size[keep[date]]:
            keep[date] = book
    one = [r for r in fwd if keep[DATES[r.book]] == r.book]
    print(f"  one deployment per date keeps {sorted(keep.values())}")
    show_table("  one deployment per date, raw", table(one))
    show_strat("  one deployment per date", stratified(one, SEED + 12), detail=False)

    print("\nC5 labels recomputed from the paper's sentence")
    for name, either in (("nearest neighbour", False), ("either neighbour", True)):
        mine = recompute_labels(rows, either)
        both = sum(1 for x, y in zip(labels, mine) if x and y)
        print(f"  {name}: {sum(mine)} ornaments; {both} shared with the authors' {sum(labels)}, "
              f"{sum(labels) - both} only theirs, {sum(mine) - both} only recomputed")
    mine = recompute_labels(rows)
    f5, b5, s5, t5 = analyse(rows, mine, SEED + 20)
    show_table("  nearest neighbour, as published", table(f5))
    show_strat("  nearest neighbour, forward", s5, detail=False)
    show_strat("  nearest neighbour, backwards", t5, detail=False)

    print("\nC6 a pair needs two different roles")
    f6, b6, s6, t6 = analyse(rows, labels, SEED + 30, two_roles=True)
    same = sum(1 for ids in blocks for j in range(len(ids) - 1)
               if rows[ids[j + 1]].t - rows[ids[j]].t < PAIR_GAP
               and rows[ids[j + 1]].whale == rows[ids[j]].whale)
    close = sum(1 for ids in blocks for j in range(len(ids) - 1)
                if rows[ids[j + 1]].t - rows[ids[j]].t < PAIR_GAP)
    print(f"  consecutive codas within 2 s: {close}, of which {same} share a role")
    show_table("  as published", table(f6))
    show_strat("  forward", s6, detail=False)
    show_strat("  backwards", t6, detail=False)


# ---------------------------------------------------------------- synthetic worlds

def synthetic(rng, mode, n_blocks=260):
    """Blocks of solo and duet stretches with ornaments placed by a known rule.

    edges    ornaments and state switches both favour block edges; no link
    gradient both fall off smoothly from the edges, so coarse strata leak
    effect   edges, plus an ornament makes the state switch at the next event
    unstable ornaments favour stretches where the state flips often
    """
    rows, labels, t = [], [], 0.0
    for b in range(n_blocks):
        book = "syn%03d" % (b // 26)
        t += 60 + 200 * rng.random()
        n_events = 1 + min(60, int(rng.expovariate(1 / 12.0)))
        duet, unstable, force = rng.random() < 0.5, 0, False
        for e in range(n_events):
            edge_dist = min(e, n_events - 1 - e)
            if mode == "unstable":
                if unstable == 0 and rng.random() < 0.06:
                    unstable = 6
                hazard = 0.45 if unstable else 0.04
            elif mode == "gradient":
                hazard = 0.05 + 0.35 * math.exp(-edge_dist / 2.0)
            else:
                hazard = 0.35 if edge_dist < 2 else 0.05
            if e > 0 and (force or rng.random() < hazard):
                duet = not duet
            force = False
            emitted = [(1, t)]
            if duet:
                emitted.append((2, t + 0.2 + 1.3 * rng.random()))
            for n, (who, when) in enumerate(emitted):
                if mode == "unstable":
                    p = 0.15 if unstable else 0.015
                elif mode == "gradient":
                    p = 0.01 + 0.2 * math.exp(-edge_dist / 2.0)
                else:
                    first = e == 0 and n == 0
                    last = e == n_events - 1 and n == len(emitted) - 1
                    p = 0.20 if first or last else 0.02
                orn = rng.random() < p
                rows.append(Row(book, who, when, 6 if orn else 5))
                labels.append(int(orn))
                if orn and mode == "effect" and rng.random() < 0.7:
                    force = True
            if unstable:
                unstable -= 1
            t = emitted[-1][1] + 3.0 + 1.5 * rng.random()
    return rows, labels


def calibrate(worlds):
    print(f"calibration: {worlds} synthetic worlds per rule, {CALIBRATION_PERMS} permutations each")
    for mode in ("edges", "gradient", "effect", "unstable"):
        rng = random.Random(SEED + sum(map(ord, mode)))
        tally, raw = Counter(), 0
        for w in range(worlds):
            rows, labels = synthetic(rng, mode)
            fwd, bwd, s, t = analyse(rows, labels, SEED + w, CALIBRATION_PERMS)
            a, b, c, d = table(fwd)
            raw += fisher(a, b, c, d) < ALPHA and ratio(a, b, c, d) > 1
            tally[verdict(s, t)] += 1
        print(f"  {mode:<8} published test flags {raw}/{worlds}; readings "
              + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))


def self_test():
    # Fisher against the three tables printed in the authors' notebook.
    assert abs(fisher(93, 57, 1524, 1461) - 0.009367637518872752) < 1e-9
    assert abs(ratio(93, 57, 1524, 1461) - 1.564131786158309) < 1e-12
    assert abs(fisher(41, 100, 594, 2893) - 0.0006029808644194587) < 1e-10
    assert abs(fisher(37, 104, 598, 2889) - 0.008848782517951641) < 1e-9

    # Flags and outcomes on a block worked by hand.
    times = [0.0, 4.0, 4.5, 8.0, 12.0, 12.4, 13.0, 17.0]
    rows = [Row("syn000", 1 + i % 2, t, 5) for i, t in enumerate(times)]
    ids = list(range(len(rows)))
    assert file_blocks(rows) == [ids]
    assert pair_flags(rows, ids) == [0, 1, 1, 0, 1, 1, 0, 0]
    labels = [0, 0, 0, 1, 0, 0, 0, 0]
    recs = {r.idx: r for r in records(rows, labels, [ids])}
    # Every other coda has the ornament inside its window j-4..j+3, so only it enters.
    assert sorted(recs) == [3], sorted(recs)
    assert recs[3].change and recs[3].flag == 0 and recs[3].pos == "early"
    back = {r.idx: r for r in records(rows, labels, [ids], backwards=True)}
    # Mirrored, the window is j-3..j+4 in recording order, so the last coda enters too.
    assert sorted(back) == [3, 7], sorted(back)
    assert back[3].change and back[3].pos == "late"
    assert back[7].change and back[7].pos == "first" and not back[7].final
    # No ornament: flags 0 1 1 0. The final position is never looked at, so the
    # pair sees no change ahead of it; the last coda counts as a change by rule.
    quiet = records(rows[:4], [0, 0, 0, 0], [[0, 1, 2, 3]])
    assert [r.change for r in quiet] == [True, False, False, True]
    assert [r.final for r in quiet] == [False, False, False, True]
    # Backwards the pair looks at flags 1 1 and the first coda counts by rule.
    mirror = {r.idx: r.change for r in records(rows[:4], [0, 0, 0, 0], [[0, 1, 2, 3]], backwards=True)}
    assert mirror == {3: True, 2: False, 1: False, 0: True}, mirror
    assert pair_flags(rows, ids, two_roles=True) == pair_flags(rows, ids)
    same = [Row("syn000", 1, t, 5) for t in times]
    assert pair_flags(same, ids, two_roles=True) == [0] * 8
    assert [pos_class(j, 12) for j in range(12)] == (
        ["first"] + ["early"] * 3 + ["middle"] * 3 + ["late"] * 4 + ["last"])

    # A block never crosses deployments or a 12 s gap.
    two = [Row("syn000", 1, 0.0, 5), Row("syn000", 2, 13.0, 5), Row("syn001", 1, 14.0, 5)]
    assert file_blocks(two) == [[0], [1], [2]]

    # The label reader walks opcodes only and refuses anything but a 0/1 list.
    import os
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        good, bad = os.path.join(tmp, "good.p"), os.path.join(tmp, "bad.p")
        with open(good, "wb") as f:
            pickle.dump([0, 1, 0, 0, 1], f, protocol=3)
        with open(bad, "wb") as f:
            pickle.dump([0, 1, "x"], f, protocol=3)
        assert load_labels(good) == [0, 1, 0, 0, 1]
        try:
            load_labels(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("a non-integer label was accepted")

    # Recomputed labels: one more click than the nearest neighbour of the role.
    seq = [Row("syn000", 1, 0.0, 5), Row("syn000", 1, 4.0, 6), Row("syn000", 1, 8.0, 5),
           Row("syn000", 1, 30.0, 6), Row("syn000", 2, 8.5, 4)]
    assert recompute_labels(seq) == [0, 1, 0, 0, 0]

    # Three planted worlds give three different readings.
    expected = {"edges": "POSITION ACCOUNTS FOR IT", "effect": "SURVIVES",
                "unstable": "MARKS AN UNSTABLE STRETCH, NO DIRECTION"}
    for mode, want in expected.items():
        rows, labels = synthetic(random.Random(SEED + len(mode)), mode)
        fwd, bwd, s, t = analyse(rows, labels, SEED, CALIBRATION_PERMS)
        got = verdict(s, t)
        print(f"  {mode:<8} raw odds ratio {fmt(ratio(*table(fwd)))}, forward p {s.p:.4f}, "
              f"backwards p {t.p:.4f} -> {got}")
        assert got == want, (mode, got)
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dialogues", help="path to sperm-whale-dialogues.csv (S01)")
    ap.add_argument("--ornaments", help="path to the authors' ornaments.p (S01)")
    ap.add_argument("--self-test", action="store_true", help="run on hand-made and synthetic data")
    ap.add_argument("--calibrate", type=int, metavar="N", help="readings over N synthetic worlds per rule")
    ap.add_argument("--no-checksum", action="store_true", help="skip the input checksums")
    args = ap.parse_args()
    if args.self_test:
        self_test()
    if args.calibrate:
        calibrate(args.calibrate)
    if args.self_test or args.calibrate:
        return
    if not (args.dialogues and args.ornaments):
        ap.error("--dialogues and --ornaments are required")
    if not args.no_checksum:
        for path, want in ((args.dialogues, SHA_DIALOGUES), (args.ornaments, SHA_ORNAMENTS)):
            if sha256(path) != want:
                sys.exit(f"checksum mismatch for {path.rsplit('/', 1)[-1]}")
    rows, labels = load_dialogues(args.dialogues), load_labels(args.ornaments)
    if len(rows) != len(labels):
        sys.exit(f"{len(rows)} rows but {len(labels)} labels")
    report(rows, labels)


if __name__ == "__main__":
    main()
