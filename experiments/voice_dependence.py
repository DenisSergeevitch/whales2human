#!/usr/bin/env python3
"""How much dependence between voices do the S01 annotations hold at all?

One omnibus test instead of one feature at a time. Each eligible recording is
compared with twins of itself in which every local role is shifted by an
independent offset and wrapped: each role keeps its own rhythm, repertoire and
activity, and the alignment between roles is broken. A linear score is learned
on the other recording dates and asked to rank the real recording above its own
twins. The count of near-simultaneous starts, already on record, is kept out of
the primary score and used as the positive control.

A recorder is not a listener and role labels are annotations. Whatever this
prints is a statement about these annotations, not about what a whale heard.

Plan: experiments/voice-dependence-plan.md
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import pathlib
import random
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict

EXPECTED_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SEED = 1100
TWINS = 99
FLIPS = 10000
POWER_TWINS = 49
MIN_ROLE_CODAS = 5
MIN_SPAN = 30.0
LARGEST_DATE = "2015-03-02"
SHIFTS = {"tight": (0.5, 2.0), "conventional": (2.0, 10.0)}
LAG_EDGES = (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0)
END_EDGES = (0.0, 0.5, 1.0, 2.0, 4.0)
CO_WINDOW = 0.5
NEAR_WINDOW = 4.0

NAMES = (
    ["co-onset count"]
    + [f"start lag {a:g}-{b:g} s" for a, b in zip(LAG_EDGES, LAG_EDGES[1:])]
    + [f"end-to-start {a:g}-{b:g} s" for a, b in zip(END_EDGES, END_EDGES[1:])]
    + [f"{kind}, {where}" for where in ("co-onset pairs", "pairs 0.5-4 s apart")
       for kind in ("same click count", "duration mismatch", "tempo mismatch")]
)
COUNTS = 12  # the first twelve features are pair counts
GROUPS = {
    "control": [0],
    "timing": list(range(1, 12)),
    "marks": list(range(12, 18)),
    "primary": list(range(1, 18)),
}

DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}  # the seven development dates, as pinned by W01

# An exchange is {role: [(onset, duration, clicks), ...] sorted by onset}.


def features(streams) -> list:
    """Eighteen cross-role summaries of one exchange; None where undefined."""
    roles = sorted(streams)
    co = 0
    lag = [0] * (len(LAG_EDGES) - 1)
    end = [0] * (len(END_EDGES) - 1)
    marks = [[0, 0, 0.0, 0.0] for _ in range(2)]  # pairs, same clicks, |dur|, |tempo|
    onsets = {r: [c[0] for c in streams[r]] for r in roles}
    for i, ra in enumerate(roles):
        for rb in roles[i + 1:]:
            a_on, b_on = onsets[ra], onsets[rb]
            for t in a_on:
                co += bisect_left(b_on, t + CO_WINDOW) - bisect_right(b_on, t - CO_WINDOW)
                up = [bisect_left(b_on, t + e) for e in LAG_EDGES]
                down = [bisect_right(b_on, t - e) for e in LAG_EDGES]
                for k in range(len(lag)):
                    lag[k] += (up[k + 1] - up[k]) + (down[k] - down[k + 1])
            for first, second, s_on, strict in ((streams[ra], streams[rb], b_on, False),
                                                (streams[rb], streams[ra], a_on, True)):
                for on, dur, n in first:
                    floor = on + CO_WINDOW
                    cuts = [bisect_left(s_on, max(on + dur + e, floor)) for e in END_EDGES]
                    for k in range(len(end)):
                        end[k] += cuts[k + 1] - cuts[k]
                    j = bisect_right(s_on, on) if strict else bisect_left(s_on, on)
                    while j < len(s_on) and s_on[j] - on < NEAR_WINDOW:
                        _, dur2, n2 = second[j]
                        m = marks[0] if s_on[j] - on < CO_WINDOW else marks[1]
                        m[0] += 1
                        m[1] += n == n2
                        if dur > 0 and dur2 > 0 and n > 1 and n2 > 1:
                            m[2] += abs(math.log(dur2 / dur))
                            m[3] += abs(math.log((dur2 / (n2 - 1)) / (dur / (n - 1))))
                        j += 1
    out = [co] + lag + end
    for m in marks:
        out += [m[1] / m[0], m[2] / m[0], m[3] / m[0]] if m[0] else [None, None, None]
    return out


def twin(streams, bounds, rng: random.Random):
    """Displace the roles against each other and wrap inside the exchange.

    The wrap period is the exchange's span plus one typical gap between a
    role's own codas. Without that pad the first and last codas land on the
    same point of the circle and every twin gains a few close pairs at the seam.
    """
    every = [c[0] for codas in streams.values() for c in codas]
    gaps = sorted(b[0] - a[0] for codas in streams.values() for a, b in zip(codas, codas[1:]))
    pad = gaps[len(gaps) // 2]
    t0, span = min(every) - pad / 2, max(every) - min(every) + pad
    order = sorted(streams)
    rng.shuffle(order)
    sign, s, out = rng.choice((-1, 1)), 0.0, {}
    for role in order:  # offsets accumulate, so every pair of roles is displaced by at least bounds[0]
        out[role] = sorted((t0 + ((on - t0 + s) % span), dur, n) for on, dur, n in streams[role])
        s += sign * rng.uniform(*bounds)
    return out


def standardise(real: list, twins: list) -> list:
    """z-score each feature of the real exchange against its own twins."""
    z = [0.0] * len(real)
    for f, value in enumerate(real):
        values = [m[f] for m in twins if m[f] is not None]
        if value is None or len(values) < 2:
            continue
        mean = sum(values) / len(values)
        sd = math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))
        if sd > 0:
            z[f] = (value - mean) / sd
    return z


def family(exchanges, bounds, twins: int, seed: int):
    """z-scores of each real exchange against its twins, plus pooled raw counts."""
    rng = random.Random(seed)
    z, real_sum, twin_sum = {}, [0.0] * COUNTS, [0.0] * COUNTS
    for key in sorted(exchanges):
        streams = exchanges[key][1]
        real = features(streams)
        copies = [features(twin(streams, bounds, rng)) for _ in range(twins)]
        z[key] = standardise(real, copies)
        for f in range(COUNTS):
            real_sum[f] += real[f]
            twin_sum[f] += sum(c[f] for c in copies) / twins
    return z, real_sum, twin_sum


def weights(z, keys, cols):
    """Signal-to-noise of each feature's z-score across the training exchanges."""
    w = {}
    for f in cols:
        values = [z[k][f] for k in keys]
        mean = sum(values) / len(values)
        sd = math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))
        w[f] = mean / sd if sd > 0 else 0.0
    return w


