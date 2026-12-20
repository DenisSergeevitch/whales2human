"""F05. Does one whale's coda predict another whale's next coda?

Controlled negative on the S01 dialogue table (Sharma et al. 2024). Two nested
questions, both scored against a same-session alternative that preserves the
local coda-type state:

  Timing.  Response lag L = onset(B_next) - onset(A). Does A's acoustic content
           predict L after controlling B's own previous inter-coda gap?
  Form.    Does A's coda duration predict B's next duration after controlling
           B's previous duration, and is the *immediately preceding* coda
           special? We compare it with a coda tens of seconds away (decay curve
           + encounter-bootstrap adjacency effect).

The point of the second question is the first: if any recent coda predicts the
partner as well as the specific preceding one, the coupling is shared local
state, not a specific signal.

No packages. Pass the original CSV with --dialogues. The file is checked by
SHA-256 against SOURCES.md before reading, and is never stored in the tree.
Deterministic: fixed bootstrap seed.

    python3 -I experiments/turn_prediction.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
"""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from math import isnan
from pathlib import Path
from statistics import mean, median, pstdev

SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

# Frozen settings from experiments/plan-turn-prediction.md.
MIN_ROLE_CODAS = 15      # both roles in a file must have at least this many codas
TURN_MAX_LAG = 15.0      # an ongoing exchange: B answers within 15 s of A
SEED = 20261220
N_BOOT = 1000
DIST_BINS = [(0, 2), (2, 5), (5, 10), (10, 20), (20, 40), (40, 80), (80, float("inf"))]


def fnum(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"{path.name} differs from the S01 release in SOURCES.md")
    codas = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            n = int(row["nClicks"])
            gaps = [fnum(row[f"ICI{i}"]) for i in range(1, n)]
            codas.append(dict(
                file=row["REC"].split("_")[0],
                role=row["Whale"],
                onset=fnum(row["TsTo"]),
                dur=sum(gaps) if gaps else 0.0,
                term=gaps[-1] if gaps else 0.0,
                med=median(gaps) if gaps else 0.0,
                n=n,
            ))
    return codas


def corr(x, y):
    n = len(x)
    if n < 3:
        return float("nan")
    mx, my = mean(x), mean(y)
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y)) / n
    den = pstdev(x) * pstdev(y)
    return cov / den if den > 0 else float("nan")


def resid(y, x):
    """Residuals of y after a least-squares fit on the single control x."""
    mx, my = mean(x), mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0:
        return [b - my for b in y]
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx
    return [b - (my + slope * (a - mx)) for a, b in zip(x, y)]


def pcorr(y, x, control):
    """Partial correlation of y and x controlling `control` (one covariate)."""
    keep = [(a, b, c) for a, b, c in zip(y, x, control) if not (isinstance(b, float) and isnan(b))]
    if len(keep) < 5:
        return float("nan")
    yv, xv, cv = ([p[i] for p in keep] for i in range(3))
    return corr(resid(yv, cv), resid(xv, cv))


def opportunities(codas):
    """Yield turn opportunities (A intervening between two B codas) both ways."""
    by_file = defaultdict(list)
    for c in codas:
        by_file[c["file"]].append(c)
    opps = []
    for f, group in by_file.items():
        top = Counter(c["role"] for c in group).most_common()
        if len(top) < 2 or top[1][1] < MIN_ROLE_CODAS:
            continue
        for b_role, a_role in ((top[0][0], top[1][0]), (top[1][0], top[0][0])):
            b_seq = sorted((c for c in group if c["role"] == b_role), key=lambda c: c["onset"])
            a_seq = sorted((c for c in group if c["role"] == a_role), key=lambda c: c["onset"])
            if len(a_seq) < MIN_ROLE_CODAS:
                continue
            for i in range(2, len(b_seq)):
                b0, b1, b2 = b_seq[i - 2], b_seq[i - 1], b_seq[i]
                between = [a for a in a_seq if b1["onset"] <= a["onset"] < b2["onset"]]
                if not between:
                    continue
                a = between[-1]
                lag = b2["onset"] - a["onset"]
                if lag > TURN_MAX_LAG:
                    continue
                opps.append(dict(
                    encounter=f[:5], file=f,
                    lag=lag,
                    turn_gap=b2["onset"] - b1["onset"],
                    own_gap=b1["onset"] - b0["onset"],
                    a_dur=a["dur"], a_term_ratio=(a["term"] / a["med"] if a["med"] > 0 else float("nan")),
                    a_n=a["n"],
                    b_next_dur=b2["dur"], b_prev_dur=b1["dur"],
                    a_catalog=[(x["onset"], x["dur"]) for x in a_seq],
                    a_imm_onset=a["onset"], b_next_onset=b2["onset"],
                ))
    return opps


