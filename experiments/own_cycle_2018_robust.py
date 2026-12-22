"""Usage: python3 -I experiments/own_cycle_2018_robust.py DATA_DIR [--gate | --test | --posthoc]

Do faint codas or the wearer's previous gap explain the 2018 own-cycle residual (T-888)?
See own-cycle-2018-robust-plan.md. DATA_DIR holds S04/*.xls and S04/*.flac, t465/own_cycle.py from
#465 at 82356744, and t738/own_cycle_2018.py from #738 at b9d73c0a with inputs.sha256 and
sensor-shape.sha256 beside it. Both code files are checked by SHA-256 and imported unchanged.
Requires NumPy, SciPy, soundfile and xlrd. Nothing is written. --posthoc (added after scoring, following
review, not in the plan) scores the primary dataset under each of the four strata, to attribute Arm B's shift.
"""

import argparse
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt

T738 = "75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c"
RATE = 60000
Q = RATE * 10 ** 12                # time unit 1/Q s: pick times and 12-decimal marks are both integers
BAND = (2000, 24000)
SPACING = 0.030                    # s between picks
WIDEN = Fraction(1, 20)            # s around each annotated row
GAP, SPAN, CLICKS = RATE, 3 * RATE, (3, 15)   # samples; clicks per group
LAG, TOL = Q, 2 * Q // 1000        # echo screen: lags up to 1 s, matches within 2 ms
REP = 12 * Q // 100                # repertoire tolerance max(r/4, 0.030 s), scaled by 4
EXPLAIN = 0.90


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load(data):
    path = data / "t738" / "own_cycle_2018.py"
    if sha256(path) != T738:
        raise SystemExit("SHA-256 mismatch for t738/own_cycle_2018.py")
    sys.path.insert(0, str(path.parent))
    import own_cycle_2018 as m
    return m, m.load_t465(data / "t465")


def q_times(oc, m, row, clip):
    """A row's click times in units of 1/Q s on its clip's own clock."""
    out = []
    for c in row["clicks"]:
        t = (Fraction(c, oc.U) - clip * m.SHIFT) * Q
        assert t.denominator == 1
        out.append(int(t))
    return out


def envelope(path):
    """|band-passed channel mean| as float32, and its running maximum over +-2 ms."""
    signal, rate = sf.read(path, always_2d=True)
    assert rate == RATE
    sos = butter(4, BAND, btype="bandpass", fs=rate, output="sos")
    env = np.abs(sosfiltfilt(sos, signal.mean(axis=1)).astype(np.float32))
    return env, maximum_filter1d(env, 2 * round(0.002 * rate) + 1)


def levels_at(mx, times):
    """Running maximum at the sample nearest each time (1/Q s)."""
    idx = (round(Fraction(t, 10 ** 12)) for t in times)
    return [float(mx[i]) for i in idx if 0 <= i < len(mx)]


def spans_of(times):
    """Each row widened by 50 ms, as inclusive sample-index bounds."""
    return sorted((math.ceil((Fraction(t[0], Q) - WIDEN) * RATE), math.floor((Fraction(t[-1], Q) + WIDEN) * RATE))
                  for t in times)


def unmarked(picks, spans):
    if not spans or not len(picks):
        return [int(p) for p in picks]
    lo, hi = np.array([s[0] for s in spans]), np.array([s[1] for s in spans])
    inside = ((picks[:, None] >= lo) & (picks[:, None] <= hi)).any(axis=1)
    return [int(p) for p in picks[~inside]]


def grouped(picks, spans):
    """Groups at gaps <= 1 s, split where a widened row lies wholly between two picks; 3-15 picks within 3 s."""
    los = [s[0] for s in spans]
    out, current = [], []
    for p in picks:
        if current and (p - current[-1] > GAP or any(
                hi < p for _, hi in spans[bisect_right(los, current[-1]):bisect_left(los, p)])):
            out.append(current)
            current = []
        current.append(p)
    if current:
        out.append(current)
    return [g for g in out if CLICKS[0] <= len(g) <= CLICKS[1] and g[-1] - g[0] <= SPAN]


def near(clicks, x):
    k = bisect_left(clicks, x - TOL)
    return k < len(clicks) and clicks[k] <= x + TOL