def held_out_scores(z, exchanges, cols):
    """Leave one recording date out: learn the weights on the rest, score the held-out date.

    A positive score says the real exchange departs from its twins in the
    direction the other dates did.
    """
    scores = {}
    for held in sorted({exchanges[k][0] for k in z}):
        train = [k for k in z if exchanges[k][0] != held]
        w = weights(z, train, cols) if len(cols) > 1 else {cols[0]: 1.0}
        for k in z:
            if exchanges[k][0] == held:
                scores[k] = sum(w[f] * z[k][f] for f in w)
    return scores


def p_upper(values, seed: int = SEED) -> float:
    """One-sided sign-flip p for a positive mean score across exchanges."""
    rng = random.Random(seed + 1)
    observed = sum(values)
    hits = sum(sum(v if rng.random() < 0.5 else -v for v in values) >= observed - 1e-12
               for _ in range(FLIPS))
    return (hits + 1) / (FLIPS + 1)


def plant(exchanges, kind: str, q: float, rng: random.Random, aligned_already: bool = False):
    """A world with no cross-role alignment, plus a planted dependence of size q.

    Every pair of roles is first displaced by 20-60 s and wrapped (skipped when
    `aligned_already` says the streams carry no alignment to remove). Then, for each coda of
    the busiest role, with probability q the second-busiest role's next coda is
    either moved to start 0.5-1.5 s after that coda ends ("reply") or given its
    click count and duration ("copy").
    """
    world = {}
    for key, (date, streams) in exchanges.items():
        base = dict(streams) if aligned_already else twin(streams, (20.0, 60.0), rng)
        order = sorted(base, key=lambda r: (-len(base[r]), r))
        lead, follow = base[order[0]], list(base[order[1]])
        for on, dur, n in lead:
            if rng.random() >= q:
                continue
            f_on = [c[0] for c in follow]
            if kind == "reply":
                j = bisect_left(f_on, on + dur)
                if j < len(follow) and follow[j][0] - on < 10.0:
                    follow[j] = (on + dur + rng.uniform(0.5, 1.5),) + follow[j][1:]
                    follow.sort()
            else:
                j = bisect_left(f_on, on + CO_WINDOW)
                if j < len(follow) and follow[j][0] - on < NEAR_WINDOW:
                    follow[j] = (follow[j][0], dur, n)
        base[order[1]] = follow
        world[key] = (date, base)
    return world