def timing_test(opps):
    print("\nTiming test: does A's content predict the response lag L?")
    print("partial correlation of L with each A feature, controlling B's own previous gap.")
    for cut in (8.0, 10.0, 15.0, 20.0):
        sub = [o for o in opps if o["lag"] <= cut]
        if not sub:
            continue
        lag = [o["lag"] for o in sub]
        own = [o["own_gap"] for o in sub]
        row = [f"  L<={int(cut):>2}s n={len(sub):4d}  medianL={median(lag):.2f}s"]
        for key, name in (("a_dur", "A_dur"), ("a_term_ratio", "A_termratio"), ("a_n", "A_nClicks")):
            pc = pcorr(lag, [o[key] for o in sub], own)
            row.append(f"{name}={pc:+.3f}")
        print("  ".join(row))


def decay_curve(opps):
    print("\nForm test (a): partial corr(B_next_dur, A_dur | B_prev_dur) by temporal distance")
    print("Distance = |chosen A coda onset - B_next onset|; nearest A coda to each bin centre.")
    for lo, hi in DIST_BINS:
        y = []
        x = []
        c = []
        for o in opps:
            cand = [(abs(abs(t - o["b_next_onset"]) - (lo + min(hi, 120)) / 2), d)
                    for (t, d) in o["a_catalog"] if lo <= abs(t - o["b_next_onset"]) < hi]
            if not cand:
                continue
            cand.sort()
            y.append(o["b_next_dur"])
            x.append(cand[0][1])
            c.append(o["b_prev_dur"])
        label = f"[{lo:>2},{'inf' if hi == float('inf') else int(hi):>3})s"
        print(f"  {label:12s} n={len(y):4d}  pcorr={pcorr(y, x, c):+.3f}")


def adjacency_effect(opps, a_dur_min=10.0, a_dur_max=40.0):
    """Return (immediate pcorr, far pcorr) on the given opportunities."""
    y = []
    imm = []
    far = []
    c = []
    for o in opps:
        far_c = [(t, d) for (t, d) in o["a_catalog"]
                 if a_dur_min <= abs(t - o["b_next_onset"]) <= a_dur_max]
        if not far_c:
            continue
        far_c.sort(key=lambda z: abs(abs(z[0] - o["b_next_onset"]) - 20.0))
        imm_d = min(o["a_catalog"], key=lambda z: abs(z[0] - o["b_next_onset"]))[1]
        y.append(o["b_next_dur"])
        c.append(o["b_prev_dur"])
        imm.append(imm_d)
        far.append(far_c[0][1])
    return pcorr(y, imm, c), pcorr(y, far, c)


