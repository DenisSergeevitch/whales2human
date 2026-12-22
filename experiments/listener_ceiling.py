#!/usr/bin/env python3
"""Count the listener opportunities the S01 dialogue annotations actually contain.

Before any forecast: how many times does one local role call while another
role's prior pace is observable and its follow-up window fits inside the
recording? The count is a property of the recordings, not of a design, and it
bounds what any vocal listener test on S01 could ever detect.

An opportunity is not audibility. S01 shows a recorder captured both voices; it
does not show that one whale heard the other. Every number here is an upper
bound. Missing annotation is not silence: "B did not start" means no B coda is
annotated in the window.

Plan: experiments/listener-ceiling-plan.md
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import pathlib
import sys
from collections import Counter, defaultdict
from math import comb, exp, lgamma

EXPECTED_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
ALPHA = 0.05

# Deployment to recording date. Kept as first run so the first report replays.
# Corrected after review: the entries for the seven development dates are right,
# the rest are not (four deployments are not in S01, four S01 deployments are
# missing, three are misdated), and W01 is not their source. The corrected map
# and the counts for all 13 dates are in listener_ceiling_review.py.
DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
    "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-05",
    "sw100a": "2015-04-07", "sw100b": "2015-04-07",
    "sw103a": "2016-04-12",
    "sw104a": "2016-04-13",
    "sw105a": "2016-04-14",
    "sw109a": "2016-04-18",
}
# The seven dates W01 treats as development; the rest are already scored.
DEVELOPMENT = {
    "2014-04-16", "2014-04-24", "2014-04-29",
    "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31",
}


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for [[a, b], [c, d]], in log space so that the
    thousands of opportunities this census counts stay computable."""
    n, row1, col1 = a + b + c + d, a + b, a + c
    lc = lgamma

    def logprob(x: int) -> float:
        return (lc(row1 + 1) - lc(x + 1) - lc(row1 - x + 1)
                + lc(n - row1 + 1) - lc(col1 - x + 1) - lc(n - row1 - col1 + x + 1)
                - (lc(n + 1) - lc(col1 + 1) - lc(n - col1 + 1)))

    lo, hi = max(0, col1 - (n - row1)), min(col1, row1)
    observed = logprob(a)
    return min(1.0, sum(exp(lp) for lp in (logprob(x) for x in range(lo, hi + 1))
                        if lp <= observed + 1e-9))


def minimum_detectable(n: int, base: float) -> float | None:
    """Smallest cue rate reaching p < ALPHA against an equal-sized comparison group.

    p falls monotonically as the cue count rises above the comparison count, so
    the smallest qualifying count is found by bisection rather than by scanning.
    """
    if n == 0 or base <= 0 or base >= 1:
        return None
    cmp_k = round(base * n)
    lo, hi = cmp_k + 1, n
    if lo > hi or fisher_two_sided(hi, n - hi, cmp_k, n - cmp_k) >= ALPHA:
        return None
    while lo < hi:
        mid = (lo + hi) // 2
        if fisher_two_sided(mid, n - mid, cmp_k, n - cmp_k) < ALPHA:
            hi = mid
        else:
            lo = mid + 1
    return (lo / n) / base


def load(path: pathlib.Path, check: bool) -> dict[str, list[dict]]:
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if check and digest != EXPECTED_SHA256:
        sys.exit(f"{path}: SHA-256 {digest}\nexpected {EXPECTED_SHA256}")
    recs: dict[str, list[dict]] = defaultdict(list)
    for row in csv.DictReader(data.decode("utf-8").splitlines()):
        start = float(row["TsTo"])
        recs[row["REC"]].append(
            {
                "role": row["Whale"],
                "start": start,
                "end": start + float(row["Duration"]),
                "tag": row["REC"].split("_")[0][:-3],
            }
        )
    for codas in recs.values():
        codas.sort(key=lambda c: c["start"])
    return recs