def synthetic(rng: random.Random, n: int, mode: str):
    """Two independent rhythmic voices per exchange; 'bouts' shares on/off windows."""
    out = {}
    for k in range(n):
        span = rng.uniform(60, 300)
        phase, streams = rng.uniform(0, 70), {}
        for role in ("1", "2"):
            t, codas = -rng.uniform(30, 60), []  # burn-in, so the two phases are unrelated
            while t < span:
                if t >= 0 and (mode != "bouts" or (t + phase) % 70 < 30):
                    codas.append((t, rng.uniform(0.4, 1.2), rng.choice((4, 5, 5, 6, 7))))
                t += rng.uniform(2.5, 6.0)
            streams[role] = codas
        if all(len(c) >= MIN_ROLE_CODAS for c in streams.values()):
            out[f"s{k:03d}"] = (f"d{k % 7}", streams)
    return out


def verdict(exchanges, bounds, cols, twins=TWINS, seed=SEED):
    z, _, _ = family(exchanges, bounds, twins, seed)
    values = list(held_out_scores(z, exchanges, cols).values())
    return sum(values) / len(values), p_upper(values, seed)


def self_test() -> bool:
    """Synthetic streams only. Nothing real is read before this passes."""
    rng = random.Random(5)
    flat = synthetic(rng, 49, "flat")
    worlds = (("independent voices", flat, "quiet"),
              ("planted reply, q 0.3", plant(flat, "reply", 0.3, rng, aligned_already=True), "loud"),
              ("planted copy, q 0.3", plant(flat, "copy", 0.3, rng, aligned_already=True), "loud"),
              ("shared 30 s bouts only", synthetic(rng, 49, "bouts"), "bouts"))
    ok = True
    print("self-test on synthetic streams (mean held-out score; 0 is chance)")
    for label, world, want in worlds:
        cells = []
        for name, bounds in SHIFTS.items():
            mean, p = verdict(world, bounds, GROUPS["primary"], twins=POWER_TWINS, seed=17)
            cells.append(f"{name} {mean:+.2f} (p {p:.3f})")
            if want == "quiet":
                ok &= p > 0.05
            elif want == "loud" and name == "conventional":
                ok &= p < 0.01
            elif want == "bouts":
                ok &= (p > 0.05) if name == "tight" else (p < 0.05)
        print(f"  {label:<24} " + "   ".join(cells))
    print("  -> " + ("ok" if ok else "FAIL"))
    return ok