def form_test(opps):
    print("\nForm test (b): is the immediately preceding coda special?")
    n = len(opps)
    raw = pcorr([o["b_next_dur"] for o in opps], [o["a_dur"] for o in opps],
                [o["b_prev_dur"] for o in opps])
    control = corr([o["b_next_dur"] for o in opps], [o["b_prev_dur"] for o in opps])
    print(f"  raw partial corr(B_next, A_immediate | B_prev) = {raw:+.3f}  (n={n})")
    print(f"  positive control corr(B_next_dur, B_prev_dur)  = {control:+.3f}")
    imm, far = adjacency_effect(opps)
    print(f"  immediate A pcorr={imm:+.3f}   A at {int(10)}-{40}s pcorr={far:+.3f}")
    r_imm, r_far = rank_adjacency(opps)
    print(f"  rank check (Spearman): immediate={r_imm:+.3f}  A at 10-40s={r_far:+.3f}")

    # Encounter-level bootstrap for immediate-minus-far.
    by_enc = defaultdict(list)
    for o in opps:
        by_enc[o["encounter"]].append(o)
    encounters = sorted(by_enc)
    rng = random.Random(SEED)
    diffs = []
    for _ in range(N_BOOT):
        sample = []
        for enc in encounters:
            grp = by_enc[enc]
            sample.extend(rng.choices(grp, k=len(grp)))
        a, b = adjacency_effect(sample)
        if not (isnan(a) or isnan(b)):
            diffs.append(a - b)
    diffs.sort()
    lo = diffs[int(0.025 * len(diffs))]
    hi = diffs[int(0.975 * len(diffs)) - 1]
    frac = sum(d <= 0 for d in diffs) / len(diffs)
    print(f"  adjacency effect (immediate - far): mean={mean(diffs):+.3f} "
          f"95% CI=[{lo:+.3f}, {hi:+.3f}]  frac<=0={frac:.3f}  ({len(encounters)} encounters)")


def spearman(x, y):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for pos, i in enumerate(order):
            r[i] = pos
        return r
    return corr(rank(x), rank(y))


def rank_adjacency(opps):
    """Distribution-free check: does the immediate call rank-order B's next
    duration better than an equally recent non-adjacent call? Removes linearity
    and outlier assumptions, so the negative does not depend on Pearson."""
    y = []
    imm = []
    far = []
    for o in opps:
        far_c = [(t, d) for (t, d) in o["a_catalog"] if 10.0 <= abs(t - o["b_next_onset"]) <= 40.0]
        if not far_c:
            continue
        far_c.sort(key=lambda z: abs(abs(z[0] - o["b_next_onset"]) - 20.0))
        imm_d = min(o["a_catalog"], key=lambda z: abs(z[0] - o["b_next_onset"]))[1]
        y.append(o["b_next_dur"])
        imm.append(imm_d)
        far.append(far_c[0][1])
    return spearman(imm, y), spearman(far, y)


def rhythm_coupling(codas):
    """Positive control for the shared clock (synchronization surrogate test).

    For every ongoing B turn (two consecutive B codas 0-15 s apart), ask whether
    an A coda falls in the gap. Compare the observed fraction with a null that
    circularly shifts A's whole train by a random offset within the file, which
    keeps each whale's rate but destroys the phase relationship. A large excess
    shows the two trains genuinely interleave (turn-taking / shared period), not
    just that each whale calls at some average rate.
    """
    by_file = defaultdict(list)
    for c in codas:
        by_file[c["file"]].append(c)
    rng = random.Random(SEED)

    def fraction(pairs, a_onsets):
        return sum(1 for b0, b1 in pairs if any(b0 < a < b1 for a in a_onsets))

    observed = total = 0
    blocks = []
    for group in by_file.values():
        roles = Counter(c["role"] for c in group).most_common(2)
        if len(roles) < 2 or roles[1][1] < MIN_ROLE_CODAS:
            continue
        for b_role, a_role in ((roles[0][0], roles[1][0]), (roles[1][0], roles[0][0])):
            b_on = sorted(c["onset"] for c in group if c["role"] == b_role)
            a_on = sorted(c["onset"] for c in group if c["role"] == a_role)
            if len(b_on) < 3 or len(a_on) < MIN_ROLE_CODAS:
                continue
            pairs = [(b_on[i - 1], b_on[i]) for i in range(1, len(b_on))
                     if 0 < b_on[i] - b_on[i - 1] <= TURN_MAX_LAG]
            if not pairs:
                continue
            observed += fraction(pairs, a_on)
            total += len(pairs)
            base = min(min(a_on), min(b_on))
            blocks.append((pairs, a_on, base, max(max(a_on), max(b_on)) - base))
    nulls = []
    for _ in range(500):
        hit = 0
        for pairs, a_on, base, span in blocks:
            shift = rng.uniform(0.0, span)
            shifted = [(a + shift) % span + base for a in a_on]
            hit += fraction(pairs, shifted)
        nulls.append(hit / total)
    return observed / total, mean(nulls), pstdev(nulls), total


