#!/usr/bin/env python3
"""Does synchrony between voices build up during an exchange?

For each S01 recording with two or more local roles, split its codas into an
early and a late half, count cross-role onsets within a short window in each
half, compare each count with a null that shifts every role's onsets by 2-10 s
inside the half, and contrast the two excess ratios.

A recorder is not a listener, role labels are annotations, and "early" means
early in the annotated stretch. Whatever this prints is a timing pattern.

Plan: experiments/sync-buildup-plan.md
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
SEED = 1002
REPLICATES = 1000
FLIPS = 10000
MIN_ROLE_CODAS = 3
MIN_SPAN = 20.0
SHIFT = (2.0, 10.0)
LARGEST_DATE = "2015-03-02"

DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}  # the seven development dates, as pinned by W01


def co_onsets(streams: dict[str, list[float]], window: float) -> int:
    """Pairs of onsets from different roles at most `window` apart."""
    roles = sorted(streams)
    total = 0
    for i, a in enumerate(roles):
        for b in roles[i + 1:]:
            other = streams[b]
            for t in streams[a]:
                total += bisect_right(other, t + window) - bisect_left(other, t - window)
    return total


def shifted(streams, t0: float, span: float, rng: random.Random):
    out = {}
    for role, onsets in streams.items():
        s = rng.uniform(*SHIFT) * rng.choice((-1, 1))
        out[role] = sorted(t0 + ((t - t0 + s) % span) for t in onsets)
    return out


def half_stats(streams, window: float, rng: random.Random):
    """Observed co-onsets, null mean, and the null replicates for one half."""
    every = [t for onsets in streams.values() for t in onsets]
    t0, span = min(every), max(every) - min(every)
    observed = co_onsets(streams, window)
    null = [co_onsets(shifted(streams, t0, span, rng), window) for _ in range(REPLICATES)]
    return observed, sum(null) / len(null), null


def split(codas):
    """Early and late halves by coda count; an odd middle coda goes early."""
    cut = (len(codas) + 1) // 2
    return codas[:cut], codas[cut:]


def as_streams(codas):
    streams = defaultdict(list)
    for role, t in codas:
        streams[role].append(t)
    return {r: sorted(v) for r, v in streams.items()}


def ineligible(half) -> str | None:
    streams = as_streams(half)
    if sum(1 for v in streams.values() if len(v) >= MIN_ROLE_CODAS) < 2:
        return "a half lacks two roles with three codas each"
    times = [t for _, t in half]
    if max(times) - min(times) < MIN_SPAN:
        return "a half spans under 20 s"
    return None


def keep_active(half):
    """Roles with at least three codas in this half; sparser roles are dropped."""
    streams = as_streams(half)
    return {r: v for r, v in streams.items() if len(v) >= MIN_ROLE_CODAS}


def score(exchanges, window: float, seed: int = SEED):
    """exchanges: {key: (date, [(role, onset), ...] sorted by onset)}."""
    rng = random.Random(seed)
    rows, excluded = [], Counter()
    pooled = {"early": [0, [0.0] * REPLICATES], "late": [0, [0.0] * REPLICATES]}
    for key in sorted(exchanges):
        date, codas = exchanges[key]
        if len({r for r, _ in codas}) < 2:
            excluded["single-role recording"] += 1
            continue
        early, late = split(codas)
        reason = ineligible(early) or ineligible(late)
        if reason:
            excluded[reason] += 1
            continue
        result = {}
        for name, half in (("early", early), ("late", late)):
            obs, mean, null = half_stats(keep_active(half), window, rng)
            result[name] = (obs, mean)
            pooled[name][0] += obs
            pooled[name][1] = [a + b for a, b in zip(pooled[name][1], null)]
        r_early = (result["early"][0] + 0.5) / (result["early"][1] + 0.5)
        r_late = (result["late"][0] + 0.5) / (result["late"][1] + 0.5)
        rows.append({"key": key, "date": date, "n": len(codas), "early": result["early"],
                     "late": result["late"], "d": math.log(r_late) - math.log(r_early)})
    return rows, excluded, pooled


def sign_flip(values, seed: int = SEED) -> float:
    rng = random.Random(seed + 1)
    observed = abs(sum(values) / len(values))
    hits = sum(
        abs(sum(v if rng.random() < 0.5 else -v for v in values) / len(values)) >= observed - 1e-12
        for _ in range(FLIPS)
    )
    return (hits + 1) / (FLIPS + 1)


def above_null(observed: int, null: list[float]) -> tuple[float, bool]:
    cutoff = sorted(null)[int(0.975 * len(null))]
    return cutoff, observed > cutoff


def self_test() -> bool:
    """Independent roles must show no excess; a planted late alignment must show."""
    rng = random.Random(7)
    flat, planted = {}, {}
    for k in range(40):
        a = sorted(rng.uniform(0, 400) for _ in range(60))
        b = sorted(rng.uniform(0, 400) for _ in range(60))
        flat[f"f{k}"] = ("d", sorted([("1", t) for t in a] + [("2", t) for t in b], key=lambda x: x[1]))
        late_a = [t for t in a if t >= 200]
        b2 = sorted([t for t in b if t < 200][: 30] + [t + rng.uniform(-0.2, 0.2) for t in late_a[:30]])
        planted[f"p{k}"] = ("d", sorted([("1", t) for t in a] + [("2", t) for t in b2], key=lambda x: x[1]))
    f_rows, _, f_pool = score(flat, 0.5, seed=11)
    p_rows, _, _ = score(planted, 0.5, seed=12)
    f_mean = sum(r["d"] for r in f_rows) / len(f_rows)
    p_mean = sum(r["d"] for r in p_rows) / len(p_rows)
    flat_ok = abs(f_mean) < 0.15 and sign_flip([r["d"] for r in f_rows]) > 0.05
    flat_ratio = f_pool["early"][0] / (sum(f_pool["early"][1]) / REPLICATES)
    plant_ok = p_mean > 0.5 and sign_flip([r["d"] for r in p_rows]) < 0.01
    print(f"self-test  independent roles: mean D {f_mean:+.3f}, pooled early ratio {flat_ratio:.2f}"
          f"  -> {'ok' if flat_ok and 0.85 < flat_ratio < 1.15 else 'FAIL'}")
    print(f"self-test  planted late alignment: mean D {p_mean:+.3f}  -> {'ok' if plant_ok else 'FAIL'}")
    return flat_ok and plant_ok and 0.85 < flat_ratio < 1.15


def load(path: pathlib.Path, check: bool):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if check and digest != EXPECTED_SHA256:
        sys.exit(f"{path}: SHA-256 {digest}\nexpected {EXPECTED_SHA256}")
    recs = defaultdict(list)
    for row in csv.DictReader(data.decode("utf-8").splitlines()):
        date = DATES.get(row["REC"].split("_")[0][:-3])
        if date:
            recs[row["REC"]].append((date, row["Whale"], float(row["TsTo"])))
    return {k: (v[0][0], sorted(((r, t) for _, r, t in v), key=lambda x: x[1])) for k, v in recs.items()}


def summarise(rows, label: str) -> None:
    values = [r["d"] for r in rows]
    if not values:
        print(f"{label}: no eligible exchanges")
        return
    mean = sum(values) / len(values)
    positive = sum(v > 0 for v in values)
    print(f"{label}: {len(values)} exchanges, mean D {mean:+.3f}, "
          f"{positive} positive / {len(values) - positive} not, sign-flip p {sign_flip(values):.4f}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dialogues", help="path to sperm-whale-dialogues.csv")
    parser.add_argument("--self-test", action="store_true", help="run only the synthetic self-test")
    parser.add_argument("--no-checksum", action="store_true", help="skip the SHA-256 check")
    args = parser.parse_args()

    if not self_test():
        sys.exit("self-test failed: nothing is scored")
    if args.self_test:
        return 0
    if not args.dialogues:
        parser.error("--dialogues is required unless --self-test is given")
    exchanges = load(pathlib.Path(args.dialogues), not args.no_checksum)
    print(f"\ndevelopment recordings: {len(exchanges)}")

    rows, excluded, pooled = score(exchanges, 0.5)
    for reason, n in excluded.most_common():
        print(f"  excluded {n:>3}  {reason}")
    dates = sorted({r["date"] for r in rows})
    print(f"eligible exchanges: {len(rows)} on {len(dates)} dates\n")
    if len(rows) < 20 or len(dates) < 4:
        print("ABSTAIN: fewer than 20 exchanges or 4 dates are eligible.")
        return 0

    print("pooled co-onsets within 0.5 s")
    verdict_half = {}
    for name in ("early", "late"):
        obs, null = pooled[name]
        cutoff, over = above_null(obs, null)
        verdict_half[name] = over
        print(f"  {name:<5} observed {obs:>5}   null mean {sum(null) / len(null):8.1f}   "
              f"null 97.5% {cutoff:8.1f}   ratio {obs / (sum(null) / len(null)):.2f}"
              f"   {'above null' if over else 'within null'}")
    print()

    summarise(rows, "primary, all eligible exchanges")
    mean = sum(r["d"] for r in rows) / len(rows)
    p = sign_flip([r["d"] for r in rows])
    print("\nby date (equal weight per exchange)")
    date_means = {}
    for date in dates:
        sub = [r["d"] for r in rows if r["date"] == date]
        date_means[date] = sum(sub) / len(sub)
        print(f"  {date}  exchanges {len(sub):>3}  mean D {date_means[date]:+.3f}")
    pos_dates = sum(v > 0 for v in date_means.values())
    print(f"  dates with a positive mean: {pos_dates} of {len(dates)}")

    rest = [r for r in rows if r["date"] != LARGEST_DATE]
    rest_mean = sum(r["d"] for r in rest) / len(rest) if rest else 0.0
    print()
    summarise(rest, f"without {LARGEST_DATE}")
    biggest = max(rows, key=lambda r: r["n"])
    summarise([r for r in rows if r is not biggest], f"without the largest exchange ({biggest['key']}, {biggest['n']} codas)")
    for date in dates:
        summarise([r for r in rows if r["date"] != date], f"leaving out {date}")

    need = len(dates) if len(dates) < 6 else 5
    print()
    if p < 0.05 and mean > 0 and pos_dates >= need and rest_mean > 0:
        print("READING: build-up")
    elif p < 0.05 and mean < 0 and (len(dates) - pos_dates) >= need and rest_mean < 0:
        print("READING: decay")
    elif verdict_half["early"] and verdict_half["late"]:
        print("READING: standing — excess in both halves, no reliable difference between them")
    elif not verdict_half["early"] and not verdict_half["late"]:
        print("READING: none — neither half exceeds its null")
    else:
        print("READING: mixed")

    print("\nsensitivity only (other windows)")
    for window in (0.25, 1.0):
        s_rows, _, s_pool = score(exchanges, window)
        ratios = "  ".join(
            f"{n} ratio {s_pool[n][0] / (sum(s_pool[n][1]) / REPLICATES):.2f}" for n in ("early", "late"))
        values = [r["d"] for r in s_rows]
        print(f"  window {window:.2f} s: mean D {sum(values) / len(values):+.3f}, "
              f"sign-flip p {sign_flip(values):.4f}; {ratios}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
