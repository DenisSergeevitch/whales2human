"""Usage: python3 -I experiments/own_cycle_2018.py DATA_DIR [--gate | --test]

Holdout of T-465's own-cycle model on the 2018 S04 tags (T-738); see own-cycle-2018-plan.md.
DATA_DIR holds S04/*.xls and t465/own_cycle.py from #465 at commit 82356744, which is checked by
SHA-256 and imported unchanged. Requires xlrd 2.0.2; otherwise the standard library. Nothing is written.
"""

import argparse
import hashlib
import math
import random
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import xlrd

T465 = "d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47"
SAMPLE = {"sw140a": (2, 3, 15, 16), "sw140b": (11, 12, 13, 14, 25, 27), "sw143a": tuple(range(1, 10))}
FLAGS_ONLY = {"sw140b": (7, 8, 19, 21, 26, 28, 30, 31, 33, 36, 38)}
DATES = {"sw140a": "2018-05-20", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
CLIPS = [(tag, c) for tag in sorted(SAMPLE) for c in SAMPLE[tag]]
SHIFT = 10_000                     # s per clip number on a tag's timeline, so nothing crosses a clip
BOOT, BOOT_SEED = 2000, 20261222
NEAR = Fraction(1, 10)             # ms, T-465's caller check


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load_t465(directory):
    if sha256(directory / "own_cycle.py") != T465:
        raise SystemExit("SHA-256 mismatch for t465/own_cycle.py")
    sys.path.insert(0, str(directory))
    import own_cycle
    return own_cycle


def digests():
    out = {}
    for manifest in ("inputs.sha256", "sensor-shape.sha256"):
        entries = Path(__file__).with_name(manifest).read_text().split()
        out.update((path.removeprefix("S04/"), digest) for digest, path in zip(entries[0::2], entries[1::2]))
    return out


def make(oc, line, tag, clip, times, focal, ipi=None):
    """One worksheet row as a T-465 row on its tag's timeline."""
    start = (times[0] + clip * SHIFT) * oc.U
    assert start.denominator == 1
    return oc.make_row(line, tag, len(times), [str(b - a) for a, b in zip(times, times[1:])],
                       int(start), focal, DATES[tag], ipi)


def worksheets(oc, s04):
    """All rows of the 30 worksheets, the rows of the 19 sample clips, and each row's clip."""
    known = digests()
    rows, sample, clip_of = [], [], {}
    for tag in sorted(DATES):
        for clip in sorted(SAMPLE.get(tag, ()) + FLAGS_ONLY.get(tag, ())):
            name = f"{tag}_Coda_{clip}.xls"
            if sha256(s04 / name) != known[name]:
                raise SystemExit(f"SHA-256 mismatch for {name}")
            sheet = xlrd.open_workbook(s04 / name).sheet_by_index(0)
            for r in range(1, sheet.nrows):
                times = [round(Fraction(repr(float(v))), 12)
                         for v in (sheet.cell_value(r, c) for c in range(4, sheet.ncols)) if v != ""]
                if len(times) < 2:
                    continue
                focal, ipi = sheet.cell_value(r, 1), sheet.cell_value(r, 3)
                row = make(oc, len(rows) + 1, tag, clip, times, {1.0: 1, 0.0: 0}.get(focal),
                           None if ipi == "" else Fraction(repr(float(ipi))))
                rows.append(row)
                clip_of[row["line"]] = (tag, clip)
                if clip in SAMPLE.get(tag, ()):
                    sample.append(row)
    return rows, sample, clip_of


def median(values):
    v, n = sorted(values), len(values)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def far_ends(oc, ctx, clip_of):
    """Per tag, ends of complete other codas not within 0.10 ms of the wearer signature from the
    tag's other sample clips (at least 10 wearer rows with an IPI)."""
    out = {}
    for tag, c in ctx.items():
        wear = [(clip_of[r["line"]], r["ipi"]) for r in c["group"] if r["focal"] == 1 and r["ipi"] is not None]
        keep, near = [], 0
        for r in c["group"]:
            if r["focal"] != 0 or not r["complete"]:
                continue
            ipis = [x for k, x in wear if k != clip_of[r["line"]]]
            sig = median(ipis) if len(ipis) >= 10 else None
            if sig is not None and r["ipi"] is not None and abs(r["ipi"] - sig) <= NEAR:
                near += 1
            else:
                keep.append(r["end"])
        out[tag] = sorted(keep)
        print(f"  {tag}: {near} of {near + len(keep)} complete other codas are IPI-near")
    return out


def jackknife(oc, ivs, clip_of, build, which):
    """Delete-one-clip jackknife SE of the first coefficient, with T-465's formula. A deleted clip's
    intervals leave the data entirely, risk sets included, before the refit."""
    keys = sorted({clip_of[v["line"]] for v in ivs if v["event"]})
    bs = [oc.fit(build([v for v in ivs if clip_of[v["line"]] != k]), which)[0] for k in keys]
    mean = sum(bs) / len(bs)
    return math.sqrt((len(bs) - 1) / len(bs) * sum((b - mean) ** 2 for b in bs))


def report(oc, name, ivs, clip_of, build, which):
    D = build(ivs)
    beta = oc.fit(D, which)[0]
    se = jackknife(oc, ivs, clip_of, build, which)
    print(f"  {name}: O {oc.observed(D)}, E_own {oc.e_own(D):.6f}, HR {math.exp(beta):.6f} "
          f"(clip jackknife {math.exp(beta - 1.96 * se):.6f} to {math.exp(beta + 1.96 * se):.6f})")


def bootstrap(by_clip, n=BOOT, seed=BOOT_SEED):
    rng = random.Random(seed)
    sums = sorted(sum(by_clip[rng.choice(CLIPS)] for _ in CLIPS) for _ in range(n))
    return sums[int(0.025 * n)], sums[int(0.975 * n) - 1]


def verdict(n_ev, e_rot, beta, p_lower, p_upper, gain, per, beta_dom, per_date, low):
    if n_ev < 100 or e_rot < 30:
        return "evidence gap"
    scored = [g for n, g in per.values() if n >= 10]
    if (beta < 0 and p_lower <= 0.05 and gain > 0 and scored
            and 2 * sum(g > 0 for g in scored) >= len(scored) and beta_dom < 0):
        return "supported (waiting)"
    if (beta >= 0 and all(b >= 0 for b in per_date.values()) and low > 0.70) or (beta > 0 and p_upper <= 0.05):
        return "refuted"
    return "inconclusive"


def run(oc, data, gate_only):
    rows, sample, clip_of = worksheets(oc, data / "S04")
    flagged = oc.flag_duplicates(rows, DATES)
    ivs, why, ctx = oc.build(sample, DATES, flagged, censor_flags=True)
    print(f"worksheets 30 ({len(CLIPS)} sample clips); rows {len(rows)}, in sample clips {len(sample)} "
          f"({sum(r['focal'] == 1 for r in sample)} wearer, {sum(r['focal'] == 0 for r in sample)} other)")
    print(f"duplicate-flagged rows {len(flagged)}, in sample clips {sum(r['line'] in flagged for r in sample)}")
    print("candidate wearer rows: " + ", ".join(f"{k} {why[k]}" for k in oc.REASONS) + f"; sum {sum(why.values())}")
    rs = oc.risk_sets(ivs)
    clip = [clip_of[ivs[i]["line"]] for i, _, _ in rs]
    date = [ivs[i]["date"] for i, _, _ in rs]
    print(f"intervals {len(ivs)}, events {len(rs)}, censored {len(ivs) - len(rs)}; "
          f"activity clusters {sum(len(c['clusters']) for c in ctx.values())}")
    oth = {t: oc.ends_index(c["group"]) for t, c in ctx.items()}
    own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"] and r["line"] not in flagged)
           for t, c in ctx.items()}
    D = oc.design(ivs, rs, oth, own)
    shifts = oc.rotation_shifts(ctx, oc.ROTATIONS)
    rot_z, counts, betas = [0] * len(D), [], []
    for rot in shifts:
        Dr = oc.design(ivs, rs, {t: sorted(rot[t].values()) for t in ctx}, own)
        z = [X[pos][0] for _, X, pos in Dr]
        counts.append(sum(z))
        rot_z = [a + b for a, b in zip(rot_z, z)]
        if not gate_only:
            betas.append(oc.fit(Dr, oc.FULL)[0])
    R = len(shifts)
    e_rot = [z / R for z in rot_z]
    o = [X[pos][0] for _, X, pos in D]
    e_own = [sum(x[0] for x in X) / len(X) for _, X, _ in D]
    delta = [a - 2 * b + c for a, b, c in zip(o, e_own, e_rot)]
    groups = (("tag", [ivs[i]["tag"] for i, _, _ in rs], lambda v: v["tag"]),
              ("date", date, lambda v: v["date"]),
              ("clip", clip, lambda v: clip_of[v["line"]]))
    for name, labels, key in groups:
        print(f"-- by {name}: intervals, events, E_rot" + ("" if gate_only else ", O, E_own, Delta"))
        for g in sorted(set(map(key, ivs))):
            pick = [k for k, x in enumerate(labels) if x == g]
            line = (f"   {g if name != 'clip' else f'{g[0]}_Coda_{g[1]}'}: {sum(key(v) == g for v in ivs)}, "
                    f"{len(pick)}, {sum(e_rot[k] for k in pick):.6f}")
            if not gate_only:
                line += (f", {sum(o[k] for k in pick)}, {sum(e_own[k] for k in pick):.6f}, "
                         f"{sum(delta[k] for k in pick):.6f}")
            print(line)
    E_rot = sum(e_rot)
    print(f"rotations {R}: E_rot {E_rot:.6f}; evidence floor (events >= 100, E_rot >= 30): "
          f"{'met' if len(D) >= 100 and E_rot >= 30 else 'not met'}")
    if gate_only:
        return

    O, E_own, Delta = sum(o), sum(e_own), sum(delta)
    assert abs(Delta - (O - 2 * E_own + E_rot)) < 1e-9
    p_count = (1 + sum(c <= O for c in counts)) / (1 + R)
    by_clip, by_date = Counter(), Counter()
    for c, d, x in zip(clip, date, delta):
        by_clip[c] += x
        by_date[d] += x
    low, high = bootstrap(by_clip)
    print("== Primary reading: the own clock's share of the shortage against rotations")
    print(f"O {O}; E_rot {E_rot:.6f} (O/E_rot {O / E_rot:.6f}, rotation p {p_count:.4f}); "
          f"E_own {E_own:.6f} (O/E_own {O / E_own:.6f})")
    if E_rot > O:
        print(f"own-clock share {(E_rot - E_own) / (E_rot - O):.6f}; log scale "
              f"{math.log(E_own / E_rot) / math.log(O / E_rot) if O else float('nan'):.6f}")
    print(f"Delta {Delta:.6f}; clip bootstrap 95% interval {low:.6f} to {high:.6f}; by date "
          + ", ".join(f"{d} {v:.6f}" for d, v in sorted(by_date.items())))
    if not (O < E_rot and p_count <= 0.05):
        reading = "no 2018 shortage against rotations under this definition"
    elif low > 0 and all(v >= 0 for v in by_date.values()):
        reading = "mostly the own pause"
    elif high < 0 and all(v < 0 for v in by_date.values()):
        reading = "mostly not the own pause"
    else:
        reading = "share undetermined"
    print(f"READING: {reading}")

    print("== Residual verdict (T-465's gates, adapted)")
    beta = oc.fit(D, oc.FULL)
    gain, per = oc.heldout(D)
    se = jackknife(oc, ivs, clip_of, lambda iv: oc.design(iv, oc.risk_sets(iv), oth, own), oc.FULL)
    lo_hr, hi_hr = math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)
    per_date = {d: oc.fit([x for x in D if x[0] == d], oc.FULL)[0] for d in sorted(set(date))}
    dom = Counter(date).most_common(1)[0][0]
    beta_dom = oc.fit([x for x in D if x[0] != dom], oc.FULL)[0]
    p_lower = (1 + sum(b <= beta[0] for b in betas)) / (1 + R)
    p_upper = (1 + sum(b >= beta[0] for b in betas)) / (1 + R)
    print("full fit beta (cue, other activity, own activity) = " + ", ".join(f"{b:.6f}" for b in beta)
          + f"; HR cue {math.exp(beta[0]):.6f}; clip jackknife SE {se:.6f}, HR {lo_hr:.6f} to {hi_hr:.6f}")
    print("beta cue fitted on each date alone: " + ", ".join(f"{d} {b:.6f}" for d, b in per_date.items())
          + f"; without the dominant date {dom}: {beta_dom:.6f}")
    print(f"held-out gain {gain:.6f} nats/event; " + ", ".join(
        f"{d}: events {n}, gain {g:.6f}{'' if n >= 10 else ' (not scored)'}" for d, (n, g) in per.items()))
    print(f"rotations: median rotated beta {sorted(betas)[R // 2]:.6f}, p_lower {p_lower:.4f}, p_upper {p_upper:.4f}")
    print(f"VERDICT: {verdict(len(D), E_rot, beta[0], p_lower, p_upper, gain, per, beta_dom, per_date, lo_hr)}")

    print("-- reported, not decisive")
    lo_cue = oc.CUE // 8
    far = far_ends(oc, ctx, clip_of)
    idx = {t: oc.running_index([(r["start"], oc.reach(r)) for r in c["group"] if r["focal"] == 0])
           for t, c in ctx.items()}

    def cue(ends, t, lo):
        return 1 if oc.count_in(ends, t - oc.CUE, t - lo) else 0

    def base(tag, t):
        return oc.covariates(t, oth[tag], own[tag])[1:]

    def running(tag, t, e):
        return cue(oth[tag], t, 0), *base(tag, t), oc.running(idx[tag], t)

    def far_cue(tag, t, e):
        return cue(far[tag], t, 0), *base(tag, t)

    def all_three(tag, t, e):
        return cue(far[tag], t, lo_cue), *base(tag, t), oc.running(idx[tag], t)

    def diag(fn):
        return lambda iv: oc.diag_design(iv, oc.risk_sets(iv), fn)

    models = (
        ("cue window (0.25, 2]", lambda iv: oc.design(iv, oc.risk_sets(iv), oth, own, lo_cue=lo_cue), 3),
        ("running covariate", diag(running), 4),
        ("IPI-near other codas removed from the cue", diag(far_cue), 3),
        ("all three", diag(all_three), 4),
        ("same-cluster risk sets", lambda iv: oc.design(iv, oc.risk_sets(iv, local=True), oth, own), 3),
    )
    for name, build, p in models:
        report(oc, name, ivs, clip_of, build, tuple(range(p)))


def self_test(oc):
    oc.self_test()
    # A coda at the end of clip 2 and one at the start of clip 3 share no cluster and no 60 s window.
    a = make(oc, 1, "sw140a", 2, [Fraction(480), Fraction(4801, 10)], 1)
    b = make(oc, 2, "sw140a", 3, [Fraction(1, 10), Fraction(6, 10)], 0)
    assert len(oc.clusters([a, b])) == 2
    assert oc.count_in([a["end"]], b["start"] - oc.HORIZON, b["start"]) == 0
    # 17 decimals round to 12 and stay exact in T-465's units.
    c = make(oc, 3, "sw143a", 1, [round(Fraction(repr(0.12345678901234567)), 12), Fraction(1)], 1)
    assert c["start"] == int((Fraction("0.123456789012") + SHIFT) * oc.U)
    by_clip = Counter({CLIPS[0]: 1.0, CLIPS[5]: -2.0})
    assert bootstrap(by_clip) == bootstrap(by_clip)
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    args = parser.parse_args()
    oc = load_t465(args.data_dir / "t465")
    if args.test:
        return self_test(oc)
    run(oc, args.data_dir, args.gate)


if __name__ == "__main__":
    main()