def echo(picks, rows):
    """Some row shifted by a lag in (0, 1] s puts at least 80% of the picks within 2 ms of its clicks."""
    need = -(-4 * len(picks) // 5)
    for clicks in rows:
        for p in picks:
            for c in clicks:
                lag = p - c
                if 0 < lag <= LAG and sum(near(clicks, x - lag) for x in picks) >= need:
                    return True
    return False


def coda_like(gaps, repertoire, skip=None):
    """Some annotated row with as many clicks has every interval within max(r/4, 0.030 s)."""
    return any(line != skip and all(4 * abs(g - r) <= max(r, REP) for g, r in zip(gaps, ref))
               for line, ref in repertoire.get(len(gaps) + 1, ()))


def intervals_of(times):
    return [b - a for a, b in zip(times, times[1:])]


def thresholds(clips):
    pool = {}
    for c in clips:
        for kind in "wo":
            pool.setdefault((c["tag"], kind), []).extend(c[kind])
    for c in clips:
        for kind, factor in (("w", 0.5), ("o", 1.0)):
            own = len(c[kind]) >= 20
            values = np.asarray(c[kind] if own else pool[c["tag"], kind], dtype=np.float64)
            c["T" + kind] = factor * float(np.percentile(values, 10))
            c["from" + kind] = "own" if own else "tag pool"


def faint_rows(oc, m, chosen, first):
    rows, clip_of = [], {}
    for k, g in enumerate(sorted(chosen, key=lambda g: (g["tag"], g["clip"], g["idx"][0]))):
        row = m.make(oc, first + k, g["tag"], g["clip"], [round(Fraction(i, RATE), 12) for i in g["idx"]], 0)
        rows.append(row)
        clip_of[row["line"]] = (g["tag"], g["clip"])
    return rows, clip_of


def dataset(m, oc, sample, extra, flagged, clip_of):
    ivs, why, ctx = oc.build(sample + extra, m.DATES, flagged, censor_flags=True)
    own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"] and r["line"] not in flagged)
           for t, c in ctx.items()}
    return dict(ivs=ivs, why=why, ctx=ctx, own=own, clip_of=clip_of, extra=extra,
                oth={t: oc.ends_index(c["group"]) for t, c in ctx.items()},
                shifts=oc.rotation_shifts(ctx, oc.ROTATIONS))


def previous_gaps(sample, clip_of):
    """Wearer row line -> gap from the end of the previous wearer row in the same clip."""
    by_clip, prev = {}, {}
    for r in sample:
        if r["focal"] == 1:
            by_clip.setdefault(clip_of[r["line"]], []).append(r)
    for wear in by_clip.values():
        wear.sort(key=lambda r: (r["start"], r["line"]))
        for p, w in zip(wear, wear[1:]):
            if p["complete"] and w["start"] > p["end"]:
                prev[w["line"]] = w["start"] - p["end"]
    return prev


