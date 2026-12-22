"""Stereo direction label for callers on the S07 120 kHz clips, and a rescoring of the
raw #737 and #548 excesses on that subset. Plan: experiments/stereo-caller-label-plan.md.

A tag's two hydrophones hear a click with a delay set by the source direction. Within about
a second, two codas whose delays differ clearly cannot come from one whale. The label uses
no level, no Focal flag and no table IPI (it does use the annotated click times). Roles from the table are used only to define the
published effects that are rescored.

usage:
  python3 -I experiments/stereo_caller_label.py --self-test
  python3 -I experiments/stereo_caller_label.py "$D" [--draws 999] [--details]
where $D holds S19A/dswp-2014-2016-retagged-maor-2025.csv and S07/1204.wav ... S07/1422.wav.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

FS = 120000
SEED = 20261221
TWO, SAME = 4.0, 2.0          # us, frozen label thresholds
MIN_CLICKS = 3
NCC_MIN = 0.7
MAXLAG_US = 40.0
S19A_NAME = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
STEREO_LINES = range(2, 220)   # S19A physical lines (header = 1) joined to clips 1204-1422
CLIPS = [c for c in range(1204, 1423) if c != 1390]


# ---------------------------------------------------------------- inputs

def verify(D):
    """Check S19A and the stereo clips against stereo-caller-label.sha256 (added after scoring)."""
    import hashlib
    man = Path(__file__).with_name("stereo-caller-label.sha256")
    bad = []
    for ln in man.read_text().splitlines():
        h, name = ln.split(maxsplit=1)
        f = Path(D) / name
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != h:
            bad.append(name)
    if bad:
        raise SystemExit(f"input check failed for {len(bad)} files, e.g. {bad[:3]}")
    print(f"inputs verified: {len(man.read_text().splitlines())} files")


# ---------------------------------------------------------------- table

def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return 0.0


def load_rows(path, tag="sw061b"):
    """All rows of one tag as codas: line, rec, whale, role, click times, start, end, reach."""
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            if r["Tag"] != tag:
                continue
            n = int(num(r["nClicks"]))
            t = [num(r["TsTo"])]
            for k in range(1, 41):
                g = num(r[f"ICI{k}"])
                if g <= 0 or len(t) >= n:
                    break
                t.append(t[-1] + g)
            complete = n <= 40 and len(t) == n
            fo = r["Focal"].strip()
            role = "W" if fo in ("1", "1.0") else ("O" if fo in ("0", "0.0") else "?")
            out.append(dict(line=i + 2, rec=r["REC"], whale=r["Whale"], role=role,
                            t=np.array(t), start=t[0], end=t[-1] if complete else None,
                            reach=t[-1], complete=complete, duration=num(r["Duration"]),
                            delay=None, nacc=0))
    return out


def clusters(codas, gap=30.0):
    """30 s activity clusters on one tag: id and window [first start, largest reach]."""
    cs = sorted(codas, key=lambda c: (c["start"], c["line"]))
    cid, reach, win = -1, None, {}
    for c in cs:
        if reach is None or c["start"] > reach + gap:
            cid += 1
            reach = c["reach"]
            win[cid] = [c["start"], c["reach"]]
        else:
            reach = max(reach, c["reach"])
            win[cid][1] = reach
        c["cluster"] = cid
    return win


def join_clips(codas):
    """Sequence join of S19A lines 2-219 to clips 1204-1422 (no 1390), as in #748."""
    sub = [c for c in codas if c["line"] in STEREO_LINES]
    recs = []
    for c in sorted(sub, key=lambda c: c["line"]):
        if c["rec"] not in recs:
            recs.append(c["rec"])
    order = []
    for rec in recs:
        order += sorted([c for c in sub if c["rec"] == rec], key=lambda c: (int(num(c["whale"])), c["line"]))
    assert len(order) == len(CLIPS) == 218, len(order)
    return list(zip(CLIPS, order))


# ---------------------------------------------------------------- audio

def delay_m1(w):
    n = len(w)
    h = np.hanning(n)
    a, b = w[:, 0] * h, w[:, 1] * h
    N, L = 32, 2 * n
    cc = np.fft.irfft(np.conj(np.fft.rfft(a, L)) * np.fft.rfft(b, L), L * N) * N
    cc = np.concatenate([cc[-(n * N):], cc[: n * N + 1]])
    lags = np.arange(-n * N, n * N + 1) / N / FS * 1e6
    m = np.abs(lags) <= MAXLAG_US
    j = int(np.argmax(cc[m]))
    ncc = cc[m][j] / np.sqrt((a @ a) * (b @ b))
    return float(lags[m][j]), float(ncc), j in (0, int(m.sum()) - 1)


