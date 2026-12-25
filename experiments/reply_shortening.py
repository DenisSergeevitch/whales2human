#!/usr/bin/env python3
"""Does a reply shorten the caller's next coda?  (T-NEW, plan: reply-shortening-plan.md)

A whale makes two codas in a row, p then q. The question is whether q is
shorter, given p, when another role started a coda in between. The script
keeps one view of each exchange, builds the pairs, scores the revised
instrument of the plan (symmetric neighbours, cross-fitted residual) and the
instrument as first frozen, and can run both on synthetic worlds whose
answer is known.

Standard library only.

    python3 -I experiments/reply_shortening.py --self-test
    python3 -I experiments/reply_shortening.py --calibrate 200
    python3 -I experiments/reply_shortening.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
import random
import sys
from bisect import bisect_left
from collections import Counter, defaultdict, namedtuple

SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SEED = 20261222
PERMS = 10000
CALIBRATION_PERMS = 1000
ALPHA = 0.05
MIN_GAP, MAX_GAP = 1.5, 8.0     # seconds between the starts of p and q
EDGE = 0.5                      # seconds; a start this close to p or q is a co-onset
CONTEXT = 20.0                  # another role must have started this recently before p
MIN_CLASS = 100                 # pairs per class in informative strata, or abstain
MIN_DATES = 4                   # qualifying dates, or abstain
MIN_DATE_CLASS = 5              # pairs per class for a date to qualify
VIEW_TOLERANCE = 0.03           # seconds, duplicate-view rule
VIEW_MIN_HITS = 4
VIEW_MIN_SHARE = 0.8
LARGEST = "2015-03-02"

DATES = {
    "061b": "2015-03-02", "078a": "2015-03-19", "078b": "2015-03-19", "078c": "2015-03-19",
    "085a": "2015-03-26", "090a": "2015-03-31", "090b": "2015-03-31", "091a": "2015-04-01",
    "091b": "2015-04-01", "097a": "2015-04-07", "100a": "2015-04-10", "100b": "2015-04-10",
    "106a": "2014-04-16", "106b": "2014-04-16", "114a": "2014-04-24", "114b": "2014-04-24",
    "115b": "2016-04-24", "119a": "2014-04-29", "119b": "2014-04-29", "133a": "2016-05-12",
    "133b": "2016-05-12", "134a": "2016-05-13",
}
DEVELOPMENT = ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
               "2015-03-19", "2015-03-26", "2015-03-31")

Coda = namedtuple("Coda", "on end role clicks dur")
Result = namedtuple("Result", "t p n1 n0 used dropped lo hi weight")


# ---------------------------------------------------------------- input

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path, check=True):
    if check and sha256(path) != SHA256:
        sys.exit("dialogue file does not match the pinned SHA-256")
    recs = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            on, dur = float(r["TsTo"]), float(r["Duration"])
            recs[r["REC"]].append(Coda(on, on + dur, r["Whale"], int(r["nClicks"]), dur))
    return {k: sorted(v) for k, v in recs.items()}


def tag(rec):
    return rec[2:6]


def date(rec):
    return DATES[tag(rec)]


# ---------------------------------------------------------------- one view per exchange

def shared_onsets(a, b):
    """How many onsets of a coincide with onsets of b at the commonest offset."""
    ta, tb = [c.on for c in a], [c.on for c in b]
    votes = Counter(round(y - x, 1) for x in ta for y in tb)
    guess = votes.most_common(1)[0][0]
    close = sorted(y - x for x in ta for y in tb if abs(y - x - guess) <= 0.25)
    offset = close[len(close) // 2]
    hits = 0
    for x in ta:
        i = bisect_left(tb, x + offset)
        if any(0 <= j < len(tb) and abs(tb[j] - x - offset) <= VIEW_TOLERANCE for j in (i - 1, i)):
            hits += 1
    return offset, hits


def one_view(recs):
    """Drop every recording that repeats a larger one from another tag that day."""
    links = []
    for a, b in itertools.combinations(sorted(recs), 2):
        if date(a) != date(b) or tag(a) == tag(b):
            continue
        offset, hits = shared_onsets(recs[a], recs[b])
        if hits >= VIEW_MIN_HITS and hits / min(len(recs[a]), len(recs[b])) >= VIEW_MIN_SHARE:
            links.append((a, b, offset, hits))
    parent = {k: k for k in recs}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for a, b, _, _ in links:
        parent[find(a)] = find(b)
    groups = defaultdict(list)
    for k in recs:
        groups[find(k)].append(k)
    kept = {}
    for members in groups.values():
        keep = sorted(members, key=lambda k: (-len(recs[k]), k))[0]
        kept[keep] = recs[keep]
    return kept, links


def one_tag_per_date(recs):
    rows = Counter()
    for k, v in recs.items():
        rows[(date(k), tag(k))] += len(v)
    best = {}
    for (d, t), n in sorted(rows.items(), key=lambda kv: (-kv[1], kv[0])):
        best.setdefault(d, t)
    return {k: v for k, v in recs.items() if best[date(k)] == tag(k)}


# ---------------------------------------------------------------- pairs

def click_class(n):
    return 0 if n <= 4 else 1 if n == 5 else 2


def gap_bin(g):
    return 0 if g <= 3 else 1 if g <= 5 else 2


def build_pairs(recs, context=True):
    """Every pair of successive codas of one role, with the flags both instruments use."""
    out = []
    for rec in sorted(recs):
        codas = recs[rec]
        last = {}
        for i, q in enumerate(codas):
            j = last.get(q.role)
            last[q.role] = i
            if j is None:
                continue
            p = codas[j]
            g = q.on - p.on
            if not (0 < g <= MAX_GAP) or p.dur <= 0 or q.dur <= 0:
                continue
            others = [c for c in codas if c.role != p.role]
            starts = [c.on for c in others]

            def any_start(lo, hi):
                return any(lo <= t < hi for t in starts)

            has_context = any_start(p.on - CONTEXT, p.on - EDGE)
            if context and not has_context:
                continue
            item = {
                "rec": rec, "date": date(rec), "role": p.role, "gap": g, "gb": gap_bin(g),
                "cc": click_class(p.clicks), "xp": math.log(p.dur), "xq": math.log(q.dur),
                "d": math.log(q.dur / p.dur), "p": p, "q": q,
                "clicks": (p.clicks > q.clicks) - (p.clicks < q.clicks),
                "context": has_context,
            }
            # the instrument as first frozen
            reply0 = [c for c in others if p.on + EDGE <= c.on < q.on]
            present0 = any_start(p.on - EDGE, q.on) or any(
                c.on < p.on - EDGE and c.end > p.on - EDGE for c in others)
            item["class0"] = "answered" if reply0 else ("co-onset" if present0 else "unanswered")
            window = g - EDGE
            item["followed0"] = any_start(q.end, q.end + window)
            item["early0"] = any(c.on <= q.on - 0.3 for c in reply0)
            # the revised instrument: windows that mirror each other around the pair
            item["eligible"] = g > MIN_GAP
            item["mid"] = any_start(p.on + EDGE, q.on - EDGE)
            item["prev"] = any_start(p.on - g + EDGE, p.on - EDGE)
            item["next"] = any_start(q.on + EDGE, q.on + g - EDGE)
            item["cop"] = any_start(p.on - EDGE, p.on + EDGE)
            item["coq"] = any_start(q.on - EDGE, q.on + EDGE)
            item["symmetric"] = item["prev"] == item["next"] and item["cop"] == item["coq"]
            mid = [c for c in others if p.on + EDGE <= c.on < q.on - EDGE]
            after = [c for c in others if c.on >= q.end]
            item["reply_dur"] = mid[-1].dur if mid and mid[-1].dur > 0 else None
            item["after_dur"] = after[0].dur if after and after[0].dur > 0 else None
            out.append(item)
    # the same role's previous change, where the pairs chain
    by_q = {(x["rec"], x["role"], x["q"].on): x for x in out}
    for x in out:
        before = by_q.get((x["rec"], x["role"], x["p"].on))
        x["trend"] = None if before is None else (before["d"] > 0) - (before["d"] < 0)
    return out


# ---------------------------------------------------------------- what p alone predicts

def fit(items):
    """ln(dur q) = a[click class of p] + b * ln(dur p), least squares."""
    groups = defaultdict(list)
    for x in items:
        groups[x["cc"]].append(x)
    sxx = sxy = 0.0
    means = {}
    for c, g in groups.items():
        mp = sum(x["xp"] for x in g) / len(g)
        mq = sum(x["xq"] for x in g) / len(g)
        means[c] = (mp, mq)
        sxx += sum((x["xp"] - mp) ** 2 for x in g)
        sxy += sum((x["xp"] - mp) * (x["xq"] - mq) for x in g)
    b = sxy / sxx if sxx > 0 else 0.0
    return {c: mq - b * mp for c, (mp, mq) in means.items()}, b


def add_residuals(items, train_dates, model=None):
    """Residual of q given p. Each date is predicted from the other training dates."""
    for d in sorted({x["date"] for x in items}):
        if model is None:
            train = [x for x in items if x["date"] in train_dates and x["date"] != d]
            a, b = fit(train)
        else:
            a, b = model
        fallback = sum(a.values()) / len(a) if a else 0.0
        for x in items:
            if x["date"] == d:
                x["e"] = x["xq"] - (a.get(x["cc"], fallback) + b * x["xp"])


# ---------------------------------------------------------------- the statistic

def stratified(items, flag, value, key, perms, seed):
    """Weighted mean over strata of (mean of flagged - mean of unflagged), with a
    two-sided p from shuffling the flag inside strata."""
    cells = defaultdict(lambda: ([], []))
    for x in items:
        cells[key(x)][0 if flag(x) else 1].append(value(x))
    used, dropped, n1, n0 = [], 0, 0, 0
    for k in sorted(cells, key=str):
        yes, no = cells[k]
        if yes and no:
            used.append((yes + no, len(yes)))
            n1 += len(yes)
            n0 += len(no)
        else:
            dropped += 1
    if not used:
        return Result(float("nan"), float("nan"), 0, 0, 0, dropped, float("nan"), float("nan"), 0.0)
    weights = [k * (len(v) - k) / len(v) for v, k in used]
    total_w = sum(weights)

    def statistic(sums):
        t = 0.0
        for (v, k), w, s1, tot in zip(used, weights, sums, totals):
            t += w * (s1 / k - (tot - s1) / (len(v) - k))
        return t / total_w

    totals = [sum(v) for v, _ in used]
    observed = statistic([sum(v[:k]) for v, k in used])
    rng = random.Random(seed)
    null = []
    for _ in range(perms):
        sums = []
        for (v, k), tot in zip(used, totals):
            small = min(k, len(v) - k)
            s = sum(rng.sample(v, small))
            sums.append(s if small == k else tot - s)
        null.append(statistic(sums))
    if not perms:
        return Result(observed, float("nan"), n1, n0, len(used), dropped, float("nan"), float("nan"), total_w)
    extreme = sum(abs(t) >= abs(observed) - 1e-12 for t in null)
    null.sort()
    lo, hi = null[int(0.025 * perms)], null[min(perms - 1, int(0.975 * perms))]
    return Result(observed, (1 + extreme) / (1 + perms), n1, n0, len(used), dropped, lo, hi, total_w)


def key_revised(x):
    return (x["date"], x["gb"], x["prev"], x["cop"])


def revised_set(items):
    return [x for x in items if x["eligible"] and x["symmetric"]]


def by_date(items, flag, value, key):
    rows = []
    for d in sorted({x["date"] for x in items}):
        r = stratified([x for x in items if x["date"] == d], flag, value, key, 0, 0)
        rows.append((d, r))
    return rows


def verdict(primary, dates, without_largest, raw):
    qualifying = [(d, r) for d, r in dates if r.n1 >= MIN_DATE_CLASS and r.n0 >= MIN_DATE_CLASS]
    if primary.n1 < MIN_CLASS or primary.n0 < MIN_CLASS or len(qualifying) < MIN_DATES:
        return "abstain", qualifying
    if primary.p >= ALPHA:
        return "no reply effect detected", qualifying
    need = len(qualifying) if len(qualifying) < 6 else 5
    sign = -1 if primary.t < 0 else 1
    agree = sum(sign * r.t > 0 for _, r in qualifying)
    if agree >= need and sign * without_largest.t > 0 and sign * raw.t > 0:
        return ("shorter after a reply" if sign < 0 else "longer after a reply"), qualifying
    return "mixed", qualifying


def verdict_frozen(p1, p2, p3):
    """The reading table of the first frozen version, on its own three steps."""
    if p1.p >= ALPHA:
        return "no reply effect detected"
    if p2.p < ALPHA and p1.t * p2.t > 0 and p3.p >= ALPHA:
        return "shared state, not a reply"
    if p3.p < ALPHA and p1.t * p3.t > 0:
        return "shorter after a reply" if p1.t < 0 else "longer after a reply"
    return "mixed"


# ---------------------------------------------------------------- report

def line(name, r):
    if r.used == 0:
        return f"  {name:<44} no stratum holds both classes"
    return (f"  {name:<44} T {r.t:+.4f} ({100 * (math.exp(r.t) - 1):+.1f}%)  p {r.p:.4f}  "
            f"pairs {r.n1}/{r.n0}  strata {r.used} (+{r.dropped} one-sided)  "
            f"null 95% {r.lo:+.4f}..{r.hi:+.4f}")


def frozen_steps(items, perms, seed):
    base = [x for x in items if x["class0"] != "co-onset"]
    key0 = lambda x: (x["date"], x["gb"], x["cc"])
    answered = lambda x: x["class0"] == "answered"
    followed = lambda x: x["followed0"]
    d = lambda x: x["d"]
    p1 = stratified(base, answered, d, key0, perms, seed)
    p2 = stratified(base, followed, d, key0, perms, seed + 1)
    p3 = stratified(base, answered, d, lambda x: key0(x) + (x["followed0"],), perms, seed + 2)
    p3b = stratified(base, followed, d, lambda x: key0(x) + (answered(x),), perms, seed + 3)
    return base, p1, p2, p3, p3b


def analyse(recs, dates, train_dates, perms, seed, model=None, full=True, out=print):
    kept, links = one_view(recs)
    kept = {k: v for k, v in kept.items() if date(k) in dates}
    items = build_pairs(kept)
    add_residuals(items, train_dates, model)
    mid = lambda x: x["mid"]
    e = lambda x: x["e"]
    sym = revised_set(items)

    primary = stratified(sym, mid, e, key_revised, perms, seed)
    dates_rows = by_date(sym, mid, e, key_revised)
    without = stratified([x for x in sym if x["date"] != LARGEST], mid, e, key_revised, perms, seed + 10)
    raw = stratified(sym, mid, lambda x: x["d"], key_revised, perms, seed + 40)
    reading, qualifying = verdict(primary, dates_rows, without, raw)
    base, p1, p2, p3, p3b = frozen_steps(items, perms, seed + 20)
    frozen_reading = verdict_frozen(p1, p2, p3)
    if not full:
        return reading, frozen_reading, primary

    out(f"recordings kept {len(kept)}; pairs with context {len(items)}; "
        f"gap over {MIN_GAP} s {sum(x['eligible'] for x in items)}; symmetric neighbours {len(sym)}")
    counts = Counter((x["mid"], x["prev"], x["cop"]) for x in sym)
    out("  symmetric pairs by (reply, neighbours call, co-onset): "
        + "  ".join(f"{int(a)}{int(b)}{int(c)}:{n}" for (a, b, c), n in sorted(counts.items())))
    out("\nP1 · residual of q given p, reply against none, symmetric neighbours")
    out(line("primary", primary))
    out("\nP4 · unit")
    for d, r in dates_rows:
        mark = "" if (r.n1 >= MIN_DATE_CLASS and r.n0 >= MIN_DATE_CLASS) else "  (does not qualify)"
        out(f"  {d}  T {r.t:+.4f}  pairs {r.n1}/{r.n0}  strata {r.used}{mark}" if r.used
            else f"  {d}  no stratum holds both classes")
    for d in sorted({x["date"] for x in sym}):
        r = without if d == LARGEST else stratified(
            [x for x in sym if x["date"] != d], mid, e, key_revised, perms, seed + 11 + sorted(dates).index(d))
        out(line(f"without {d}", r))
    out(f"\nREADING: {reading.upper()}  ({len(qualifying)} qualifying dates)")

    out("\nSecondary outcomes")
    out(line("clicks dropped (sign of p - q)", stratified(sym, mid, lambda x: x["clicks"], key_revised, perms, seed + 30)))
    same = [x for x in sym if x["p"].clicks == x["q"].clicks]
    out(line("tempo alone (equal click counts)", stratified(same, mid, e, key_revised, perms, seed + 31)))

    out("\nSensitivity")
    out(line("S1 raw change d in place of the residual", raw))
    loose = [x for x in items if x["eligible"] and x["prev"] == x["next"]]
    out(line("S2 co-onsets not required to match", stratified(
        loose, mid, e, lambda x: (x["date"], x["gb"], x["prev"], x["cop"], x["coq"]), perms, seed + 41)))
    every = [x for x in items if x["eligible"]]
    out(line("S3 every pair, exact neighbour strata", stratified(
        every, mid, e, lambda x: (x["date"], x["gb"], x["prev"], x["next"], x["cop"], x["coq"]), perms, seed + 42)))
    single = build_pairs({k: v for k, v in one_tag_per_date(recs).items() if date(k) in dates})
    add_residuals(single, train_dates, model)
    out(line("S4 one tag per date", stratified(revised_set(single), mid, e, key_revised, perms, seed + 43)))
    out(line("S5 role 1 only", stratified([x for x in sym if x["role"] == "1"], mid, e, key_revised, perms, seed + 44)))
    out(line("S6 strata also by click count of p", stratified(
        sym, mid, e, lambda x: key_revised(x) + (x["cc"],), perms, seed + 45)))
    trend = [x for x in sym if x["trend"] is not None]
    out(line("S7 strata also by the role's last change", stratified(
        trend, mid, e, lambda x: key_revised(x) + (x["trend"],), perms, seed + 46)))
    solo = build_pairs(kept, context=False)
    add_residuals(solo, train_dates, model)
    out(line("S8 without the context rule", stratified(revised_set(solo), mid, e, key_revised, perms, seed + 47)))

    out("\nThe other direction (descriptive): is q longer than p predicts when a coda follows it?")
    out(line("followed against not, reply and co-onset fixed", stratified(
        [x for x in items if x["eligible"]], lambda x: x["next"], e,
        lambda x: (x["date"], x["gb"], x["mid"], x["coq"]), perms, seed + 50)))

    out("\nDescriptive: share of answered pairs with q shorter than p")
    for name, field in (("last reply", "reply_dur"), ("first coda after q (not yet heard)", "after_dur")):
        rows = [x for x in items if x["eligible"] and x["mid"] and x[field] is not None]
        short = [x for x in rows if x[field] < x["p"].dur]
        long_ = [x for x in rows if x[field] >= x["p"].dur]
        share = lambda g: (f"{sum(x['d'] < 0 for x in g)}/{len(g)}" if g else "0/0")
        out(f"  {name:<36} shorter than p: {share(short)}   longer than p: {share(long_)}")

    out("\nThe instrument as first frozen (superseded before scoring; shown for the record)")
    classes = Counter(x["class0"] for x in items)
    out(f"  classes: answered {classes['answered']}, unanswered {classes['unanswered']}, co-onset only {classes['co-onset']}")
    out(line("P1 answered against unanswered, change d", p1))
    out(line("P2 followed against not", p2))
    out(line("P3 answered, followed held fixed", p3))
    out(line("P3 followed, answered held fixed", p3b))
    co = [x["d"] for x in items if x["class0"] == "co-onset"]
    for name in ("answered", "unanswered"):
        v = [x["d"] for x in base if x["class0"] == name]
        out(f"  mean d {name}: {sum(v) / len(v):+.4f} (n {len(v)})")
    if co:
        out(f"  mean d co-onset only: {sum(co) / len(co):+.4f} (n {len(co)})")
    out(f"  reading under the first table: {frozen_reading}")
    return reading, frozen_reading, primary


def report(recs):
    kept, links = one_view(recs)
    offsets = defaultdict(list)
    for a, b, off, hits in links:
        offsets[(tag(a), tag(b))].append(off)
    print(f"rows {sum(len(v) for v in recs.values())}, recordings {len(recs)}, "
          f"repeated views dropped {len(recs) - len(kept)} (links {len(links)})")
    for pair, v in sorted(offsets.items()):
        print(f"  {pair[0]}-{pair[1]}: {len(v)} links, clock offset {min(v):.2f} to {max(v):.2f} s")
    dev = set(DEVELOPMENT)
    later = set(DATES.values()) - dev
    print("\n=== Development dates ===")
    analyse(recs, dev, dev, PERMS, SEED)
    # later dates are predicted with the model fitted on every development date
    kept_dev = {k: v for k, v in kept.items() if date(k) in dev}
    model = fit(build_pairs(kept_dev))
    print(f"\n=== Later dates (reused; not an unseen test). Model from development dates: slope {model[1]:.3f} ===")
    analyse(recs, later, dev, PERMS, SEED + 1000, model=model)


def examples(recs):
    """Post hoc, after the scored run: the pairs that fit the prediction least."""
    dev = set(DEVELOPMENT)
    kept, _ = one_view(recs)
    items = build_pairs({k: v for k, v in kept.items() if date(k) in dev})
    add_residuals(items, dev)
    sym = revised_set(items)
    show = lambda x: (f"  {x['rec']} role {x['role']}: p at {x['p'].on:.1f} s, {x['p'].clicks} clicks, "
                      f"{x['p'].dur:.3f} s; q {x['gap']:.1f} s later, {x['q'].clicks} clicks, {x['q'].dur:.3f} s; "
                      f"residual {x['e']:+.3f}")
    print("\nPost hoc · counterexamples among symmetric pairs on development dates")
    print("A reply, and q much longer than p predicts:")
    for x in sorted((x for x in sym if x["mid"]), key=lambda x: -x["e"])[:3]:
        print(show(x))
    print("No reply, and q much shorter than p predicts:")
    for x in sorted((x for x in sym if not x["mid"]), key=lambda x: x["e"])[:3]:
        print(show(x))
    for name, flag in (("a reply", True), ("no reply", False)):
        v = sorted(x["e"] for x in sym if x["mid"] == flag)
        print(f"  residual with {name}: n {len(v)}, median {v[len(v) // 2]:+.4f}, "
              f"quartiles {v[len(v) // 4]:+.4f} and {v[3 * len(v) // 4]:+.4f}, shorter than predicted {sum(e < 0 for e in v)}")


# ---------------------------------------------------------------- synthetic worlds

def synthetic(rng, mode, n_recs=28, length=420.0):
    """Recordings with one calling role and one replying role.

    A hidden state (solo, duet, chorus) switches at random with no direction
    in time. 'null': nothing depends on anything. 'state': codas are shorter in
    a duet and longer in a chorus, whoever calls. 'elicit': a long coda draws a
    reply, which changes nothing. 'effect': a reply shortens the next coda of
    either role by 8%. The replying role's own durations are independent draws,
    so one line through all pairs fits neither role exactly; that is deliberate.
    """
    tags = [t for t in sorted(DATES) if DATES[t] in DEVELOPMENT]
    shift = (0.0, -0.10, 0.10) if mode == "state" else (0.0, 0.0, 0.0)
    base = {4: math.log(0.8), 5: math.log(1.0), 6: math.log(1.25)}
    recs = {}
    for r in range(n_recs):
        name = f"sw{tags[r % len(tags)]}{r:03d}_{r}"
        switches, t, state = [], 0.0, rng.randrange(3)
        while t < length:
            switches.append((t, state))
            t += rng.expovariate(1 / 45.0)
            state = rng.choice([s for s in range(3) if s != state])

        def state_at(time):
            current = switches[0][1]
            for start, s in switches:
                if start > time:
                    break
                current = s
            return current

        codas, t, carry = [], rng.uniform(0, 4), 0.0
        while t < length:
            s = state_at(t)
            clicks = rng.choices((4, 5, 6), (0.15, 0.7, 0.15))[0]
            carry = 0.5 * carry + rng.gauss(0, 0.12)
            x = base[clicks] + shift[s] + carry
            dur = math.exp(x)
            codas.append(Coda(t, t + dur, "1", clicks, dur))
            gap = rng.uniform(3.0, 5.5)
            replies = []
            if s == 1 and rng.random() < 0.8:
                replies.append(t + rng.uniform(1.0, gap - 0.8))
            if s == 2 and rng.random() < 0.8:
                replies.append(t + rng.gauss(0, 0.12))
            if s == 0 and rng.random() < 0.08:
                replies.append(t + rng.uniform(0.0, gap))
            if mode == "elicit" and carry > 0.08 and rng.random() < 0.6:
                replies.append(t + rng.uniform(1.0, gap - 0.8))
            for u in replies:
                d2 = math.exp(rng.gauss(0, 0.25))
                codas.append(Coda(u, u + d2, "2", 5, d2))
            t += gap
        codas.sort()
        if mode == "effect":
            last, shortened = {}, []
            for i, q in enumerate(codas):
                j = last.get(q.role)
                last[q.role] = i
                hit = j is not None and q.on - codas[j].on <= MAX_GAP and any(
                    c.role != q.role and codas[j].on + EDGE <= c.on < q.on - EDGE for c in codas)
                dur = q.dur * math.exp(-0.08) if hit else q.dur
                shortened.append(Coda(q.on, q.on + dur, q.role, q.clicks, dur))
            codas = shortened
        recs[name] = codas
    return recs


def calibrate(n, seed=SEED):
    dev = set(DEVELOPMENT)
    print(f"{n} synthetic worlds per rule, {CALIBRATION_PERMS} permutations each")
    for mode in ("null", "state", "elicit", "effect"):
        rng = random.Random(seed + hash_mode(mode))
        revised, frozen = Counter(), Counter()
        for i in range(n):
            recs = synthetic(rng, mode)
            a, b, _ = analyse(recs, dev, dev, CALIBRATION_PERMS, seed + i, full=False)
            revised[a] += 1
            frozen[b] += 1
        show = lambda c: ", ".join(f"{k} {v}" for k, v in sorted(c.items(), key=lambda kv: -kv[1]))
        print(f"  {mode:<7} revised: {show(revised)}")
        print(f"  {'':<7} first frozen: {show(frozen)}")


def hash_mode(mode):
    return {"null": 1, "state": 2, "elicit": 3, "effect": 4}[mode]


# ---------------------------------------------------------------- self-test

def self_test():
    # 1. windows and classes on a hand-built recording
    c = lambda on, role, dur=1.0, clicks=5: Coda(on, on + dur, role, clicks, dur)
    rec = {"sw061b001_1": [c(0, "2"), c(10, "1", 1.0), c(12, "2"), c(14, "1", 0.8), c(16, "2"),
                           c(18, "1", 0.8), c(22, "1", 1.0, 6), c(22.2, "2"), c(26, "1", 1.0)]}
    items = build_pairs(rec)
    got = [(x["p"].on, x["mid"], x["prev"], x["next"], x["cop"], x["coq"], x["class0"]) for x in items]
    want = [(10, True, False, True, False, False, "answered"),      # role 1: reply at 12, next at 16, nothing in 6.5..9.5
            (12, True, True, True, False, False, "answered"),       # role 2: 14 between, 10 before, 18 after
            (14, True, True, False, False, False, "answered"),      # role 1: reply at 16, 12 before, nothing in 18.5..21.5
            (18, False, True, False, False, True, "unanswered"),    # role 1: 22.2 is a co-onset with q, not a reply
            (16, True, True, True, False, True, "answered"),        # role 2: 18 between, 14 before, 26 after, 22 with q
            (22, False, False, False, True, False, "co-onset")]     # role 1: 22.2 starts with p
    assert got == want, got
    assert abs(items[2]["d"] - 0.0) < 1e-12 and abs(items[0]["d"] - math.log(0.8)) < 1e-12
    assert items[5]["clicks"] == 1 and items[3]["clicks"] == -1

    # 2. the statistic on a stratum worked by hand: flagged mean 1, other mean 3, one-sided stratum ignored
    data = [("a", True, 0.0), ("a", True, 2.0), ("a", False, 3.0), ("a", False, 3.0), ("b", True, 9.0)]
    r = stratified(data, lambda x: x[1], lambda x: x[2], lambda x: x[0], 2000, 1)
    assert abs(r.t + 2.0) < 1e-12 and r.used == 1 and r.dropped == 1 and (r.n1, r.n0) == (2, 2)
    # six equally likely splits; |T| >= 2 for {0,2} flagged and for {3,3} flagged: p near 2/6
    assert 0.28 < r.p < 0.39, r.p

    # 3. the fit recovers an exact line, and residuals vanish
    line_items = [{"cc": 1, "xp": v, "xq": 0.3 + 0.5 * v, "date": "x"} for v in (0.0, 1.0, 2.0)]
    a, b = fit(line_items)
    assert abs(b - 0.5) < 1e-12 and abs(a[1] - 0.3) < 1e-12

    # 4. a planted second view is dropped, an unrelated recording is not
    base = [c(5 + 4.1 * i + 0.3 * (i % 3), "1") for i in range(12)]
    recs = {"sw090a001_1": base,
            "sw090b001_9": [Coda(x.on + 100.004, x.end + 100.004, "2", x.clicks, x.dur) for x in base[:10]],
            "sw090b002_9": [c(7 + 3.7 * i + 0.41 * (i % 4), "1") for i in range(12)]}
    kept, links = one_view(recs)
    assert sorted(kept) == ["sw090a001_1", "sw090b002_9"] and len(links) == 1, (sorted(kept), links)

    # 5. a planted shortening is found and a world without one is not
    dev = set(DEVELOPMENT)
    reading, _, primary = analyse(synthetic(random.Random(5), "effect", n_recs=40), dev, dev, 1000, 5, full=False)
    assert reading == "shorter after a reply" and -0.11 < primary.t < -0.05, (reading, primary)
    reading, _, primary = analyse(synthetic(random.Random(6), "null", n_recs=40), dev, dev, 1000, 6, full=False)
    assert reading == "no reply effect detected", (reading, primary)
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dialogues", help="path to sperm-whale-dialogues.csv (S01)")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--calibrate", type=int, metavar="N", help="score N synthetic worlds per rule")
    ap.add_argument("--examples", action="store_true", help="post hoc: list counterexamples (needs --dialogues)")
    ap.add_argument("--no-checksum", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
    if args.calibrate:
        calibrate(args.calibrate)
    if args.dialogues and args.examples:
        examples(load(args.dialogues, check=not args.no_checksum))
    elif args.dialogues:
        report(load(args.dialogues, check=not args.no_checksum))
    if not (args.self_test or args.calibrate or args.dialogues):
        ap.print_help()


if __name__ == "__main__":
    main()
