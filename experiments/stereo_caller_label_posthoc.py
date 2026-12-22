"""POST HOC checks for experiments/stereo-caller-label-plan.md, written after scoring.

They port two review passes (method and physics) so that every number the result page adds
after review comes from a committed command. None of them changes the frozen rule, the frozen
numbers or a verdict; the scorer's own output is unchanged.

  --same-source  Do key pairs overlap in time? Near-coincident key pairs. Label-free control
                 within one coda, consecutive codas of one annotated source, and a +-10 ms
                 collision screen.
  --validation   How much of the overlapping-train calibration is key pairs; the 4 us cut;
                 key against control class shares; how often a shuffled label passes the frozen
                 rule; M1's lag grid; M1 against M2 on the same clicks; a within-coda dispersion
                 gate; the span of coda delays.
  --onset        The click that times each key event: does it carry the partner row's direction?
  --estimators   An independent per-click measurement (own click locator, band-limited GCC-PHAT
                 and four variants, audio pulse interval and level). Pairs of clearly different
                 size, label-free one-source drift, frequency dependence of the delay, and key
                 pairs that are two sources under all six estimators (M1 and five variants).

usage: python3 -I experiments/stereo_caller_label_posthoc.py "$D" --same-source
       (or --validation, --onset, --estimators); $D as for stereo_caller_label.py.
All runs are deterministic (fixed seeds, sorted iteration).
"""
import argparse
import importlib.util
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True  # loading the scorer below leaves no __pycache__ in the clone
_spec = importlib.util.spec_from_file_location("stereo_caller_label", Path(__file__).with_name("stereo_caller_label.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
FS = S.FS
EFFECTS = ("J737", "J548")


# ---------------------------------------------------------------- shared

def setup(D):
    """Rows, clusters and the scorer's own M1 measurement (coda delays as scored)."""
    codas = S.load_rows(Path(D) / S.S19A_NAME)
    win = S.clusters(codas)
    stats = {k: 0 for k in ("clicks", "edge", "collision", "clipped", "weak", "low_corr", "accepted")}
    clickd = {}
    S.measure(codas, Path(D) / "S07", stats, clickd)
    print("M1 (scorer):", stats)
    return codas, win, clickd


def m2_delay(y, p):
    """M2 of the check script on the same filtered window: resample x8, time-domain lags,
    parabolic vertex. None if its own peak is at the edge or its correlation is below 0.7."""
    from scipy.signal import resample_poly
    up = 8
    a = resample_poly(y[p - 120:p + 120, 0], up, 1)
    b = resample_poly(y[p - 120:p + 120, 1], up, 1)
    mid, half = len(a) // 2, 60 * up
    u = a[mid - half:mid + half]
    K = int(40e-6 * FS * up) + 1
    cc = np.array([u @ b[mid - half + j:mid + half + j] for j in range(-K, K + 1)])
    j = int(np.argmax(cc))
    if j in (0, len(cc) - 1):
        return None
    v = b[mid - half + j - K:mid + half + j - K]
    if cc[j] / np.sqrt((u @ u) * (v @ v)) < 0.7:
        return None
    y0, y1, y2 = cc[j - 1:j + 2]
    return float((j - K + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)) / (FS * up) * 1e6)


def accepted_clicks(codas, D, clickd, m2=False):
    """The scorer's click location and acceptance, keeping each accepted click's annotated time
    (and its M2 delay if asked). Asserted identical to the scorer's accepted M1 delays."""
    import soundfile as sf
    from scipy.signal import butter, sosfiltfilt
    sos = butter(4, [2000, 45000], fs=FS, btype="bandpass", output="sos")
    alltimes = np.concatenate([c["t"] for c in codas])
    owner = np.concatenate([[c["line"]] * len(c["t"]) for c in codas])
    o = np.argsort(alltimes, kind="stable")
    alltimes, owner = alltimes[o], owner[o]
    acc = {}
    for clip, c in S.join_clips(codas):
        x, _ = sf.read(str(Path(D) / "S07" / f"{clip}.wav"), always_2d=True)
        y = sosfiltfilt(sos, x, axis=0)
        floor = np.median(np.abs(y), axis=0)
        out = []
        for tc in c["t"]:
            k = int(round((tc - c["start"] + 0.5) * FS))
            if k - 240 < 1200 or k + 241 > len(y) - 1200:
                continue
            i0, i1 = np.searchsorted(alltimes, [tc - 0.003, tc + 0.003])
            if any(owner[i] != c["line"] for i in range(i0, i1)):
                continue
            p = k - 240 + int(np.argmax(np.abs(y[k - 240:k + 241, 0]) + np.abs(y[k - 240:k + 241, 1])))
            if np.abs(x[p - 60:p + 61]).max() >= 0.999:
                continue
            if not (np.abs(y[p - 3:p + 4]).max(axis=0) > 10 * floor).all():
                continue
            d, ncc, edge = S.delay_m1(y[p - 60:p + 60])
            if edge or ncc < S.NCC_MIN:
                continue
            out.append((float(tc), d, m2_delay(y, p) if m2 else None))
        acc[c["line"]] = out
        assert [a[1] for a in out] == clickd[c["line"]], c["line"]
    return acc


def key_pairs(codas, effect):
    return [(b, c) for b, c, _ in S.key_pairs(codas, effect)]


def dd(a, b):
    if a["delay"] is None or b["delay"] is None:
        return None
    return abs(a["delay"] - b["delay"])


def cls(x, two=S.TWO, same=S.SAME):
    if x is None:
        return "unmeasured"
    return "two" if x > two else ("same" if x <= same else "unresolved")


def overlap(a, b):
    """Two rows overlap in time if each starts before the other's last annotated click."""
    return a["start"] <= b["reach"] and b["start"] <= a["reach"]


def pct(a, q):
    return np.round(np.percentile(a, q), 2).tolist()


def score_cond(codas, win, effect, cond, draws=999):
    """The scorer's score() with any pair condition cond(cue, target) in place of 'two'."""
    tg, cues = S.targets(codas, effect)
    St = np.array([b["start"] for b in tg])
    on = [c["start"] for c in cues]
    Mt = S.cond_matrix(tg, cues, None)
    Ms = S.cond_matrix(tg, cues, cond)
    O_t, O_s = S.count(St, Mt, on), S.count(St, Ms, on)
    rt = S.rotations(St, Mt, cues, win, draws, np.random.default_rng(S.SEED))
    rs = S.rotations(St, Ms, cues, win, draws, np.random.default_rng(S.SEED))
    E_t, E_s = rt.mean(), rs.mean()
    R_t, R_s = O_t / E_t, O_s / E_s
    return dict(targets=len(tg), O_t=O_t, E_t=E_t, R_t=R_t, p_t=(1 + (rt >= O_t).sum()) / (draws + 1),
                O_s=O_s, E_s=E_s, R_s=R_s, p_s=(1 + (rs >= O_s).sum()) / (draws + 1),
                rho=(R_s - 1) / (R_t - 1))


# ---------------------------------------------------------------- --same-source

def same_source(D):
    codas, win, clickd = setup(D)
    acc = accepted_clicks(codas, D, clickd)
    st = [c for c in codas if c["line"] in S.STEREO_LINES]

    print("\n## 1. Key pairs: does the cue row still run when the target starts?")
    for eff in EFFECTS:
        kp = key_pairs(codas, eff)
        ov = [(b, c) for b, c in kp if c["reach"] >= b["start"]]
        nov = [(b, c) for b, c in kp if c["reach"] < b["start"]]
        print(f"{eff}: key pairs {len(kp)}; overlapping {len(ov)}; not overlapping {len(nov)}")
        print(f"  overlapping classes {dict(Counter(cls(dd(b, c)) for b, c in ov))}")
        for b, c in nov:
            x = dd(b, c)
            print(f"  not overlapping: {c['line']}->{b['line']} {b['rec']} onset lag {b['start'] - c['start']:.3f} s, "
                  f"gap {b['start'] - c['reach']:.3f} s, |d| {'nan' if x is None else f'{x:.2f}'} {cls(x)}")
        conf, notc = [], []
        for b, c in ov:
            if dd(b, c) is None:
                continue
            ct = [t for t, d, _ in acc[c["line"]] if abs(d - c["delay"]) <= 4]
            bt = [t for t, d, _ in acc[b["line"]] if abs(d - b["delay"]) <= 4]
            (conf if ct and bt and max(ct) >= min(bt) else notc).append(f"{c['line']}->{b['line']}")
        print(f"  overlapping and measured {len(conf) + len(notc)}: overlap carried by clicks within 4 us of each "
              f"row's own median in {len(conf)}; not: {notc}")
        near = [(b, c) for b, c in kp if b["start"] - c["start"] < 0.2]
        print(f"  near-coincident (target starts < 0.2 s after the cue): {len(near)}; overlapping "
              f"{sum(c['reach'] >= b['start'] for b, c in near)}; classes {dict(Counter(cls(dd(b, c)) for b, c in near))}")

    print("\n## 2. Within one coda (label-free): time-separated halves of its accepted clicks (>= 6)")
    halves, f3l3 = [], []
    for c in st:
        a = acc[c["line"]]
        if len(a) < 6:
            continue
        h = len(a) // 2
        sep = np.median([x[0] for x in a[h:]]) - np.median([x[0] for x in a[:h]])
        halves.append((sep, abs(np.median([x[1] for x in a[h:]]) - np.median([x[1] for x in a[:h]])), c["role"]))
        f3l3.append((a[-1][0] - a[0][0], abs(np.median([x[1] for x in a[-3:]]) - np.median([x[1] for x in a[:3]]))))
    h = np.array([x[:2] for x in halves])
    f = np.array(f3l3)
    print(f"codas {len(h)} ({dict(Counter(x[2] for x in halves))}); first vs second half: separation median "
          f"{np.median(h[:, 0]):.2f} s (max {h[:, 0].max():.2f}); |d| median {np.median(h[:, 1]):.2f}, 95% "
          f"{np.percentile(h[:, 1], 95):.2f}, max {h[:, 1].max():.2f} us; > 2 us {int((h[:, 1] > 2).sum())}, "
          f"> 4 us {int((h[:, 1] > 4).sum())}")
    print(f"first 3 vs last 3 clicks: span median {np.median(f[:, 0]):.2f} s; |d| median {np.median(f[:, 1]):.2f}, "
          f"95% {np.percentile(f[:, 1], 95):.2f}, max {f[:, 1].max():.2f} us; > 4 us {int((f[:, 1] > 4).sum())}/{len(f)}")

    print("\n## 3. Consecutive codas of one annotated source (not overlapping, both measured), by gap end->start")
    print("   (annotation mixing only adds true two-source pairs, so these rates bound the one-whale rate from above)")
    bins = [(0, 1), (1, 2), (2, 5), (5, 10), (10, 60)]
    for grp in ("wearer (Focal 1, per REC)", "other voice (Focal 0, same REC and Whale)"):
        seqs = defaultdict(list)
        for c in st:
            if c["delay"] is None:
                continue
            if grp.startswith("wearer") and c["role"] == "W":
                seqs[c["rec"]].append(c)
            elif grp.startswith("other") and c["role"] == "O":
                seqs[(c["rec"], c["whale"])].append(c)
        pairs = []
        for k in sorted(seqs):
            s = sorted(seqs[k], key=lambda c: (c["start"], c["line"]))
            for a, b in zip(s, s[1:]):
                if a["reach"] < b["start"]:
                    pairs.append((b["start"] - a["reach"], abs(a["delay"] - b["delay"]), a["line"], b["line"]))
        print(f"{grp}: pairs {len(pairs)}")
        for lo, hi in bins:
            sel = [p for p in pairs if lo <= p[0] < hi]
            x = np.array([p[1] for p in sel])
            big = [f"{p[2]}->{p[3]} {p[1]:.1f}" for p in sel if p[1] > 4]
            print(f"  gap {lo}-{hi} s: n {len(sel)}; > 2 us {int((x > 2).sum())}; > 4 us {int((x > 4).sum())}"
                  + (f"; {big}" if big else ""))

    print("\n## 4. Collision screen widened from +-3 ms to +-10 ms (covers the wearer's later pulses)")
    alltimes = np.concatenate([c["t"] for c in codas])
    owner = np.concatenate([[c["line"]] * len(c["t"]) for c in codas])
    o = np.argsort(alltimes, kind="stable")
    alltimes, owner = alltimes[o], owner[o]
    saved = {c["line"]: c["delay"] for c in codas}
    for w in (0.003, 0.010):
        for c in st:
            keep = []
            for t, d, _ in acc[c["line"]]:
                i0, i1 = np.searchsorted(alltimes, [t - w, t + w])
                if not any(owner[i] != c["line"] for i in range(i0, i1)):
                    keep.append(d)
            c["delay"] = float(np.median(keep)) if len(keep) >= S.MIN_CLICKS else None
        for eff in EFFECTS:
            k = Counter(cls(dd(b, c)) for b, c in key_pairs(codas, eff))
            print(f"screen +-{w * 1000:.0f} ms {eff}: measured codas {sum(c['delay'] is not None for c in st)}; "
                  f"key classes two {k['two']} / same {k['same']} / unresolved {k['unresolved']} / unmeasured {k['unmeasured']}")
    for c in codas:
        c["delay"] = saved[c["line"]]

    print("\n## 5. Wearer-labelled (Focal 1) coda delays by REC: n, median, range (us)")
    wl = []
    for rec in sorted(set(c["rec"] for c in st)):
        w = [c["delay"] for c in st if c["rec"] == rec and c["role"] == "W" and c["delay"] is not None]
        if w:
            wl += w
            print(f"  {rec}: n {len(w)}, median {np.median(w):+.2f}, {min(w):+.2f} to {max(w):+.2f}")
    print(f"  all: n {len(wl)}, {min(wl):+.2f} to {max(wl):+.2f}")


# ---------------------------------------------------------------- --validation

def validation(D):
    from scipy.stats import fisher_exact
    codas, win, clickd = setup(D)
    acc = accepted_clicks(codas, D, clickd, m2=True)
    st = [c for c in codas if c["line"] in S.STEREO_LINES]
    meas = [c for c in st if c["delay"] is not None]
    keyset = {eff: {frozenset((b["line"], c["line"])) for b, c in key_pairs(codas, eff)} for eff in EFFECTS}
    allkey = keyset["J737"] | keyset["J548"]

    print("\n## 1. Overlapping trains (the label's calibration set, as in --feasibility) against key pairs")
    val, dup = {}, set()
    for i, a in enumerate(meas):
        for b in meas[i + 1:]:
            if a["rec"] != b["rec"] or not overlap(a, b):
                continue
            k = frozenset((a["line"], b["line"]))
            if S.shared_clicks(a, b) >= 2:
                dup.add(k)
            else:
                val[k] = abs(a["delay"] - b["delay"])
    for eff in EFFECTS:
        print(f"{eff}: key pairs {len(keyset[eff])}; in the calibration set {len(keyset[eff] & set(val))}; "
              f"among the excluded double annotations {len(keyset[eff] & dup)}")
    x = np.array(list(val.values()))
    print(f"calibration pairs {len(val)} (+{len(dup)} double annotations); key pairs of either effect "
          f"{len(set(val) & allkey)}/{len(val)}; |d| > 4 us {int((x > 4).sum())}/{len(x)}; <= 4 us:")
    for k, v in sorted(val.items(), key=lambda kv: sorted(kv[0])):
        if v <= 4:
            print(f"  {'/'.join(map(str, sorted(k)))} |d| {v:.2f} key pair {'yes' if k in allkey else 'no'}")
    nk = np.array([v for k, v in val.items() if k not in allkey])
    print(f"calibration pairs that are not key pairs: {len(nk)}; |d| > 4 us {int((nk > 4).sum())}")

    print("\n## 2. Key against control pairs (classified only), Fisher two-sided")
    for eff in EFFECTS:
        k = Counter(cls(dd(b, c)) for b, c in key_pairs(codas, eff))
        cp = S.control_pairs(codas, eff)
        q = Counter(x[2] for x in cp)
        kn, qn = len(keyset[eff]) - k["unmeasured"], len(cp) - q["unmeasured"]
        p2 = fisher_exact([[k["two"], kn - k["two"]], [q["two"], qn - q["two"]]])[1]
        p1 = fisher_exact([[k["same"], kn - k["same"]], [q["same"], qn - q["same"]]])[1]
        print(f"{eff}: two {k['two']}/{kn} vs {q['two']}/{qn} (p {p2:.3f}); same {k['same']}/{kn} vs "
              f"{q['same']}/{qn} (p {p1:.3f}); control pairs overlapping in time "
              f"{sum(c['reach'] >= b['start'] for b, c, _ in cp)}/{len(cp)}")
    for eff in ("J737",):
        n_one = sum(cls(dd(b, c)) != "two" for b, c in key_pairs(codas, eff))
        s = S.score(codas, win, eff, 999)
        print(f"{eff} bound: key events not two sources (same, unresolved or unmeasured) {n_one} of "
              f"{len(keyset[eff])}; table excess O - E = {s['O_t'] - s['E_t']:.1f}; two-source share of key "
              f"targets {s['O_s'] / s['O_t']:.3f} vs E_s/E_t {s['E_s'] / s['E_t']:.3f}")

    print("\n## 3. A shuffled label against the frozen rule (the scorer's delay shuffle, 199 x 199 draws, J737)")
    obs = S.score(codas, win, "J737", 199)
    rng = np.random.default_rng(S.SEED + 1)
    saved = {c["line"]: c["delay"] for c in codas}
    Rs, rhos, ps, surv = [], [], [], 0
    ncl = len(keyset["J737"]) - sum(cls(dd(b, c)) == "unmeasured" for b, c in key_pairs(codas, "J737"))
    for _ in range(199):
        for rec in sorted(set(c["rec"] for c in st)):
            m = [c for c in st if c["rec"] == rec and saved[c["line"]] is not None]
            perm = rng.permutation([saved[c["line"]] for c in m])
            for c, d in zip(m, perm):
                c["delay"] = float(d)
        s = S.score(codas, win, "J737", 199)
        Rs.append(s["R_s"])
        rhos.append(s["rho"])
        ps.append(s["p_s"])
        surv += S.verdict(ncl, s) == "survives"
    for c in codas:
        c["delay"] = saved[c["line"]]
    Rs = np.array(Rs)
    print(f"observed (199 draws): R_s {obs['R_s']:.3f}, rho {obs['rho']:.3f}; shuffled: R_s median {np.median(Rs):.3f}, "
          f"observed above {100 * (Rs < obs['R_s']).mean():.1f}% of shuffles; rho median {np.median(rhos):.3f}; "
          f"p_s <= 0.05 in {int((np.array(ps) <= 0.05).sum())}/199; frozen rule 'survives' in {surv}/199 shuffles")

    print("\n## 4. M1 lag grid and M1 against M2 on the same accepted clicks")
    step = 1e6 / (FS * 32)
    d1 = np.concatenate([[a[1] for a in acc[c["line"]]] for c in st])
    print(f"M1 click delays on the 1/32-sample grid ({step:.4f} us): {int((np.abs(d1 / step - np.round(d1 / step)) < 1e-6).sum())}/{len(d1)}")
    m2c, diff, succ = {}, [], []
    for c in st:
        v = [(a[1], a[2]) for a in acc[c["line"]] if a[2] is not None]
        if len(v) >= S.MIN_CLICKS and c["delay"] is not None:
            m2c[c["line"]] = float(np.median([x[1] for x in v]))
            diff.append(abs(c["delay"] - m2c[c["line"]]))
            succ += list(np.diff([x[1] for x in v]))
    diff, succ = np.array(diff), np.array(succ)
    sd2 = 1.4826 * np.median(np.abs(succ - np.median(succ))) / np.sqrt(2)
    print(f"M2 on M1-accepted clicks: codas {len(diff)}; |coda M1 - coda M2| median {np.median(diff):.2f}, 90% "
          f"{np.percentile(diff, 90):.2f}, 95% {np.percentile(diff, 95):.2f}, max {diff.max():.2f} us; "
          f"M2 per-click robust SD {sd2:.2f} us")
    for eff in EFFECTS:
        ch = []
        for b, c in key_pairs(codas, eff):
            if dd(b, c) is None or b["line"] not in m2c or c["line"] not in m2c:
                continue
            x2 = abs(m2c[b["line"]] - m2c[c["line"]])
            ch.append((abs(x2 - dd(b, c)), c["line"], b["line"], dd(b, c), x2))
        ch.sort(reverse=True)
        print(f"{eff} key pairs: largest |d| change M1 -> M2: "
              + "; ".join(f"{c}->{b} {x1:.2f} -> {x2:.2f}" for _, c, b, x1, x2 in ch[:3])
              + f"; class changes {sum(cls(x1) != cls(x2) for _, _, _, x1, x2 in ch)}")

    print("\n## 5. Within-coda dispersion: codas whose M1 click delays have MAD > 2 us")
    mad = {c["line"]: float(np.median(np.abs(np.array(clickd[c["line"]]) - c["delay"]))) for c in meas}
    wide = sorted(ln for ln, v in mad.items() if v > 2)
    print(f"{len(wide)} of {len(meas)} measured codas: {wide}")
    for eff in EFFECTS:
        hit = [f"{c['line']}->{b['line']} {cls(dd(b, c))}" for b, c in key_pairs(codas, eff)
               if b["line"] in wide or c["line"] in wide]
        print(f"  {eff} key pairs involving one: {hit}")
    for ln in wide:
        print(f"  line {ln} click delays: {[round(d, 1) for d in clickd[ln]]}")
    for c in codas:
        if c["line"] in wide:
            c["delay"] = None
    for eff in EFFECTS:
        k = Counter(cls(dd(b, c)) for b, c in key_pairs(codas, eff))
        s = S.score(codas, win, eff, 999)
        print(f"  {eff} with those codas unmeasured: key {dict(k)}; {S.fmt(s)}")
    for c in codas:
        c["delay"] = saved[c["line"]]

    print("\n## 6. Span of coda delays (M1 coda medians) and the implied hydrophone spacing")
    for nmin in (3, 5):
        sel = sorted((c["delay"], len(clickd[c["line"]]), c["line"]) for c in meas if len(clickd[c["line"]]) >= nmin)
        lo, hi = sel[0], sel[-1]
        span = hi[0] - lo[0]
        print(f"codas with >= {nmin} accepted clicks ({len(sel)}): min {lo[0]:.2f} (line {lo[2]}, {lo[1]} clicks), "
              f"max {hi[0]:.2f} (line {hi[2]}, {hi[1]} clicks), span {span:.2f} us; spacing >= "
              f"{span * 1e-6 * 1480 / 2 * 100:.2f} cm (c 1480 m/s) to {span * 1e-6 * 1540 / 2 * 100:.2f} cm (1540)")
    cd = np.array([c["delay"] for c in meas])
    print(f"all measured codas: 1/99% {pct(cd, [1, 99])} us")


# ---------------------------------------------------------------- --onset

def onset(D):
    codas, win, clickd = setup(D)
    acc = accepted_clicks(codas, D, clickd)
    print("\n## The first annotated click of each row of a key pair: own direction or the partner's?")
    print("   (closer to the partner row's median than to its own, and > 2 us from its own)")
    for eff in EFFECTS:
        n, notacc, partner = 0, [], []
        for b, c in key_pairs(codas, eff):
            for role, x, y in (("cue", c, b), ("target", b, c)):
                if x["line"] not in acc:
                    continue
                n += 1
                a = acc[x["line"]]
                if not a or abs(a[0][0] - x["start"]) > 1e-9:
                    notacc.append(f"{c['line']}->{b['line']} {role}")
                    continue
                if x["delay"] is None or y["delay"] is None:
                    continue
                d0 = a[0][1]
                if abs(d0 - y["delay"]) < abs(d0 - x["delay"]) and abs(d0 - x["delay"]) > 2:
                    prev = y["t"][y["t"] <= x["start"]]
                    lag = f"{(x['start'] - prev.max()) * 1e3:.2f} ms after a partner click" if len(prev) else "before the partner row"
                    partner.append(f"{c['line']}->{b['line']} {role}: first click {d0:+.1f} us, own row {x['delay']:+.1f}, "
                                   f"partner {y['delay']:+.1f}; {lag}; onset lag {b['start'] - c['start']:.3f} s")
        print(f"{eff}: first clicks checked {n}; not accepted {notacc}")
        for s in partner:
            print("  " + s)
        if not partner:
            print("  none")

    print("\n## Any accepted click of a key-pair row within 2 us of the partner's median and > 4 us from its own")
    for eff in EFFECTS:
        for b, c in key_pairs(codas, eff):
            if dd(b, c) is None:
                continue
            for x, y in ((c, b), (b, c)):
                for t, d, _ in acc[x["line"]]:
                    if abs(d - y["delay"]) <= 2 and abs(d - x["delay"]) > 4:
                        prev = y["t"][y["t"] <= t]
                        lag = f"{(t - prev.max()) * 1e3:+.2f} ms after a partner click" if len(prev) else "before the partner row"
                        print(f"  {eff} {c['line']}->{b['line']}: click of {x['line']} at {d:+.1f} us (row {x['delay']:+.1f}, "
                              f"partner {y['delay']:+.1f}); {lag}")
    keyl = {x["line"] for eff in EFFECTS for b, c in key_pairs(codas, eff) for x in (b, c)}
    st = [c for c in codas if c["line"] in S.STEREO_LINES and c["delay"] is not None]
    for name, grp in (("key-pair codas", [c for c in st if c["line"] in keyl]),
                      ("codas overlapping no other measured coda", [c for c in st if c["line"] not in keyl and not any(
                          o is not c and o["rec"] == c["rec"] and overlap(o, c) for o in st)])):
        n = sum(len(clickd[c["line"]]) for c in grp)
        out = sum(abs(d - c["delay"]) > 4 for c in grp for d in clickd[c["line"]])
        print(f"{name}: {len(grp)} codas, {n} clicks, {out} more than 4 us from their coda median ({out / n:.3f})")


# ---------------------------------------------------------------- --estimators

NF = 1024
FREQ = np.fft.rfftfreq(NF, 1 / FS)
COARSE = np.arange(-60.0, 60.0001, 0.25)
_cache = {}


def _band(f_lo, f_hi):
    k = (f_lo, f_hi)
    if k not in _cache:
        band = (FREQ >= f_lo) & (FREQ <= f_hi)
        fb = FREQ[band]
        tap = np.sin(np.pi * (fb - f_lo) / (f_hi - f_lo)) ** 2
        _cache[k] = (band, fb, tap, np.exp(2j * np.pi * np.outer(COARSE * 1e-6, fb)))
    return _cache[k]


def gcc(x1, x2, f_lo=3000.0, f_hi=24000.0, weight="phat", center=None, rng=8.0):
    """Band-limited GCC (PHAT or plain) evaluated directly on lag grids: 0.25 us over +-60 us, then
    0.005 us within +-0.5 us of the coarse maximum (exact band-limited interpolation, no padding).
    With center, the search is limited to +-rng us around it."""
    n = len(x1)
    w = np.hanning(n + 2)[1:-1]
    X1 = np.fft.rfft((x1 - x1.mean()) * w, NF)
    X2 = np.fft.rfft((x2 - x2.mean()) * w, NF)
    band, fb, tap, E = _band(f_lo, f_hi)
    G = (np.conj(X1) * X2)[band]
    Gb = G * (tap / np.maximum(np.abs(G), 1e-30) if weight == "phat" else tap)
    R = (E @ Gb).real
    if center is not None:
        R = np.where(np.abs(COARSE - center) <= rng, R, -np.inf)
    j = int(np.argmax(R))
    edge = j in (0, len(R) - 1) or (center is not None and abs(COARSE[j] - center) >= rng - 0.25)
    fine = COARSE[j] + np.arange(-0.5, 0.5001, 0.005)
    Rf = (np.exp(2j * np.pi * np.outer(fine * 1e-6, fb)) @ Gb).real
    jf = int(np.argmax(Rf))
    q = Rf[jf] / tap.sum() if weight == "phat" else Rf[jf]
    return float(fine[jf]), float(q), edge


VARIANTS = ("phat", "plain", "m1like", "low", "high")
VLABEL = {"M1": "M1 (scored)", "phat": "GCC-PHAT 3-24 kHz", "plain": "plain GCC 3-24 kHz",
          "m1like": "plain GCC 2-45 kHz, 1 ms", "low": "3-10 kHz", "high": "17-24 kHz"}


def measure_independent(codas, D):
    """Own click locator (Hilbert envelope of a 3-24 kHz band, +-1.5 ms) and acceptance (no other
    train's click within +-3 ms, no full-scale sample within +-1 ms, envelope >= 10x the clip's
    median on both channels, PHAT quality >= 0.3 and not at the search edge). Per click: PHAT
    (+-0.4 ms raw audio), plain GCC, an M1-like plain GCC (2-45 kHz, +-0.5 ms), sub-band delays
    3-10 and 17-24 kHz constrained to +-8 us of the plain value, band level per channel (dBFS)
    and the envelope autocorrelation pulse interval (2-8 ms)."""
    import soundfile as sf
    from scipy.signal import butter, hilbert, sosfiltfilt
    sos = butter(4, [3000, 24000], fs=FS, btype="bandpass", output="sos")
    alltimes = np.array(sorted((float(t), c["line"]) for c in codas for t in c["t"]))
    st = Counter()
    out = {}
    for clip, c in S.join_clips(codas):
        x, _ = sf.read(str(Path(D) / "S07" / f"{clip}.wav"), always_2d=True, dtype="float64")
        y = sosfiltfilt(sos, x, axis=0)
        env = np.abs(hilbert(y, axis=0))
        floor = np.median(env, axis=0)
        es = (env ** 2).sum(axis=1)
        rows = []
        for t in c["t"]:
            k = int(round((t - c["start"] + 0.5) * FS))
            if k - 1200 < 0 or k + 1200 > len(y):
                st["edge"] += 1
                continue
            i0, i1 = np.searchsorted(alltimes[:, 0], [t - 0.003, t + 0.003])
            if np.any(alltimes[i0:i1, 1] != c["line"]):
                st["collision"] += 1
                continue
            p = k - 180 + int(np.argmax(es[k - 180:k + 181]))
            if (np.abs(x[p - 120:p + 121]) >= 32767 / 32768 - 1e-9).any():
                st["clipped"] += 1
                continue
            if min(env[p - 6:p + 7, 0].max() / floor[0], env[p - 6:p + 7, 1].max() / floor[1]) < 10:
                st["weak"] += 1
                continue
            x1, x2 = x[:, 0], x[:, 1]
            a, b = x1[p - 48:p + 48], x2[p - 48:p + 48]
            d, q, edge = gcc(a, b)
            if edge or q < 0.3:
                st["low_quality"] += 1
                continue
            st["accepted"] += 1
            r = dict(t=float(t), phat=d)
            r["plain"] = gcc(a, b, weight="plain")[0]
            r["m1like"] = gcc(x1[p - 60:p + 60], x2[p - 60:p + 60], 2000, 45000, weight="plain")[0]
            for nm, lo, hi in (("low", 3000, 10000), ("high", 17000, 24000)):
                lg, _, ed = gcc(a, b, lo, hi, weight="plain", center=r["plain"])
                r[nm] = None if ed else lg
            lv = [20 * np.log10(np.abs(y[p - 24:p + 25, ch]).max() + 1e-12) for ch in (0, 1)]
            r["level"] = max(lv)
            ch = 0 if lv[0] >= lv[1] else 1
            r["ipi"] = None
            if p - 240 >= 0 and p + 1200 <= len(env):
                e = env[p - 240:p + 1200, ch] - floor[ch]
                ac = np.correlate(e, e, "full")[len(e) - 1:]
                lo_, hi_ = int(0.002 * FS), int(0.008 * FS)
                r["ipi"] = (lo_ + int(np.argmax(ac[lo_:hi_]))) / FS * 1e3
            rows.append(r)
        out[c["line"]] = rows
    print("independent measurement: clicks", dict(sorted(st.items())))
    return out


def estimators(D):
    codas, win, clickd = setup(D)
    ind = measure_independent(codas, D)
    st = [c for c in codas if c["line"] in S.STEREO_LINES]
    byl = {c["line"]: c for c in st}
    # coda delays per estimator (median of accepted clicks, >= 3)
    dl = {"M1": {c["line"]: c["delay"] for c in st if c["delay"] is not None}}
    for v in VARIANTS:
        dl[v] = {}
        for ln, rows in ind.items():
            a = [r[v] for r in rows if r[v] is not None]
            if len(a) >= S.MIN_CLICKS:
                dl[v][ln] = float(np.median(a))
    info = {}
    for ln, rows in ind.items():
        if len(rows) >= S.MIN_CLICKS:
            ip = [r["ipi"] for r in rows if r["ipi"] is not None]
            info[ln] = dict(level=float(np.median([r["level"] for r in rows])),
                            ipi=float(np.median(ip)) if ip else None,
                            ipi_mad=float(np.median(np.abs(np.array(ip) - np.median(ip)))) if ip else None)
    print("codas measured: " + ", ".join(f"{VLABEL[k]} {len(v)}" for k, v in dl.items()))
    split = np.array([abs(np.median(v[0::2]) - np.median(v[1::2])) for v in
                      (np.array([r["phat"] for r in ind[ln]]) for ln in dl["phat"]) if len(v) >= 6])
    print(f"PHAT split halves (>= 6 clicks) n {len(split)}: median {np.median(split):.2f}, 95% {np.percentile(split, 95):.2f} us")

    def klass(v, c, b, two=S.TWO):
        a, z = dl[v].get(c["line"]), dl[v].get(b["line"])
        return cls(None if a is None or z is None else abs(a - z), two=two)

    print("\n## 1. Key-pair classes and rotation O/E under each estimator (scorer's targets, cues and rotations)")
    allv = ("M1",) + VARIANTS
    for eff in EFFECTS:
        kp = key_pairs(codas, eff)
        for v in allv:
            k = Counter(klass(v, c, b) for b, c in kp)
            s = score_cond(codas, win, eff, lambda c, b, v=v: klass(v, c, b) == "two")
            print(f"{eff} {VLABEL[v]}: key two {k['two']} / same {k['same']} / unresolved {k['unresolved']} / "
                  f"unmeasured {k['unmeasured']}; {S.fmt(s)}")
        s = score_cond(codas, win, eff, lambda c, b: all(klass(v, c, b) == "two" for v in allv))
        print(f"{eff} two sources under all six: key {sum(all(klass(v, c, b) == 'two' for v in allv) for b, c in kp)}; {S.fmt(s)}")
        print(f"{eff} key pairs whose class differs between M1 and PHAT:")
        for b, c in sorted(kp, key=lambda x: x[0]["line"]):
            k1, k2 = klass("M1", c, b), klass("phat", c, b)
            if k1 != k2:
                f = lambda v: "unmeasured" if c["line"] not in dl[v] or b["line"] not in dl[v] else f"{abs(dl[v][c['line']] - dl[v][b['line']]):.2f}"
                print(f"  {c['line']}->{b['line']}: M1 {f('M1')} {k1}; PHAT {f('phat')} {k2}")

    print("\n## 2. Frequency dependence: coda delay 17-24 kHz minus 3-10 kHz (constrained sub-bands)")
    co = sorted(set(dl["low"]) & set(dl["high"]))
    fd = np.array([dl["high"][ln] - dl["low"][ln] for ln in co])
    med = np.median(fd)
    print(f"codas {len(fd)}: median {med:.2f}, 5/25/75/95% {pct(fd, [5, 25, 75, 95])} us")
    loud = [ln for ln in co if info[ln]["level"] >= -12]
    fl = np.array([dl["high"][ln] - dl["low"][ln] for ln in loud])
    print(f"loud codas (median level >= -12 dBFS) {len(fl)}: |high - low| > 4 us {int((np.abs(fl) > 4).sum())}; "
          f"more than 4 us from the median difference {int((np.abs(fl - med) > 4).sum())}")
    sh = []
    for ln in loud:
        v = np.array([r["high"] - r["low"] for r in ind[ln] if r["high"] is not None and r["low"] is not None])
        if len(v) >= 6:
            sh.append(abs(np.median(v[0::2]) - np.median(v[1::2])))
    sh = np.array(sh)
    print(f"  noise of that difference, split halves of loud codas with >= 6 clicks (n {len(sh)}): median "
          f"{np.median(sh):.2f}, 95% {np.percentile(sh, 95):.2f} us")
    x = np.array([dl["phat"][ln] - dl["M1"][ln] for ln in co if ln in dl["M1"] and ln in dl["phat"]])
    print(f"coda PHAT - M1: |.| > 2 us {int((np.abs(x) > 2).sum())}, > 4 us {int((np.abs(x) > 4).sum())} of {len(x)}")

    print("\n## 3. Whales of clearly different size: audio pulse intervals >= 0.4 ms apart")
    print("   (codas with a consistent interval, MAD <= 0.03 ms; same REC; onsets within 10 s; not key pairs)")
    keyset = {frozenset((b["line"], c["line"])) for eff in EFFECTS for b, c in key_pairs(codas, eff)}
    good = sorted(ln for ln, i in info.items() if i["ipi_mad"] is not None and i["ipi_mad"] <= 0.03)
    print(f"codas with a consistent interval {len(good)}")
    for v in ("M1", "phat"):
        x = []
        for i, a in enumerate(good):
            for b in good[i + 1:]:
                A, B = byl[a], byl[b]
                if (A["rec"] != B["rec"] or abs(A["start"] - B["start"]) > 10 or frozenset((a, b)) in keyset
                        or abs(info[a]["ipi"] - info[b]["ipi"]) < 0.4 or a not in dl[v] or b not in dl[v]):
                    continue
                x.append(abs(dl[v][a] - dl[v][b]))
        x = np.array(x)
        print(f"  {VLABEL[v]}: pairs {len(x)}; > 4 us {int((x > 4).sum())} ({(x > 4).mean():.2f}); <= 2 us "
              f"{int((x <= 2).sum())}; median {np.median(x):.1f} us")

    print("\n## 4. One source without labels: loud codas with the tag's dominant audio pulse interval")
    lo_ = [ln for ln, i in info.items() if i["level"] >= -15 and i["ipi"] is not None]
    h, e = np.histogram([info[ln]["ipi"] for ln in lo_], bins=np.arange(1.5, 4.0, 0.04))
    mode = e[np.argmax(h)] + 0.02
    A = sorted((ln for ln in lo_ if abs(info[ln]["ipi"] - mode) <= 0.06), key=lambda ln: (byl[ln]["start"], ln))
    print(f"codas >= -15 dBFS: {len(lo_)}; dominant interval {mode:.2f} ms; source A ({mode - 0.06:.2f}-{mode + 0.06:.2f} ms) "
          f"{len(A)} codas; table Focal of these (reference only) {dict(Counter(byl[ln]['role'] for ln in A))}")
    ova = [(a, b) for i, a in enumerate(A) for b in A[i + 1:] if byl[a]["rec"] == byl[b]["rec"] and overlap(byl[a], byl[b])]
    print(f"  overlapping pairs within source A (so not one whale after all): {ova}")
    cons = [(a, b) for a, b in zip(A, A[1:]) if byl[a]["rec"] == byl[b]["rec"] and byl[a]["reach"] < byl[b]["start"]]
    allp = [(a, b) for i, a in enumerate(A) for b in A[i + 1:]
            if byl[a]["rec"] == byl[b]["rec"] and not overlap(byl[a], byl[b])]
    for name, pairs, v in (("consecutive, M1", cons, "M1"), ("all pairs, M1", allp, "M1"), ("all pairs, PHAT", allp, "phat")):
        for lo, hi in ((0, 2), (2, 5), (5, 10)):
            x = np.array([abs(dl[v][a] - dl[v][b]) for a, b in pairs if lo <= byl[b]["start"] - byl[a]["start"] < hi
                          and a in dl[v] and b in dl[v]])
            if len(x):
                print(f"  {name}, onsets {lo}-{hi} s apart: n {len(x)}; > 4 us {int((x > 4).sum())} ({(x > 4).mean():.3f})"
                      f"; expected 'two' if all 36 measurable #737 key pairs were one whale: {36 * (x > 4).mean():.1f}")
            else:
                print(f"  {name}, onsets {lo}-{hi} s apart: n 0")
    print("  consecutive source-A pairs with |M1 d| > 4 us:")
    for a, b in cons:
        if a in dl["M1"] and b in dl["M1"] and abs(dl["M1"][a] - dl["M1"][b]) > 4:
            print(f"    {a}->{b} {byl[a]['rec']} {byl[b]['start'] - byl[a]['start']:.1f} s: M1 {dl['M1'][a]:+.2f} -> "
                  f"{dl['M1'][b]:+.2f}; level {info[a]['level']:.1f} -> {info[b]['level']:.1f} dBFS; interval "
                  f"{info[a]['ipi']:.2f} -> {info[b]['ipi']:.2f} ms")
    print("  rows named on the page (line: role, level dBFS, audio interval ms, M1 us):")
    for ln in (179, 180, 183, 186, 187):
        i = info[ln]
        m1 = "nan" if ln not in dl["M1"] else f"{dl['M1'][ln]:+.2f}"
        print(f"    {ln}: {byl[ln]['role']}, {i['level']:.1f}, {i['ipi']:.2f}, {m1}")
    for eff in ("J737",):
        kp = key_pairs(codas, eff)
        print(f"  {eff}: targets in source A {sum(b['line'] in A for b, c in kp)}/{len(kp)}, cues in source A "
              f"{sum(c['line'] in A for b, c in kp)}; median level cues {np.median([info[c['line']]['level'] for b, c in kp if c['line'] in info]):.1f}, "
              f"targets {np.median([info[b['line']]['level'] for b, c in kp if b['line'] in info]):.1f} dBFS")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("D")
    g = ap.add_mutually_exclusive_group(required=True)
    for m in ("same-source", "validation", "onset", "estimators"):
        g.add_argument(f"--{m}", action="store_true")
    a = ap.parse_args()
    S.verify(a.D)
    print("POST HOC (after scoring): review checks; the frozen rule and verdicts are unchanged.")
    if a.same_source:
        same_source(a.D)
    elif a.validation:
        validation(a.D)
    elif a.onset:
        onset(a.D)
    else:
        estimators(a.D)


if __name__ == "__main__":
    main()