def measure(codas, s07, stats, clickd=None):
    import soundfile as sf
    from scipy.signal import butter, sosfiltfilt
    sos = butter(4, [2000, 45000], fs=FS, btype="bandpass", output="sos")
    alltimes = np.concatenate([c["t"] for c in codas])
    owner = np.concatenate([[c["line"]] * len(c["t"]) for c in codas])
    o = np.argsort(alltimes, kind="stable")
    alltimes, owner = alltimes[o], owner[o]
    for clip, c in join_clips(codas):
        x, fs = sf.read(str(Path(s07) / f"{clip}.wav"), always_2d=True)
        if fs != FS or x.shape[1] != 2:
            raise SystemExit(f"clip {clip}: not 120 kHz stereo")
        if abs(len(x) - FS * (c["duration"] + 1.0)) > 2.5:
            raise SystemExit(f"clip {clip}: length does not match line {c['line']}")
        y = sosfiltfilt(sos, x, axis=0)
        floor = np.median(np.abs(y), axis=0)
        ds = []
        for tc in c["t"]:
            stats["clicks"] += 1
            k = int(round((tc - c["start"] + 0.5) * FS))
            if k - 240 < 1200 or k + 241 > len(y) - 1200:
                stats["edge"] += 1
                continue
            i0, i1 = np.searchsorted(alltimes, [tc - 0.003, tc + 0.003])
            if any(owner[i] != c["line"] for i in range(i0, i1)):
                stats["collision"] += 1
                continue
            p = k - 240 + int(np.argmax(np.abs(y[k - 240:k + 241, 0]) + np.abs(y[k - 240:k + 241, 1])))
            if np.abs(x[p - 60:p + 61]).max() >= 0.999:
                stats["clipped"] += 1
                continue
            if not (np.abs(y[p - 3:p + 4]).max(axis=0) > 10 * floor).all():
                stats["weak"] += 1
                continue
            d, ncc, edge = delay_m1(y[p - 60:p + 60])
            if edge or ncc < NCC_MIN:
                stats["low_corr"] += 1
                continue
            stats["accepted"] += 1
            ds.append(d)
        c["nacc"] = len(ds)
        if clickd is not None:
            clickd[c["line"]] = ds
        c["delay"] = float(np.median(ds)) if len(ds) >= MIN_CLICKS else None
        c["clip"] = clip


# ---------------------------------------------------------------- label and effects

def pair_class(a, b, two=TWO, same=SAME):
    if a["delay"] is None or b["delay"] is None:
        return "unmeasured"
    d = abs(a["delay"] - b["delay"])
    return "two" if d > two else ("same" if d <= same else "unresolved")


def targets(codas, effect, lines=STEREO_LINES):
    """Targets (B) and the role whose onsets cue them, per the plan's own definitions."""
    trole, crole = ("W", "O") if effect == "J737" else ("O", "W")
    groups = {}
    for c in codas:
        if c["role"] != trole:
            continue
        g = "wearer" if trole == "W" else (c["rec"], c["whale"])
        groups.setdefault(g, []).append(c)
    out = []
    for seq in groups.values():
        seq.sort(key=lambda c: (c["start"], c["line"]))
        for a, b in zip(seq, seq[1:]):
            if not a["complete"] or b["start"] <= a["end"] or b["start"] - a["end"] > 60:
                continue
            if b["cluster"] != a["cluster"] or b["line"] not in lines:
                continue
            out.append(b)
    cues = [c for c in codas if c["role"] == crole and c["line"] in lines]
    return out, cues


def cond_matrix(tg, cues, cond):
    """M[i, j] = pair (cue j, target i) is admissible; all True for table roles."""
    if cond is None:
        return np.ones((len(tg), len(cues)), bool)
    return np.array([[cond(c, b) for c in cues] for b in tg], bool).reshape(len(tg), len(cues))


def count(S, M, onsets):
    """Targets with >=1 admissible cue onset in (S-1, S]."""
    if M.size == 0:
        return 0
    on = np.asarray(onsets)[None, :]
    hit = (on > S[:, None] - 1.0) & (on <= S[:, None]) & M
    return int(hit.any(axis=1).sum())