def census(recs, m: int, horizon: float):
    """Yield (date, responded) per opportunity, plus an exclusion tally."""
    out, tally = [], Counter()
    per_rec: Counter = Counter()
    cue_ids: set = set()
    for rec_key, codas in recs.items():
        tag = codas[0]["tag"]
        date = DATES.get(tag)
        if date is None:
            tally["unknown deployment"] += len(codas)
            continue
        roles = {c["role"] for c in codas}
        if len(roles) < 2:
            tally["single-role recording"] += len(codas)
            continue
        rec_end = max(c["end"] for c in codas)
        by_role = {r: [c for c in codas if c["role"] == r] for r in roles}
        for cue in codas:
            for other in roles - {cue["role"]}:
                t = cue["start"]
                if rec_end - t < horizon:
                    tally["follow-up window runs past the recording"] += 1
                    continue
                if sum(1 for c in by_role[other] if c["end"] < t) < m:
                    tally["listener's prior pace not observable"] += 1
                    continue
                if any(c["start"] < t <= c["end"] for c in by_role[other]):
                    tally["listener was already calling at the cue"] += 1
                    continue
                responded = any(t < c["start"] <= t + horizon for c in by_role[other])
                out.append((date, responded))
                per_rec[rec_key] += 1
                cue_ids.add((rec_key, round(t, 6)))
    tally["#distinct cue codas"] = len(cue_ids)
    tally["#recordings carrying an opportunity"] = len(per_rec)
    if per_rec:
        tally["#largest recording"] = per_rec.most_common(1)[0][1]
    return out, tally