def levels(ivs, prev):
    gaps = sorted(prev[v["line"]] for v in ivs if v["line"] in prev)
    c1, c2 = gaps[len(gaps) // 3], gaps[2 * len(gaps) // 3]
    return [3 if v["line"] not in prev else 0 if prev[v["line"]] <= c1 else 1 if prev[v["line"]] <= c2 else 2
            for v in ivs], (c1, c2)


def rotated(oc, d, ivs, rs, fit):
    """Per-event rotated cue counts, and the refitted cue coefficient per rotation."""
    total, betas = None, []
    for shift in d["shifts"]:
        Dr = oc.design(ivs, rs, {t: sorted(shift[t].values()) for t in d["ctx"]}, d["own"])
        z = [X[pos][0] for _, X, pos in Dr]
        total = z if total is None else [a + b for a, b in zip(total, z)]
        if fit:
            betas.append(oc.fit(Dr, oc.FULL)[0])
    return [x / len(d["shifts"]) for x in total], betas


def score(m, oc, name, d, ivs, local):
    rs = oc.risk_sets(ivs, local=local)
    D = oc.design(ivs, rs, d["oth"], d["own"])
    e_rot, betas = rotated(oc, d, ivs, rs, True)
    O, E_own, E_rot, R = oc.observed(D), oc.e_own(D), sum(e_rot), len(betas)
    beta = oc.fit(D, oc.FULL)
    se = m.jackknife(oc, ivs, d["clip_of"],
                     lambda iv: oc.design(iv, oc.risk_sets(iv, local=local), d["oth"], d["own"]), oc.FULL)
    hr, lo, hi = math.exp(beta[0]), math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)
    gain, per = oc.heldout(D)
    dates = [x[0] for x in D]
    per_date = {t: oc.fit([x for x in D if x[0] == t], oc.FULL)[0] for t in sorted(set(dates))}
    dom = Counter(dates).most_common(1)[0][0]
    beta_dom = oc.fit([x for x in D if x[0] != dom], oc.FULL)[0]
    p_lower = (1 + sum(b <= beta[0] for b in betas)) / (1 + R)
    p_upper = (1 + sum(b >= beta[0] for b in betas)) / (1 + R)
    verdict = m.verdict(len(D), E_rot, beta[0], p_lower, p_upper, gain, per, beta_dom, per_date, lo)
    reading = ("explains the residual" if hr >= EXPLAIN and p_lower > 0.05
               else "residual survives" if verdict.startswith("supported") else "weakened, unresolved")
    print(f"== {name}")
    print(f"intervals {len(ivs)}, events {len(D)} ({sum(len(X) > 1 for _, X, _ in D)} with a competitor, "
          f"{sum(len({x[0] for x in X}) > 1 for _, X, _ in D)} with a cue contrast)")
    print(f"O {O}; E_own {E_own:.6f} (O/E_own {O / E_own:.6f}); E_rot {E_rot:.6f} (O/E_rot {O / E_rot:.6f})")
    print("beta (cue, other activity, own activity) = " + ", ".join(f"{b:.6f}" for b in beta)
          + f"; HR {hr:.6f}; clip jackknife SE {se:.6f}, HR {lo:.6f} to {hi:.6f}")
    print("beta cue on each date alone: " + ", ".join(f"{t} {b:.6f}" for t, b in per_date.items())
          + f"; without the dominant date {dom}: {beta_dom:.6f}")
    print(f"held-out gain {gain:.6f} nats/event; " + ", ".join(
        f"{t}: events {n}, gain {g:.6f}{'' if n >= 10 else ' (not scored)'}" for t, (n, g) in per.items()))
    print(f"rotations {R}: median rotated beta {sorted(betas)[R // 2]:.6f}, p_lower {p_lower:.4f}, "
          f"p_upper {p_upper:.4f}")
    print(f"VERDICT: {verdict}; READING: {reading}")
    return dict(reading=reading, O=O, D=D, rs=rs)