def rotations(S, M, cues, win, draws, rng):
    """Within-cluster circular rotation of every cue-role row (targets fixed)."""
    base = np.array([c["start"] for c in cues])
    cl = np.array([c["cluster"] for c in cues])
    ids = sorted(set(cl.tolist()))
    lo = np.array([win[k][0] for k in cl])
    span = np.array([win[k][1] - win[k][0] for k in cl])
    res = np.empty(draws)
    for r in range(draws):
        u = {k: rng.uniform(0, win[k][1] - win[k][0]) for k in ids}
        sh = np.array([u[k] for k in cl])
        on = np.where(span > 0, lo + np.mod(base - lo + sh, np.where(span > 0, span, 1)), base)
        res[r] = count(S, M, on)
    return res


def score(codas, win, effect, draws, two=TWO, rng_seed=SEED):
    tg, cues = targets(codas, effect)
    S = np.array([b["start"] for b in tg])
    on = [c["start"] for c in cues]
    Mt = cond_matrix(tg, cues, None)
    Ms = cond_matrix(tg, cues, lambda c, b: pair_class(c, b, two=two) == "two")
    O_t, O_s = count(S, Mt, on), count(S, Ms, on)
    rt = rotations(S, Mt, cues, win, draws, np.random.default_rng(rng_seed))
    rs = rotations(S, Ms, cues, win, draws, np.random.default_rng(rng_seed))
    E_t, E_s = rt.mean(), rs.mean()
    R_t = O_t / E_t if E_t > 0 else float("nan")
    R_s = O_s / E_s if E_s > 0 else float("nan")
    rho = (R_s - 1) / (R_t - 1) if R_t == R_t and R_t != 1 else float("nan")
    p_s = (1 + (rs >= O_s).sum()) / (draws + 1)
    p_t = (1 + (rt >= O_t).sum()) / (draws + 1)
    return dict(targets=len(tg), O_t=O_t, E_t=E_t, R_t=R_t, p_t=p_t, O_s=O_s, E_s=E_s,
                R_s=R_s, p_s=p_s, rho=rho)


def key_pairs(codas, effect):
    tg, cues = targets(codas, effect)
    out = []
    for b in tg:
        cs = [c for c in cues if b["start"] - 1.0 < c["start"] <= b["start"]]
        if cs:
            c = max(cs, key=lambda c: (c["start"], c["line"]))
            out.append((b, c, pair_class(c, b)))
    return out


def control_pairs(codas, effect):
    tg, cues = targets(codas, effect)
    return [(b, c, pair_class(c, b)) for b in tg for c in cues
            if b["start"] - 10.0 < c["start"] <= b["start"] - 1.0]


def verdict(n_classified, s):
    if n_classified < 20:
        return "evidence gap"
    if not s["R_t"] >= 1.2:
        return "uninformative"
    if s["rho"] >= 0.5 and s["p_s"] <= 0.05:
        return "survives"
    if (s["rho"] <= 0.25 or s["R_s"] <= 1) and s["p_s"] > 0.05:
        return "explained by possible same-source pairs"
    return "inconclusive"


def shared_clicks(a, b):
    return int(sum(np.min(np.abs(b["t"] - t)) <= 0.001 for t in a["t"]))


def echo_like(a, b):
    if len(b["t"]) < 3:
        return False
    off = np.array([t - a["t"][np.argmin(np.abs(a["t"] - t))] for t in b["t"]])
    return np.ptp(off) <= 0.0015 and abs(np.median(off)) < 0.05


# ---------------------------------------------------------------- report

def classes(pairs):
    k = {"two": 0, "same": 0, "unresolved": 0, "unmeasured": 0}
    for _, _, c in pairs:
        k[c] += 1
    return k


def fmt(s):
    return (f"targets {s['targets']}; table O {s['O_t']} E {s['E_t']:.2f} R {s['R_t']:.3f} p {s['p_t']:.3f}; "
            f"stereo O {s['O_s']} E {s['E_s']:.2f} R {s['R_s']:.3f} p {s['p_s']:.3f}; rho {s['rho']:.3f}")