def calibrate() -> None:
    """False-alarm rates over 60 synthetic worlds per cell. Slow."""
    print("share of 60 synthetic worlds with p < 0.05")
    for mode in ("flat", "bouts"):
        for group in ("primary", "control"):
            cells = []
            for name, bounds in SHIFTS.items():
                hits = sum(verdict(synthetic(random.Random(1000 + w), 49, mode), bounds,
                                   GROUPS[group], twins=POWER_TWINS, seed=w)[1] < 0.05 for w in range(60))
                cells.append(f"{name} {hits}/60")
            print(f"  {mode:<5} {group:<8} " + "   ".join(cells))


def load(path: pathlib.Path, check: bool):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if check and digest != EXPECTED_SHA256:
        sys.exit(f"{path}: SHA-256 {digest}\nexpected {EXPECTED_SHA256}")
    recs, date = defaultdict(lambda: defaultdict(list)), {}
    for row in csv.DictReader(data.decode("utf-8").splitlines()):
        d = DATES.get(row["REC"].split("_")[0][:-3])
        if d:
            date[row["REC"]] = d
            recs[row["REC"]][row["Whale"]].append(
                (float(row["TsTo"]), float(row["Duration"]), int(row["nClicks"])))
    exchanges, excluded = {}, Counter()
    for key, roles in recs.items():
        if len(roles) < 2:
            excluded["single-role recording"] += 1
            continue
        active = {r: sorted(c) for r, c in roles.items() if len(c) >= MIN_ROLE_CODAS}
        if len(active) < 2:
            excluded["fewer than two roles with five codas"] += 1
            continue
        every = [c[0] for codas in active.values() for c in codas]
        if max(every) - min(every) < MIN_SPAN:
            excluded["spans under 30 s"] += 1
            continue
        exchanges[key] = (date[key], active)
    return exchanges, excluded, len(recs)