def run(m, oc, data, gate_only, posthoc=False):
    rows, sample, clip_of = m.worksheets(oc, data / "S04")
    flagged = oc.flag_duplicates(rows, m.DATES)
    entries = Path(__file__).with_name("may-audio.sha256").read_text().split()
    audio = dict(zip(entries[1::2], entries[0::2]))
    clips, repertoire = [], {}
    for tag, number in m.CLIPS:
        crows = [r for r in sample if clip_of[r["line"]] == (tag, number)]
        times = [q_times(oc, m, r, number) for r in crows]
        clips.append(dict(tag=tag, clip=number, name=f"{tag}_Coda_{number}", rows=crows, q=times,
                          spans=spans_of(times)))
        for r, t in zip(crows, times):
            repertoire.setdefault(len(t), []).append((r["line"], intervals_of(t)))

    def signal(c):
        path = data / "S04" / f"{c['name']}.flac"
        if sha256(path) != audio[f"S04/{c['name']}.flac"]:
            raise SystemExit(f"SHA-256 mismatch for {path.name}")
        return envelope(path)

    for c in clips:                  # pass 1: annotated click levels, for the thresholds
        _, mx = signal(c)
        for kind, focal in (("w", 1), ("o", 0)):
            c[kind] = levels_at(mx, [t for r, ts in zip(c["rows"], c["q"]) if r["focal"] == focal for t in ts])
    thresholds(clips)
    found = []
    for c in clips:                  # pass 2: picks, groups and screens
        env, mx = signal(c)
        picks = find_peaks(env, height=c["To"], distance=round(SPACING * RATE))[0]
        free = unmarked(picks, c["spans"])
        c["counts"] = Counter(picks=len(picks), unmarked=len(free))
        for g in grouped(free, c["spans"]):
            item = dict(tag=c["tag"], clip=c["clip"], idx=g, level=float(np.median(mx[g].astype(np.float64))))
            item["faint"] = item["level"] < c["Tw"]
            tq = [i * 10 ** 12 for i in g]
            item["echo"] = item["faint"] and echo(tq, [t for t in c["q"] if t[0] < tq[-1] and t[-1] >= tq[0] - LAG])
            item["coda"] = item["faint"] and coda_like(intervals_of(tq), repertoire)
            found.append(item)
            c["counts"].update(groups=1, loud=not item["faint"], faint=item["faint"], echo=item["echo"],
                               coda=item["coda"], validated=item["faint"] and not item["echo"] and item["coda"])

    print("-- Arm A detection (thresholds from annotated clicks; nothing here uses wearer start times)")
    print("recording: T_w (source), T_f (source); picks, unmarked picks, groups, loud, faint, faint echoes, "
          "faint coda-like, validated")
    keys = ("picks", "unmarked", "groups", "loud", "faint", "echo", "coda", "validated")
    total = Counter()
    for c in clips:
        total.update(c["counts"])
        print(f"   {c['name']}: {c['Tw']:.6f} ({c['fromw']}), {c['To']:.6f} ({c['fromo']}); "
              + ", ".join(str(c["counts"][k]) for k in keys))
    print("   all: " + ", ".join(f"{k} {total[k]}" for k in keys))
    n = rep = ech = 0
    for c in clips:
        for r, t in zip(c["rows"], c["q"]):
            if r["focal"] == 0:
                n += 1
                rep += coda_like(intervals_of(t), repertoire, skip=r["line"])
                ech += echo(t, [u for r2, u in zip(c["rows"], c["q"])
                                if r2["line"] != r["line"] and u[0] < t[-1] and u[-1] >= t[0] - LAG])
    print(f"annotated other-voice rows: {n}; coda-like against another annotated row {rep}; "
          f"echo of another annotated row in the same clip {ech}")

    validated = [g for g in found if g["faint"] and not g["echo"] and g["coda"]]
    every = [g for g in found if g["faint"]]
    first = len(rows) + 1
    base = dataset(m, oc, sample, [], flagged, clip_of)
    va, va_clip = faint_rows(oc, m, validated, first)
    arm_a = dataset(m, oc, sample, va, flagged, {**clip_of, **va_clip})
    wo, wo_clip = faint_rows(oc, m, every, first)
    worst = dataset(m, oc, sample, wo, flagged, {**clip_of, **wo_clip})
    print("-- datasets: added rows; candidate wearer rows by reason; intervals, events, clusters, E_rot")
    for name, d in (("primary", base), ("Arm A, validated faint codas", arm_a),
                    ("Arm A worst case, every faint group", worst)):
        rs = oc.risk_sets(d["ivs"])
        E_rot = sum(rotated(oc, d, d["ivs"], rs, False)[0])
        print(f"   {name}: added {len(d['extra'])}; " + ", ".join(f"{k} {d['why'][k]}" for k in oc.REASONS)
              + f"; intervals {len(d['ivs'])}, events {len(rs)}, clusters "
              f"{sum(len(c['clusters']) for c in d['ctx'].values())}, E_rot {E_rot:.6f}; evidence floor "
              f"{'met' if len(rs) >= 100 and E_rot >= 30 else 'not met'}")
    prev = previous_gaps(sample, clip_of)
    strata = {}
    print("-- previous-gap levels: cuts (s); intervals and events per level 0, 1, 2, 3 (3 = no previous gap)")
    for name, d in (("primary", base), ("Arm A", arm_a)):
        lv, cuts = levels(d["ivs"], prev)
        strata[name] = lv
        print(f"   {name}: cuts {float(Fraction(cuts[0], oc.U)):.6f}, {float(Fraction(cuts[1], oc.U)):.6f}; "
              + ", ".join(f"{k}: {lv.count(k)}/{sum(1 for v, x in zip(d['ivs'], lv) if x == k and v['event'])}"
                          for k in range(4)))
    if gate_only:
        return
    if posthoc:
        print("== POST HOC (added after scoring, following review; not in the plan): primary dataset, four strata")
        lv = strata["primary"]
        score(m, oc, "strata tag (the primary)", base, base["ivs"], False)
        score(m, oc, "strata tag x previous-gap level", base, [dict(v, cl=x) for v, x in zip(base["ivs"], lv)], True)
        score(m, oc, "strata tag x activity cluster", base, base["ivs"], True)
        score(m, oc, "strata tag x activity cluster x previous-gap level (Arm B)", base,
              [dict(v, cl=(v["cl"], x)) for v, x in zip(base["ivs"], lv)], True)
        return

    print("== validated faint codas: recording, first pick (s), clicks, span (s), level / T_w")
    for g in sorted(validated, key=lambda g: (g["tag"], g["clip"], g["idx"][0])):
        c = next(c for c in clips if (c["tag"], c["clip"]) == (g["tag"], g["clip"]))
        print(f"   {c['name']} {g['idx'][0] / RATE:.3f} {len(g['idx'])} {(g['idx'][-1] - g['idx'][0]) / RATE:.3f} "
              f"{g['level'] / c['Tw']:.3f}")
    primary = score(m, oc, "Primary (T-738, reproduced)", base, base["ivs"], False)
    a = score(m, oc, "Arm A: validated faint codas added as other-voice codas", arm_a, arm_a["ivs"], False)
    starts = {}
    for r in sample:
        if r["focal"] == 1:
            starts.setdefault(r["tag"], []).append(r["start"])
    events = {}
    for v in arm_a["ivs"]:
        if v["event"]:
            events.setdefault(v["tag"], []).append(v["E"] + v["L"])

    def cues(row, pool):
        return any(row["end"] <= t < row["end"] + oc.CUE for t in pool.get(row["tag"], ()))

    print(f"validated faint codas {len(va)}: ending within 2 s before an annotated wearer start "
          f"{sum(cues(r, starts) for r in va)}, before a retained event start {sum(cues(r, events) for r in va)}; "
          f"O {a['O']} against {primary['O']} in the primary")
    score(m, oc, "Arm A worst case: every faint group added (reported only)", worst, worst["ivs"], False)
    b = score(m, oc, "Arm B: strata tag x activity cluster x previous-gap level", base,
              [dict(v, cl=(v["cl"], x)) for v, x in zip(base["ivs"], strata["primary"])], True)
    score(m, oc, "Arm B secondary: strata tag x previous-gap level (reported)", base,
          [dict(v, cl=x) for v, x in zip(base["ivs"], strata["primary"])], True)
    ab = score(m, oc, "Arms A and B: validated faint codas, strata tag x cluster x level", arm_a,
               [dict(v, cl=(v["cl"], x)) for v, x in zip(arm_a["ivs"], strata["Arm A"])], True)
    print("== Decision")
    print(f"A: {a['reading']}; B: {b['reading']}; A + B: {ab['reading']}")
    if all(x["reading"] == "residual survives" for x in (a, b, ab)):
        overall = "the 2018 residual survives both explanations"
    elif "explains the residual" in (a["reading"], b["reading"]):
        overall = "explained"
    else:
        overall = "unresolved"
    print(f"OVERALL: {overall}")