def baseline(recs, horizon: float) -> dict[str, tuple[int, int]]:
    """Per date: (windows in which the role started, windows examined).

    A baseline window is an H-window of one recording in which no other role
    began a coda during the preceding H seconds, so it carries no cue.
    """
    hits: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for codas in recs.values():
        date = DATES.get(codas[0]["tag"])
        if date is None:
            continue
        roles = {c["role"] for c in codas}
        if len(roles) < 2:
            continue
        first, last = codas[0]["start"], max(c["end"] for c in codas)
        for role in roles:
            mine = [c["start"] for c in codas if c["role"] == role]
            others = [c["start"] for c in codas if c["role"] != role]
            w = first
            while w + horizon <= last:
                if not any(w - horizon <= o < w for o in others):
                    hits[date][1] += 1
                    hits[date][0] += any(w < s <= w + horizon for s in mine)
                w += horizon
    return {d: (h, n) for d, (h, n) in hits.items()}


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--dialogues", required=True, help="path to sperm-whale-dialogues.csv")
    parser.add_argument("--prior", type=int, default=2, help="m, prior codas required of the listener")
    parser.add_argument("--horizon", type=float, default=10.0, help="H, response window in seconds")
    parser.add_argument("--no-checksum", action="store_true", help="skip the SHA-256 check")
    args = parser.parse_args()

    recs = load(pathlib.Path(args.dialogues), not args.no_checksum)
    print(f"recordings: {len(recs)}   codas: {sum(len(v) for v in recs.values())}")
    print()

    print("opportunities as the rules tighten (development dates only)")
    print(f"{'m':>3} {'H':>5}   {'opportunities':>13} {'dates':>6} {'largest date':>13}")
    for m in (1, 2, 3):
        for horizon in (5.0, 10.0, 20.0):
            opps, _ = census(recs, m, horizon)
            dev = [o for o in opps if o[0] in DEVELOPMENT]
            per = Counter(d for d, _ in dev)
            top = f"{max(per.values())} ({max(per, key=per.get)})" if per else "-"
            print(f"{m:>3} {horizon:>4.0f}s   {len(dev):>13} {len(per):>6} {top:>13}")
    print()

    opps, tally = census(recs, args.prior, args.horizon)
    base = baseline(recs, args.horizon)
    print(f"primary setting: m = {args.prior} prior codas, H = {args.horizon:.0f} s")
    print()
    print("rejected cue-listener pairs")
    for reason, n in tally.most_common():
        if not reason.startswith("#"):
            print(f"  {n:>7}  {reason}")
    print()
    print("what the surviving opportunities are made of")
    dev_pairs = len([o for o in opps if o[0] in DEVELOPMENT])
    print(f"  {len(opps):>7}  cue-listener pairs (all dates); {dev_pairs} on development dates")
    for reason in ("#distinct cue codas", "#recordings carrying an opportunity",
                   "#largest recording"):
        if reason in tally:
            print(f"  {tally[reason]:>7}  {reason[1:]}")
    if "#largest recording" in tally and opps:
        print(f"  {tally['#largest recording'] / len(opps):>6.0%}   of all pairs come from that one recording")
    print()

    dev = [o for o in opps if o[0] in DEVELOPMENT]
    per_date = defaultdict(lambda: [0, 0])
    for date, responded in opps:
        per_date[date][1] += 1
        per_date[date][0] += responded

    print(f"{'date':<12} {'dev':>4} {'opps':>6} {'B started':>10} {'rate':>7} "
          f"{'baseline':>9} {'MDRR':>7}")
    for date in sorted(per_date):
        hit, n = per_date[date]
        b_hit, b_n = base.get(date, (0, 0))
        b_rate = b_hit / b_n if b_n else 0.0
        mdrr = minimum_detectable(n, b_rate)
        flag = "yes" if date in DEVELOPMENT else ""
        print(f"{date:<12} {flag:>4} {n:>6} {hit:>10} {hit / n if n else 0:>7.1%} "
              f"{b_rate:>9.1%} {('%.2fx' % mdrr) if mdrr else '-':>7}")
    print()

    n_dev = len(dev)
    per = Counter(d for d, _ in dev)
    b_hit = sum(base.get(d, (0, 0))[0] for d in DEVELOPMENT)
    b_n = sum(base.get(d, (0, 0))[1] for d in DEVELOPMENT)
    b_rate = b_hit / b_n if b_n else 0.0
    pooled = minimum_detectable(n_dev, b_rate)
    share = max(per.values()) / n_dev if n_dev else 0.0
    print(f"development dates: {len(per)} with any opportunity, {n_dev} opportunities")
    print(f"pooled baseline: {b_hit}/{b_n} = {b_rate:.1%}")
    print(f"pooled MDRR: {('%.2fx' % pooled) if pooled else 'undefined'}")
    print(f"largest date supplies {share:.0%} of development opportunities")
    print()

    capable = [d for d in per if (lambda r: r and r <= 1.5)(
        minimum_detectable(per_date[d][1], base.get(d, (0, 0))[0] / base[d][1] if base.get(d, (0, 0))[1] else 0))]
    if len(per) < 3:
        print("FEWER THAN THREE DATES SUPPLY AN OPPORTUNITY: the plan reports this and claims no MDRR.")
    elif len(capable) >= 3:
        print(f"READING: data-capable — {len(capable)} development dates reach MDRR <= 1.5 on their own.")
    elif pooled and pooled <= 1.5:
        print("READING: pooling-only — 1.5x is reached only by pooling dates.")
    elif pooled and pooled > 2:
        print("READING: data-limited — MDRR stays above 2x even pooled.")
    else:
        print(f"READING: between the fixed bands (pooled MDRR {pooled:.2f}x).")
    if share > 0.80:
        print(f"DOMINANCE: one date supplies {share:.0%} of opportunities; no pooled reading is claimed.")

    # The same opportunities counted at the unit this project actually requires.
    print()
    print("the same data with the recording date as the unit: the unweighted sign test")
    print(f"  dates carrying any opportunity: {len(per)}")
    for k in range(len(per) // 2 + 1, len(per) + 1):
        tail = sum(comb(len(per), i) for i in range(k, len(per) + 1)) / 2 ** len(per)
        mark = "  reaches p < 0.05" if tail < ALPHA else ""
        print(f"  {k}/{len(per)} dates in the predicted direction -> one-sided p = {tail:.4f}{mark}")
    print("  This is a limit of the sign test, not of the date unit (corrected after review):")
    print("  a signed-rank test over the same seven dates reaches p < 0.05 with one opposing")
    print("  date if its difference is among the three smallest. See listener_ceiling_review.py.")
    print()
    print("NOTE, after review: counts on the seven development dates are as first reported.")
    print("The other dates above use a wrong deployment-to-date map and omit four deployments;")
    print("the composition figures cover every mapped date, not the development dates alone.")
    print("listener_ceiling_review.py prints the corrected figures.")

    # How far MDRR moves if the baseline is wrong, since the baseline is the
    # weakest input and is diluted by silent stretches of each recording.
    print()
    print("pooled MDRR if the baseline were different (the baseline is the weakest input)")
    for alt in (0.13, 0.30, 0.50):
        value = minimum_detectable(n_dev, alt)
        print(f"  baseline {alt:>4.0%} -> MDRR {('%.2fx' % value) if value else 'undefined'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