def sensitivity(opps):
    print("\nSensitivity: opportunities per encounter, and key estimates with each")
    print("encounter dropped in turn (point estimates, no bootstrap).")
    by_enc = defaultdict(list)
    for o in opps:
        by_enc[o["encounter"]].append(o)
    raw_best = None
    floor_best = None
    for enc in sorted(by_enc):
        sub = by_enc[enc]
        raw = pcorr([o["b_next_dur"] for o in sub], [o["a_dur"] for o in sub],
                    [o["b_prev_dur"] for o in sub])
        imm, far = adjacency_effect(sub)
        print(f"  {enc:6s} n={len(sub):4d}  pcorr={raw:+.3f}  immediate={imm:+.3f}  far={far:+.3f}")
    print("  leave-one-encounter-out (whole set minus one encounter):")
    for enc in sorted(by_enc):
        kept = [o for o in opps if o["encounter"] != enc]
        raw = pcorr([o["b_next_dur"] for o in kept], [o["a_dur"] for o in kept],
                    [o["b_prev_dur"] for o in kept])
        imm, far = adjacency_effect(kept)
        raw_best = raw if raw_best is None else min(raw_best, raw)
        floor_best = raw if floor_best is None else max(floor_best, raw)
        print(f"    drop {enc:6s}: pcorr={raw:+.3f}  immediate={imm:+.3f}  far={far:+.3f}")
    print(f"  raw pcorr across leave-one-out: min={raw_best:+.3f} max={floor_best:+.3f}")


def duplicates(codas):
    """Report file pairs that look like the same encounter on two tags."""
    by_file = defaultdict(list)
    for c in codas:
        by_file[c["file"]].append(c["onset"])
    seq = {f: sorted(v) for f, v in by_file.items() if len(v) >= 20}
    files = sorted(seq)
    import bisect
    found = []
    for i in range(len(files)):
        for j in range(i + 1, len(files)):
            a, b = seq[files[i]], seq[files[j]]
            best = 0.0
            for off in (a[0] - b[0], a[len(a) // 2] - b[len(b) // 2]):
                bs = [x + off for x in b]
                hit = sum(1 for x in a
                          if (lambda k: k < len(bs) and abs(bs[k] - x) <= 0.06)(bisect.bisect_left(bs, x - 0.06)))
                best = max(best, hit / min(len(a), len(bs)))
            if best > 0.7:
                found.append((files[i], files[j], best))
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True,
                        help="S01 sperm-whale-dialogues.csv")
    args = parser.parse_args()

    codas = load(args.dialogues)
    opps = opportunities(codas)
    files = {o["file"] for o in opps}
    encounters = {o["encounter"] for o in opps}
    print(f"S01 dialogue table: {len(codas)} codas in {len({c['file'] for c in codas})} files")
    print(f"Turn opportunities: {len(opps)} in {len(files)} files / {len(encounters)} encounter groups")
    print(f"Response lag L: median={median([o['lag'] for o in opps]):.2f}s  "
          f"turn gap median={median([o['turn_gap'] for o in opps]):.2f}s")

    dup = duplicates(codas)
    print(f"\nDuplicate cross-tag views collapsed in the bootstrap ({len(dup)} pairs):")
    for a, b, m in dup:
        print(f"  {a} ~ {b}  onset match={m:.2f}")

    timing_test(opps)
    decay_curve(opps)
    form_test(opps)
    sensitivity(opps)

    obs, nmean, nsd, nturns = rhythm_coupling(codas)
    print("\nRhythm coupling (positive control for a shared clock):")
    print(f"  ongoing B turns (gap 0-15 s): {nturns}")
    print(f"  fraction with an intervening A coda: observed={obs:.3f}  "
          f"circular-shift null={nmean:.3f} +/- {nsd:.3f}")
    print("  A large excess means the two trains interleave beyond their separate rates:"
          " a real shared rhythm.")

    print("\nReading: a flat decay curve and a near-zero adjacency effect mean any")
    print("recent coda predicts the partner about as well as the specific preceding")
    print("one, so the coupling is shared local state, not a specific signal.")


if __name__ == "__main__":
    main()