def run(D, draws, details):
    codas = load_rows(Path(D) / S19A_NAME)
    win = clusters(codas)
    stats = {k: 0 for k in ("clicks", "edge", "collision", "clipped", "weak", "low_corr", "accepted")}
    measure(codas, Path(D) / "S07", stats)
    sub = [c for c in codas if c["line"] in STEREO_LINES]
    print("## Measurement")
    print("clicks", stats)
    print(f"codas in the stereo subset {len(sub)}; measured (>= {MIN_CLICKS} accepted clicks) "
          f"{sum(c['delay'] is not None for c in sub)}")
    print(f"RECs: {len(set(c['rec'] for c in sub))}; clusters: {len(set(c['cluster'] for c in sub))}")
    for effect, pr in (("J737", "#737"), ("J548", "#548")):
        print(f"\n## {effect} ({pr})")
        kp = key_pairs(codas, effect)
        kc = classes(kp)
        ncl = len(kp) - kc["unmeasured"]
        dup = sum(shared_clicks(c, b) >= 2 for b, c, _ in kp)
        echo = sum(echo_like(c, b) for b, c, _ in kp)
        print(f"key targets {len(kp)}; classified {ncl}; classes {kc}; double annotations {dup}; echo-like {echo}")
        cp = control_pairs(codas, effect)
        cc = classes(cp)
        ncc_ = len(cp) - cc["unmeasured"]
        print(f"control pairs (cue 1-10 s before) {len(cp)}; classes {cc}; "
              f"two-source share key {kc['two']/max(ncl,1):.3f} vs control {cc['two']/max(ncc_,1):.3f}; "
              f"same-direction share key {kc['same']/max(ncl,1):.3f} vs control {cc['same']/max(ncc_,1):.3f}")
        s = score(codas, win, effect, draws)
        print("frozen:", fmt(s))
        v = verdict(ncl, s)
        # guard: leave one REC out
        recs = sorted(set(b["rec"] for b, _, _ in kp))
        loro = {}
        for rec in recs:
            keep = [c for c in codas if c["rec"] != rec]
            w2 = clusters(keep)
            loro[rec] = score(keep, w2, effect, 199)
            print(f"  without {rec} ({sum(b['rec']==rec for b,_,_ in kp)} key): {fmt(loro[rec])}")
        if kp and v == "survives":
            dom = max(recs, key=lambda r: sum(b["rec"] == r for b, _, _ in kp))
            if not loro[dom]["rho"] >= 0.25:
                v = "inconclusive (guard: dominant REC)"
        clusters(codas)
        print(f"VERDICT {effect}: {v}")
        if details:
            print("-- key pairs: target line, cue line, cue lag s, delays us, |d|, class, shared clicks")
            for b, c, k in sorted(kp, key=lambda x: x[0]["line"]):
                dd = abs(b["delay"] - c["delay"]) if k != "unmeasured" else float("nan")
                print(f"  {b['line']} <- {c['line']} lag {b['start']-c['start']:.3f} "
                      f"{c['delay'] if c['delay'] is None else round(c['delay'],2)} / "
                      f"{b['delay'] if b['delay'] is None else round(b['delay'],2)} |d| {dd:.2f} {k} shared {shared_clicks(c,b)}")
        if ncl < 20:
            continue
        print("-- reported controls (do not change the verdict)")
        for two in (3.0, 6.0, SAME):
            st = score(codas, win, effect, draws, two=two)
            lab = "unresolved counted as two" if two == SAME else f"two-source cut {two} us"
            print(f"  {lab}: {fmt(st)}")
        rng = np.random.default_rng(SEED + 1)
        saved = {c["line"]: c["delay"] for c in codas}
        Rs, rhos = [], []
        for _ in range(199):
            for rec in sorted(set(c["rec"] for c in sub)):
                m = [c for c in sub if c["rec"] == rec and saved[c["line"]] is not None]
                perm = rng.permutation([saved[c["line"]] for c in m])
                for c, d in zip(m, perm):
                    c["delay"] = float(d)
            st = score(codas, win, effect, 199)
            Rs.append(st["R_s"])
            rhos.append(st["rho"])
        for c in codas:
            c["delay"] = saved[c["line"]]
        print(f"  delay shuffle within REC (199): R_s median {np.median(Rs):.3f} "
              f"(5-95% {np.percentile(Rs,5):.3f}-{np.percentile(Rs,95):.3f}); rho median {np.median(rhos):.3f}")


# ---------------------------------------------------------------- self-test

