#!/usr/bin/env python3
"""Does the size of a coda predict when another voice starts next?

Plan: experiments/size-wait-plan.md. A coda p of one role is long or short
against that role's median in the recording. G+ is the silence from the end
of p to the next start by another role, G- the silence from the last end by
another role to the start of p. The score compares long and short codas on
G+ (forward), on G- (backward, the same measure in reversed time) and on
the difference of the two. The unit of the test is the recording date.

Standard library only.

    python3 -I experiments/size_wait.py --self-test
    python3 -I experiments/size_wait.py --calibrate 200
    python3 -I experiments/size_wait.py --dialogues "$D/S01/sperm-whale-dialogues.csv" \
        --retag "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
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

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEED = 20261223
SHUFFLES = 10000
ALPHA = 0.05
H = 10.0                 # seconds; another role must be this close on both sides
NEAR = 2.0               # seconds; the stratum split on the opposite silence
MIN_ROLE = 6             # codas a role needs in a recording to have a usual size
MIN_CODAS = 200          # codas in forward strata with both classes, or abstain
MIN_DATES = 5            # qualifying dates, or abstain
MIN_DATE_CLASS = 10      # long and short codas a date needs to qualify
VIEW_TOLERANCE = 0.03    # seconds, duplicate-view rule
VIEW_MIN_HITS = 4
VIEW_MIN_SHARE = 0.8
GUARD = "anchor"         # revision 2 of the plan; "bound" is the guard as first frozen

DATES = {
    "061b": "2015-03-02", "078a": "2015-03-19", "078b": "2015-03-19", "078c": "2015-03-19",
    "085a": "2015-03-26", "090a": "2015-03-31", "090b": "2015-03-31", "091a": "2015-04-01",
    "091b": "2015-04-01", "097a": "2015-04-07", "100a": "2015-04-10", "100b": "2015-04-10",
    "103a": "2016-04-12", "106a": "2014-04-16", "106b": "2014-04-16", "114a": "2014-04-24",
    "114b": "2014-04-24", "115b": "2016-04-24", "119a": "2014-04-29", "119b": "2014-04-29",
    "133a": "2016-05-12", "133b": "2016-05-12", "134a": "2016-05-13",
}
DEVELOPMENT = ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
               "2015-03-19", "2015-03-26", "2015-03-31")

Coda = namedtuple("Coda", "on end role clicks dur")


# ---------------------------------------------------------------- input

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path, digest, only_tag=None):
    if sha256(path) != digest:
        sys.exit("input file does not match the pinned SHA-256")
    recs = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if only_tag and r["REC"][2:6] != only_tag:
                continue
            on, dur = float(r["TsTo"]), float(r["Duration"])
            recs[r["REC"]].append(Coda(on, on + dur, r["Whale"], int(float(r["nClicks"])), dur))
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


def one_view(recs, date_of=date, tag_of=tag):
    """Drop every recording that repeats a larger one from another tag that day."""
    links = []
    for a, b in itertools.combinations(sorted(recs), 2):
        if date_of(a) != date_of(b) or tag_of(a) == tag_of(b):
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


# ---------------------------------------------------------------- qualifying codas

def median(values):
    s = sorted(values)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def events(recs, h=H, adjacent=False, mark="dur", date_of=date):
    """Every qualifying coda with its two silences and its class."""
    out, left = [], Counter()
    for rec in sorted(recs):
        codas = recs[rec]
        by_role = defaultdict(list)
        for c in codas:
            if c.dur > 0:
                by_role[c.role].append(c)
        for role in sorted(by_role):
            own = by_role[role]
            if len(own) < MIN_ROLE:
                left["role with fewer than six codas"] += len(own)
                continue
            marks = [math.log(c.dur) if mark == "dur" else c.clicks for c in own]
            usual = median(marks)
            others = [c for c in codas if c.role != role]
            for c, v in zip(own, marks):
                if any(o.on <= c.end and o.end >= c.on for o in others):
                    left["overlapped by another role"] += 1
                    continue
                before = [o.end for o in others if o.end < c.on]
                after = [o.on for o in others if o.on > c.end]
                gm = c.on - max(before) if before else math.inf
                gp = min(after) - c.end if after else math.inf
                if gm > h or gp > h:
                    left["no other role within H on both sides"] += 1
                    continue
                if adjacent and any(q is not c and (c.on - gm <= q.on and q.end <= c.on
                                                    or c.end <= q.on and q.end <= c.end + gp)
                                    for q in codas if q.role == role):
                    left["own coda inside a silence"] += 1
                    continue
                if v == usual:
                    left["at the median"] += 1
                    continue
                out.append({"rec": rec, "date": date_of(rec), "role": role, "gp": gp, "gm": gm,
                            "dur": c.dur, "long": v > usual, "on": c.on})
    return out, left


def forward_key(x):
    return (x["rec"], x["role"], x["gm"] <= NEAR)


def backward_key(x):
    return (x["rec"], x["role"], x["gp"] <= NEAR)


# ---------------------------------------------------------------- the score

def delta(items, value, key, labels=None):
    """Weighted mean over strata of (mean of long - mean of short).
    Returns the difference, the summed weight and the two class counts."""
    cells = defaultdict(lambda: [0.0, 0, 0.0, 0])
    for i, x in enumerate(items):
        c = cells[key(x)]
        if (x["long"] if labels is None else labels[i]):
            c[0] += value(x)
            c[1] += 1
        else:
            c[2] += value(x)
            c[3] += 1
    num = den = 0.0
    n1 = n0 = 0
    for s1, k1, s0, k0 in cells.values():
        if k1 and k0:
            w = k1 * k0 / (k1 + k0)
            num += w * (s1 / k1 - s0 / k0)
            den += w
            n1 += k1
            n0 += k0
    return (num / den if den else float("nan")), den, n1, n0


def by_date(items, value, key):
    groups = defaultdict(list)
    for x in items:
        groups[x["date"]].append(x)
    return {d: delta(g, value, key) for d, g in sorted(groups.items())}


def sign_flip(pairs):
    """Exact two-sided sign-flip test on the weighted mean of (value, weight) pairs."""
    pairs = [(x, w) for x, w in pairs if w > 0 and not math.isnan(x)]
    total = sum(w for _, w in pairs)
    if not pairs or total <= 0:
        return float("nan"), float("nan"), 0
    observed = sum(x * w for x, w in pairs) / total
    extreme = 0
    for signs in itertools.product((1, -1), repeat=len(pairs)):
        t = sum(s * x * w for s, (x, w) in zip(signs, pairs)) / total
        extreme += abs(t) >= abs(observed) - 1e-12
    return observed, extreme / 2 ** len(pairs), len(pairs)


def shuffle_p(items, shuffles, seed):
    """Two-sided p for forward, backward and their difference from shuffling the
    class inside strata that fix the recording, the role and both silence splits."""
    if not shuffles:
        return (float("nan"),) * 3
    groups = defaultdict(list)
    for i, x in enumerate(items):
        groups[(x["rec"], x["role"], x["gm"] <= NEAR, x["gp"] <= NEAR)].append(i)
    labels = [x["long"] for x in items]

    def three(lab):
        f = delta(items, lambda x: x["gp"], forward_key, lab)[0]
        b = delta(items, lambda x: x["gm"], backward_key, lab)[0]
        return f, b, f - b

    observed = three(labels)
    rng = random.Random(seed)
    extreme = [0, 0, 0]
    for _ in range(shuffles):
        lab = labels[:]
        for idx in groups.values():
            vals = [labels[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                lab[i] = v
        for k, (t, o) in enumerate(zip(three(lab), observed)):
            extreme[k] += abs(t) >= abs(o) - 1e-12
    return tuple((1 + e) / (1 + shuffles) for e in extreme)


def score(items, shuffles=0, seed=SEED):
    """Everything the reading needs, per date and pooled."""
    fwd = by_date(items, lambda x: x["gp"], forward_key)
    bwd = by_date(items, lambda x: x["gm"], backward_key)
    onset = by_date(items, lambda x: x["gp"] + x["dur"], forward_key)
    bound = delta(items, lambda x: x["dur"], forward_key)[0]
    f, pf, nf = sign_flip([(v[0], v[1]) for v in fwd.values()])
    b, pb, nb = sign_flip([(v[0], v[1]) for v in bwd.values()])
    o, po, _ = sign_flip([(v[0], v[1]) for v in onset.values()])
    both = [d for d in fwd if fwd[d][1] > 0 and bwd[d][1] > 0]
    d, pd, nd = sign_flip([(fwd[x][0] - bwd[x][0], (fwd[x][1] + bwd[x][1]) / 2) for x in both])
    qualifying = [x for x in fwd if fwd[x][2] >= MIN_DATE_CLASS and fwd[x][3] >= MIN_DATE_CLASS]
    used = sum(v[2] + v[3] for v in fwd.values())
    largest = max(fwd, key=lambda x: fwd[x][2] + fwd[x][3]) if fwd else None
    rest, _, _ = sign_flip([(v[0], v[1]) for x, v in fwd.items() if x != largest])
    return {"fwd": fwd, "bwd": bwd, "onset": onset, "bound": bound, "f": f, "pf": pf, "b": b,
            "pb": pb, "d": d, "pd": pd, "o": o, "po": po, "dates": (nf, nb, nd),
            "qualifying": qualifying, "used": used, "largest": largest, "rest": rest,
            "shuffle": shuffle_p(items, shuffles, seed)}


def reading(s, guard=None):
    guard = guard or GUARD
    if s["used"] < MIN_CODAS or len(s["qualifying"]) < MIN_DATES:
        return "abstain"
    sig_f, sig_b, sig_d = s["pf"] < ALPHA, s["pb"] < ALPHA, s["pd"] < ALPHA
    if sig_f and sig_d:
        sign = 1 if s["f"] > 0 else -1
        agree = sum(sign * s["fwd"][x][0] > 0 for x in s["qualifying"])
        need = len(s["qualifying"]) if len(s["qualifying"]) < 6 else 5
        if guard == "bound":      # as first frozen: the asymmetry exceeds the anchor bound
            safe = abs(s["d"]) > abs(s["bound"])
        else:                     # revision 2: the forward score also holds from the start of p
            safe = s["po"] < ALPHA and sign * s["o"] > 0 and abs(s["f"]) > abs(s["b"])
        if safe and agree >= need and sign * s["rest"] > 0:
            return "size predicts the next start and not the previous one"
    if sig_b and sig_d and abs(s["b"]) > abs(s["f"]):
        return "size follows the other voice, it does not lead it"
    if sig_f or sig_b:
        return "a relation the test cannot attribute"
    return "no relation detected"


# ---------------------------------------------------------------- synthetic worlds

WORLDS = ("none", "shared", "caller", "onset", "sooner 0.5", "sooner 1.0", "sooner 2.0",
          "later 0.5", "later 1.0")
Made = namedtuple("Made", "on end long")


def world(kind, rng, dates=7, views=4, n=80):
    """Two roles trade codas. Long codas last about 0.9 s, short ones 0.45 s."""
    effect = 0.0                 # seconds by which the other role starts sooner after a long coda
    if kind.startswith(("sooner", "later")):
        effect = float(kind.split()[1]) * (1 if kind.startswith("sooner") else -1)
    recs = {}
    for d in range(dates):
        base = rng.uniform(1.5, 3.5)
        for v in range(views):
            role, prev, dense, left, codas = "1", None, False, 0, []
            for _ in range(n):
                if left == 0:
                    dense, left = rng.random() < 0.5, rng.randint(8, 16)
                left -= 1
                switch = prev is not None and rng.random() < 0.7
                if switch:
                    role = "2" if role == "1" else "1"
                gap = base * math.exp(rng.gauss(0, 0.6))
                p_long = 0.5
                if kind == "shared":
                    gap *= 0.5 if dense else 1.5
                    p_long = 0.75 if dense else 0.25
                if effect and switch and prev.long:
                    gap = max(0.05, gap - effect)
                if kind == "caller" and switch:
                    p_long = 0.8 if gap < base else 0.2
                long = rng.random() < p_long
                dur = (0.9 if long else 0.45) * math.exp(rng.gauss(0, 0.08))
                if prev is None:
                    on = 0.0
                elif kind == "onset" and switch:
                    on = prev.on + 0.675 + gap
                else:
                    on = prev.end + gap
                prev = Made(on, on + dur, long)
                codas.append(Coda(on, on + dur, role, 5 if long else 4, dur))
            recs[f"syn-{d}-{v}"] = sorted(codas)
    return recs


def synthetic_date(rec):
    return rec.split("-")[1]


def calibrate(n, guard=None):
    print(f"synthetic worlds, {n} of each, 7 dates, guard: {guard or GUARD}")
    print(f"{'world':<13}{'forward':>9}{'backward':>9}{'D':>9}{'bound':>9}{'start':>9}  readings")
    for k, kind in enumerate(WORLDS):
        tally, sums = Counter(), [0.0] * 5
        for i in range(n):
            rng = random.Random(SEED + 1000 * k + i)
            items, _ = events(world(kind, rng), date_of=synthetic_date)
            s = score(items)
            tally[reading(s, guard)] += 1
            for j, name in enumerate(("f", "b", "d", "bound", "o")):
                sums[j] += s[name]
        means = "".join(f"{x / n:>+9.3f}" for x in sums)
        told = "; ".join(f"{name} {c}" for name, c in tally.most_common())
        print(f"{kind:<13}{means}  {told}")


# ---------------------------------------------------------------- self-test

def self_test():
    c = [Coda(0.0, 1.0, "2", 5, 1.0), Coda(3.0, 3.5, "1", 4, 0.5), Coda(5.0, 5.4, "2", 4, 0.4),
         Coda(6.0, 7.0, "1", 5, 1.0), Coda(6.5, 7.5, "2", 5, 1.0), Coda(9.0, 9.2, "1", 3, 0.2),
         Coda(11.0, 11.6, "2", 5, 0.6), Coda(12.0, 12.9, "1", 5, 0.9), Coda(14.0, 14.5, "2", 5, 0.5),
         Coda(15.0, 15.3, "1", 4, 0.3), Coda(16.0, 16.5, "2", 5, 0.5), Coda(17.0, 17.6, "1", 5, 0.6),
         Coda(40.0, 40.7, "1", 5, 0.7), Coda(41.0, 41.5, "1", 5, 0.5)]
    global MIN_ROLE
    keep = MIN_ROLE
    MIN_ROLE = 6
    items, left = events({"sw061b001_1": c})
    one = {x["on"]: x for x in items if x["role"] == "1"}
    assert abs(one[3.0]["gm"] - 2.0) < 1e-9 and abs(one[3.0]["gp"] - 1.5) < 1e-9
    assert 6.0 not in one and left["overlapped by another role"] >= 2
    assert 40.0 not in one and 41.0 not in one
    assert one[12.0]["long"] and not one[15.0]["long"]

    # reversing time swaps the forward and the backward score
    rng = random.Random(7)
    recs = world("caller", rng, dates=3, views=2, n=60)
    span = max(x.end for v in recs.values() for x in v) + 1
    mirror = {k: sorted(Coda(span - x.end, span - x.on, x.role, x.clicks, x.dur) for x in v)
              for k, v in recs.items()}
    a, _ = events(recs, date_of=synthetic_date)
    b, _ = events(mirror, date_of=synthetic_date)
    sa, sb = score(a), score(b)
    assert len(a) == len(b)
    assert abs(sa["f"] - sb["b"]) < 1e-9 and abs(sa["b"] - sb["f"]) < 1e-9
    assert abs(sa["d"] + sb["d"]) < 1e-9

    t, p, n = sign_flip([(1.0, 1.0), (1.0, 1.0), (1.0, 1.0)])
    assert n == 3 and abs(t - 1.0) < 1e-12 and abs(p - 0.25) < 1e-12
    t, p, n = sign_flip([(1.0, 1.0), (-1.0, 1.0)])
    assert abs(t) < 1e-12 and p == 1.0

    # a second tag repeating the same exchange is dropped
    twin = [Coda(x.on + 1449.7, x.end + 1449.7, x.role, x.clicks, x.dur) for x in c]
    kept, links = one_view({"sw090a001_1": c, "sw090b001_1": twin[:-1]})
    assert len(kept) == 1 and "sw090a001_1" in kept and len(links) == 1
    MIN_ROLE = keep
    print("self-test passed")


# ---------------------------------------------------------------- report

def seconds(x):
    return "    n/a" if x != x else f"{x:>+7.3f}"


def show(name, items, shuffles=0, table=False, verdict=False):
    s = score(items, shuffles)
    nf, nb, nd = s["dates"]
    print(f"\n{name}: {len(items)} codas, {s['used']} in forward strata with both classes")
    if table:
        print(f"  {'date':<12}{'split':<13}{'long':>6}{'short':>7}{'forward':>9}{'backward':>10}{'D':>9}")
        for d in sorted(s["fwd"]):
            f, b = s["fwd"][d], s["bwd"].get(d, (float("nan"), 0, 0, 0))
            split = "development" if d in DEVELOPMENT else "later"
            mark = "" if d in s["qualifying"] else "  (does not qualify)"
            print(f"  {d:<12}{split:<13}{f[2]:>6}{f[3]:>7}{seconds(f[0]):>9}{seconds(b[0]):>10}"
                  f"{seconds(f[0] - b[0]):>9}{mark}")
    sh = s["shuffle"]
    extra = (lambda k: "" if sh[k] != sh[k] else f"; shuffle p {sh[k]:.4f}")
    print(f"  forward  {seconds(s['f'])} s  sign-flip p {s['pf']:.4f} over {nf} dates{extra(0)}")
    print(f"  backward {seconds(s['b'])} s  sign-flip p {s['pb']:.4f} over {nb} dates{extra(1)}")
    print(f"  D        {seconds(s['d'])} s  sign-flip p {s['pd']:.4f} over {nd} dates{extra(2)}")
    print(f"  anchor bound m {seconds(s['bound'])} s; forward from the start of p "
          f"{seconds(s['o'])} s (p {s['po']:.4f})")
    if verdict:
        print(f"  qualifying dates {len(s['qualifying'])}; date with most codas {s['largest']}, "
              f"forward without it {seconds(s['rest'])} s")
        print(f"  READING: {reading(s)}")
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--calibrate", type=int, metavar="N")
    ap.add_argument("--guard", choices=("bound", "anchor"))
    ap.add_argument("--dialogues", help="S01 dialogue CSV")
    ap.add_argument("--retag", help="S19A retagged CSV (sw103a only is read)")
    ap.add_argument("--shuffles", type=int, default=SHUFFLES)
    args = ap.parse_args()
    if args.self_test:
        self_test()
    if args.calibrate:
        calibrate(args.calibrate, args.guard)
    if args.dialogues:
        global GUARD
        GUARD = args.guard or GUARD
        raw = load(args.dialogues, S01_SHA)
        recs, links = one_view(raw)
        print(f"S01: {sum(map(len, raw.values()))} codas in {len(raw)} recordings; "
              f"{len(raw) - len(recs)} recordings repeat another tag and are dropped; "
              f"{sum(map(len, recs.values()))} codas in {len(recs)} recordings kept")
        items, left = events(recs)
        for why, n in sorted(left.items(), key=lambda kv: -kv[1]):
            print(f"  left out: {n:>5}  {why}")
        top = Counter(x["rec"] for x in items).most_common(1)[0]
        print(f"  largest recording {top[0]}: {top[1]} of {len(items)} qualifying codas")
        show("PRIMARY (H = 10 s)", items, args.shuffles, table=True, verdict=True)
        print("\nchecks (none can change the reading)")
        show("H = 5 s", events(recs, h=5.0)[0])
        show("H = 20 s", events(recs, h=20.0)[0])
        show("no own coda inside either silence", events(recs, adjacent=True)[0])
        show("click count in place of duration", events(recs, mark="clicks")[0])
        show("development dates", [x for x in items if x["date"] in DEVELOPMENT])
        show("later dates", [x for x in items if x["date"] not in DEVELOPMENT])
        show("role 1 only", [x for x in items if x["role"] == "1"])
        largest = score(items)["largest"]
        show(f"without {largest}", [x for x in items if x["date"] != largest])
    if args.retag:
        raw = load(args.retag, S19A_SHA, only_tag="103a")
        items, left = events(raw)
        print(f"\nS19A sw103a (2016-04-12): {sum(map(len, raw.values()))} codas in "
              f"{len(raw)} recordings, {len(items)} qualify")
        for why, n in sorted(left.items(), key=lambda kv: -kv[1]):
            print(f"  left out: {n:>5}  {why}")
        show("sw103a, description only", items, args.shuffles)


if __name__ == "__main__":
    main()