def self_test():
    def s(x):
        return int(Fraction(x) * Q)

    row = [s(v) for v in ("0", "0.2", "0.45", "0.6", "0.9")]
    copy = [t + s("0.3") for t in row]
    assert echo(copy[:2] + copy[3:], [row])                     # shifted copy, one pick missing
    assert echo([t + s("0.0015") for t in copy[:4]], [row])     # 1.5 ms off still matches
    assert not echo([s(v) for v in ("1.0", "1.13", "1.61", "1.70")], [row])
    rep = {4: [(1, [s("0.2"), s("0.25"), s("0.15")])]}
    assert coda_like([s("0.22"), s("0.27"), s("0.16")], rep)
    assert coda_like([s("0.25"), s("0.25"), s("0.15")], rep)    # exactly r/4 off is inside
    assert not coda_like([s("0.2"), s("0.25"), s("0.25")], rep)
    assert not coda_like([s("0.22"), s("0.27"), s("0.16")], rep, skip=1)
    lv, cuts = levels([dict(line=k) for k in range(1, 8)], {1: 3, 2: 1, 3: 2, 4: 5, 5: 4, 6: 6})
    assert cuts == (3, 5) and lv == [0, 0, 0, 1, 1, 2, 3]
    picks = np.array([0, 1000, 2000, 5000, 6000, 7000, 30000])
    spans = [(3000, 4000), (29000, 31000)]
    assert unmarked(picks, spans) == [0, 1000, 2000, 5000, 6000, 7000]
    assert grouped([0, 1000, 2000, 5000, 6000, 7000], spans) == [[0, 1000, 2000], [5000, 6000, 7000]]
    assert grouped([0, 1000, 2000, 5000, 6000, 7000], []) == [[0, 1000, 2000, 5000, 6000, 7000]]
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_dir", type=Path, nargs="?")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    mode.add_argument("--posthoc", action="store_true")
    args = parser.parse_args()
    if args.test:
        return self_test()
    m, oc = load(args.data_dir)
    run(m, oc, args.data_dir, args.gate, args.posthoc)


if __name__ == "__main__":
    main()