def synth(kind, seed):
    """One tag, 6 clusters of 120 s; wearer W at delay -8 us; others at random delays.
    kind 'join': other voices start 0.1-0.9 s after wearer onsets beyond chance (two sources);
    'split': extra 'other' rows that are the wearer's own codas (same delay) right after its onsets;
    'null': no link."""
    rng = np.random.default_rng(seed)
    codas, line = [], 2
    def add(role, whale, start, delay):
        nonlocal line
        t = start + np.cumsum([0] + [0.2] * 4)
        codas.append(dict(line=line, rec=f"R{int(start//1000)}", whale=whale, role=role, t=t, start=t[0],
                          end=t[-1], reach=t[-1], complete=True, duration=t[-1]-t[0],
                          delay=delay + rng.normal(0, 0.3), nacc=5))
        line += 1
    for k in range(6):
        base = k * 1000.0
        w_on = np.sort(rng.uniform(base, base + 120, 12))
        for t in w_on:
            add("W", "1", t, -8.0)
        od = rng.uniform(-16, 16, 2)
        for v in range(2):
            ons = np.sort(rng.uniform(base, base + 120, 8))
            for t in ons:
                add("O", str(v + 2), t, od[v])
        for t in w_on[::2]:
            if kind == "join":
                add("O", "2", t + rng.uniform(0.1, 0.9), od[0] if abs(od[0] + 8) > 6 else 12.0)
            elif kind == "split":
                add("O", "2", t + rng.uniform(0.1, 0.9), -8.0)
    return codas


def self_test():
    global STEREO_LINES
    keep = STEREO_LINES
    ok = True
    for kind, want in (("join", "survives"), ("split", "explained by possible same-source pairs"), ("null", None)):
        codas = synth(kind, 7)
        STEREO_LINES = range(2, 10 ** 6)
        win = clusters(codas)
        s = score(codas, win, "J548", 199)
        kp = key_pairs(codas, "J548")
        ncl = len(kp) - classes(kp)["unmeasured"]
        v = verdict(max(ncl, 20), s)
        good = (v == want) if want else (v != "survives")
        ok &= good
        print(f"self-test {kind}: {fmt(s)} -> {v} [{'ok' if good else 'FAIL'}]")
    STEREO_LINES = keep
    a = dict(delay=1.0)
    for d, k in ((5.1, "two"), (3.0, "unresolved"), (2.0, "same"), (None, "unmeasured")):
        ok &= pair_class(a, dict(delay=None if d is None else 1.0 + d)) == k
    w = np.zeros((120, 2))
    w[60, 0], w[61, 1] = 1, 1
    d, ncc, _ = delay_m1(w)
    ok &= abs(d - 1e6 / FS) < 0.5
    print("label classes and +1-sample delay:", "ok" if ok else "FAIL")
    return ok


# ---------------------------------------------------------------- feasibility (run before the plan)

def feasibility(D):
    """Reproduces the outcome-blind feasibility numbers quoted in the plan: key-event coverage
    (counts of key events only, no expectation) and label-free delay precision. The first
    version was run with workspace scripts before the plan; this port gives the same numbers."""
    codas = load_rows(Path(D) / S19A_NAME)
    clusters(codas)
    alll = range(0, 10 ** 7)
    print("## Coverage: key events (target with a cue in the window), all sw061b / stereo lines 2-219")
    for effect in ("J737", "J548"):
        for name, lines in (("all", alll), ("stereo", STEREO_LINES)):
            tg, _ = targets(codas, effect, lines)
            _, cues = targets(codas, effect, alll)
            k = sum(any(b["start"] - 1 < c["start"] <= b["start"] for c in cues) for b in tg)
            print(f"  {effect} {name}: {k}")
    tg, _ = targets(codas, "J737", alll)
    others = [c for c in codas if c["role"] == "O" and c["complete"]]
    for name, lines in (("all", alll), ("stereo", STEREO_LINES)):
        k = sum(any(b["start"] - 2 < c["end"] <= b["start"] for c in others) for b in tg if b["line"] in lines)
        print(f"  J465 (other coda ended in (S-2, S]) {name}: {k}")
    stats = {k: 0 for k in ("clicks", "edge", "collision", "clipped", "weak", "low_corr", "accepted")}
    clickd = {}
    import soundfile  # noqa: F401  (fail early if missing)
    _measure_keep(codas, Path(D) / "S07", stats, clickd)
    sub = [c for c in codas if c["line"] in STEREO_LINES and len(clickd.get(c["line"], [])) >= MIN_CLICKS]
    print("## Precision (label-free)")
    print("clicks", stats)
    d = np.concatenate([clickd[c["line"]] for c in codas if c["line"] in clickd])
    print("click delay percentiles 1/5/25/50/75/95/99 (us):", np.round(np.percentile(d, [1, 5, 25, 50, 75, 95, 99]), 2).tolist())
    mad = [np.median(np.abs(np.array(clickd[c["line"]]) - np.median(clickd[c["line"]]))) for c in sub]
    print(f"within-coda MAD median {np.median(mad):.2f} us (90% {np.percentile(mad, 90):.2f})")
    split = np.array([abs(np.median(v[0::2]) - np.median(v[1::2])) for v in
                      (np.array(clickd[c["line"]]) for c in sub) if len(v) >= 6])
    print(f"same-coda split halves (>=6 clicks) n {len(split)}: median {np.median(split):.2f}, 95% {np.percentile(split, 95):.2f}, max {split.max():.2f} us")
    pairs, dup, echo = [], 0, 0
    for i, a in enumerate(sub):
        for b in sub[i + 1:]:
            if a["rec"] != b["rec"] or not (a["start"] <= b["reach"] and b["start"] <= a["reach"]):
                continue
            if shared_clicks(a, b) >= 2:
                dup += 1
                continue
            echo += echo_like(a, b) or echo_like(b, a)
            pairs.append(abs(a["delay"] - b["delay"]))
    pd = np.array(pairs)
    auc = np.mean([(x > y) + 0.5 * (x == y) for x in pd for y in split])
    print(f"overlapping trains (distinct sources) n {len(pd)} (+{dup} double annotations, {echo} echo-like): "
          f"median |d| {np.median(pd):.2f} us; above same-coda 95th pct {int((pd > np.percentile(split, 95)).sum())}/{len(pd)}; AUC {auc:.3f}")