def line(label, scores) -> float:
    values = list(scores.values())
    p = p_upper(values)
    positive = sum(v > 0 for v in values)
    print(f"  {label:<36} mean score {sum(values) / len(values):+.3f}   "
          f"{positive}/{len(values)} positive   p {p:.4f}")
    return p


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dialogues", help="path to sperm-whale-dialogues.csv")
    parser.add_argument("--self-test", action="store_true", help="run only the synthetic self-test")
    parser.add_argument("--calibrate", action="store_true",
                        help="run only the 60-world synthetic false-alarm table (slow)")
    parser.add_argument("--power", action="store_true",
                        help="also plant known dependences in displaced copies of the data (slow)")
    parser.add_argument("--no-checksum", action="store_true", help="skip the SHA-256 check")
    args = parser.parse_args()

    if args.calibrate:
        calibrate()
        return 0
    if not self_test():
        sys.exit("self-test failed: nothing is scored")
    if args.self_test:
        return 0
    if not args.dialogues:
        parser.error("--dialogues is required unless --self-test or --calibrate is given")
    exchanges, excluded, total = load(pathlib.Path(args.dialogues), not args.no_checksum)
    print(f"\ndevelopment recordings: {total}")
    for reason, n in excluded.most_common():
        print(f"  excluded {n:>3}  {reason}")
    dates = sorted({d for d, _ in exchanges.values()})
    print(f"eligible exchanges: {len(exchanges)} on {len(dates)} dates")
    if len(exchanges) < 20 or len(dates) < 4:
        print("ABSTAIN: fewer than 20 exchanges or 4 dates are eligible.")
        return 0

    p, scores, ratio, zs = {}, {}, {}, {}
    for name, bounds in SHIFTS.items():
        z, real_sum, twin_sum = family(exchanges, bounds, TWINS, SEED)
        zs[name] = z
        print(f"\ntwins with roles displaced by {bounds[0]:g}-{bounds[1]:g} s ({name})")
        for group, label in (("control", "positive control: co-onset count"),
                             ("primary", "PRIMARY: everything else"),
                             ("timing", "  timing features alone"), ("marks", "  mark features alone")):
            scores[name, group] = held_out_scores(z, exchanges, GROUPS[group])
            p[name, group] = line(label, scores[name, group])
        ratio[name] = real_sum[0] / twin_sum[0]
        print("  pooled pair counts, real over twin mean:")
        for f in range(COUNTS):
            print(f"    {NAMES[f]:<24} {real_sum[f]:>6.0f} / {twin_sum[f]:>8.1f} = {real_sum[f] / twin_sum[f]:.2f}")

    main_scores = scores["conventional", "primary"]
    print("\nprimary by date (conventional twins)")
    date_means = {}
    for d in dates:
        sub = [s for k, s in main_scores.items() if exchanges[k][0] == d]
        date_means[d] = sum(sub) / len(sub)
        print(f"  {d}  exchanges {len(sub):>3}  mean score {date_means[d]:+.3f}")
    above = sum(v > 0 for v in date_means.values())
    print(f"  dates with a positive mean: {above} of {len(dates)}")
    rest = [s for k, s in main_scores.items() if exchanges[k][0] != LARGEST_DATE]
    print(f"  without {LARGEST_DATE}: mean score {sum(rest) / len(rest):+.3f}, p {p_upper(rest):.4f}")
    for d in dates:
        sub = [s for k, s in main_scores.items() if exchanges[k][0] != d]
        print(f"  leaving out {d}: mean score {sum(sub) / len(sub):+.3f}, p {p_upper(sub):.4f}")

    print("\nfeature by feature (mean z of the real exchange against its twins; descriptive)")
    print(f"  {'':<40} {'tight':>14} {'conventional':>16}")
    for f, name in enumerate(NAMES):
        cells = []
        for fam in SHIFTS:
            values = [zs[fam][k][f] for k in zs[fam]]
            mean = sum(values) / len(values)
            sd = math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))
            cells.append(f"{mean:+.2f} (t {mean / (sd / math.sqrt(len(values))) if sd else 0.0:+.1f})")
        print(f"  {name:<40} {cells[0]:>14} {cells[1]:>16}")

    need = len(dates) if len(dates) < 6 else 5
    print()
    if p["conventional", "control"] >= 0.05:
        print("READING: instrument fails — the co-onset count on record is not recovered")
        return 0
    fine = p["tight", "control"] < 0.05 and ratio["tight"] >= 1.25
    print("CO-ONSET SCALE: " + (
        f"fine — it survives twins displaced by only 0.5-2 s (ratio {ratio['tight']:.2f})" if fine else
        f"not separable from shared short bouts — against twins displaced by 0.5-2 s the ratio is {ratio['tight']:.2f}"))
    if p["conventional", "primary"] < 0.05 and above >= need and sum(rest) > 0:
        scale = ("fine: also present against twins displaced by 0.5-2 s" if p["tight", "primary"] < 0.05 else
                 "coarse: absent against twins displaced by 0.5-2 s, so not separable from shared short bouts")
        print(f"READING: structure beyond the co-onset count — {scale}")
    elif p["conventional", "primary"] >= 0.05:
        print("READING: no detectable structure beyond the co-onset count")
    else:
        print("READING: mixed")

    if args.power:
        print(f"\nplanted dependence in displaced copies of the data ({POWER_TWINS} twins; "
              "share of worlds with primary p < 0.05)")
        rng = random.Random(SEED + 7)
        for kind, sizes in (("none", (0.0,)), ("reply", (0.1, 0.2, 0.4)), ("copy", (0.1, 0.2, 0.4))):
            for q in sizes:
                worlds = 20 if kind == "none" else 10
                hits = Counter()
                for w in range(worlds):
                    world = plant(exchanges, "reply" if kind == "none" else kind, q, rng)
                    for name, bounds in SHIFTS.items():
                        hits[name] += verdict(world, bounds, GROUPS["primary"],
                                              twins=POWER_TWINS, seed=SEED + w)[1] < 0.05
                print(f"  {kind:<6} q {q:.1f}:  " + "   ".join(f"{n} {hits[n]}/{worlds}" for n in SHIFTS))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