def _measure_keep(codas, s07, stats, clickd):
    """measure() that also keeps the accepted click delays per line."""
    measure(codas, s07, stats, clickd)


# ---------------------------------------------------------------- post hoc (after scoring)

def posthoc_track(D):
    """POST HOC, descriptive. The relational label cannot say which coda of a two-source pair
    is the wearer. Here the wearer's direction is anchored on the annotators' majority: the
    median delay of the other wearer-labelled (Focal 1) measured codas of the same REC within
    +-60 s, excluding the coda itself. A coda is 'on the wearer track' if within 3 us of it.
    This uses table roles, so it is not annotation-free and does not change any verdict."""
    codas = load_rows(Path(D) / S19A_NAME)
    clusters(codas)
    stats = {k: 0 for k in ("clicks", "edge", "collision", "clipped", "weak", "low_corr", "accepted")}
    measure(codas, Path(D) / "S07", stats)
    W = [c for c in codas if c["role"] == "W" and c["delay"] is not None and c["line"] in STEREO_LINES]

    def track(x):
        v = [w["delay"] for w in W if w is not x and w["rec"] == x["rec"] and abs(w["start"] - x["start"]) <= 60]
        return float(np.median(v)) if len(v) >= 3 else None

    def on(x):
        t = track(x)
        if t is None or x["delay"] is None:
            return None
        return abs(x["delay"] - t) <= 3.0

    print("POST HOC wearer track (annotator-majority anchor, 3 us)")
    for effect in ("J737", "J548"):
        kp = key_pairs(codas, effect)
        tg, cues = targets(codas, effect)
        keyset = {b["line"] for b, _, _ in kp}
        for name, group in (("key targets", [b for b, _, _ in kp]), ("other targets", [b for b in tg if b["line"] not in keyset]),
                            ("key cues", [c for _, c, _ in kp])):
            v = [on(x) for x in group]
            v = [x for x in v if x is not None]
            print(f"  {effect} {name}: on track {sum(v)}/{len(v)}")
        both = [(b["line"], c["line"]) for b, c, k in kp if on(b) and on(c)]
        print(f"  {effect} key pairs with both codas on the wearer track: {both}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("D", nargs="?")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--draws", type=int, default=999)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--feasibility", action="store_true", help="pre-plan coverage and precision numbers")
    ap.add_argument("--posthoc-track", action="store_true", help="post hoc wearer-track description")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(0 if self_test() else 1)
    if not a.D:
        ap.error("data folder required")
    verify(a.D)
    if a.feasibility:
        feasibility(a.D)
        return
    if a.posthoc_track:
        posthoc_track(a.D)
        return
    run(a.D, a.draws, a.details)


if __name__ == "__main__":
    main()
