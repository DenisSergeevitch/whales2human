"""Usage: python3 -I experiments/faint_groups.py DATA_DIR (--test | --gate | --score | --seeds | --paired)

Do unmarked faint codas from other whales explain the 2018 post-coda shortage? See faint-groups-plan.md.
DATA_DIR holds S04/ (first worksheets and FLAC), t124/ (T-124's code and inputs.sha256), t404/ (T-404's
reply_gap_audio.py at 6920fb9 with its inputs.sha256 and may-audio.sha256), t738/ (T-738's own_cycle_2018.py at
b9d73c0a with inputs.sha256 and sensor-shape.sha256) and t465/ (T-465's own_cycle.py at 82356744). The code
files are checked by SHA-256 and imported unchanged. Requires NumPy, SciPy, soundfile and xlrd. Nothing is written.
"""

import argparse
import contextlib
import hashlib
import io
import math
import random
import sys
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.signal import hilbert

T404 = "0824617bdb34dad21fd3d3140d626e234ea8aed9528f19b58cb90ef619469490"
T738 = "75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c"
MIN_OTHER = 10                 # annotated non-wearer clicks needed to search a clip
GAP = 1.0                      # s, grouping gap
BUZZ, SLOW = 0.05, 0.5         # s, median inter-click interval bounds of a possible coda
COPY_TOL, COPY_MAX = 0.001, 3.0
PEAK, HALF, LAGS = 0.002, 0.008, (0.002, 0.008)
NOISE_N, NOISE_AWAY, SEED = 2000, 0.100, 20261222
PULSE_N, PULSE_TOL, PULSE_RECALL = 3, 0.0002, 0.7
GRID = (0.25, 0.75, 1.25, 1.75)
PAD = 0.010                    # s, donor segment margin and overlap tolerance
WIDEN = 0.05
BOOT = 20000
CLASSES = ("delayed copy", "buzz-like", "slow train", "possible coda")


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load(data):
    path = data / "t404" / "reply_gap_audio.py"
    if sha256(path) != T404:
        raise SystemExit("SHA-256 mismatch for t404/reply_gap_audio.py")
    sys.path.insert(0, str(path.parent))
    import reply_gap_audio as rga
    return rga, rga.load_t124(data / "t124")


def load_t738(data):
    path = data / "t738" / "own_cycle_2018.py"
    if sha256(path) != T738:
        raise SystemExit("SHA-256 mismatch for t738/own_cycle_2018.py")
    sys.path.insert(0, str(path.parent))
    import own_cycle_2018 as m
    return m, m.load_t465(data / "t465")


# ---------------------------------------------------------------- classes

def median(v):
    return float(np.median(v))


def delayed_copy(g, rows):
    """g repeats an annotated row R of the clip (R starts 0-3 s before g) at one delay, click by click."""
    need = max(3, len(g) - 1)
    for clicks in rows:
        if not (g[0] - COPY_MAX <= clicks[0] <= g[0]):
            continue
        arr = np.asarray(clicks)
        for i in (0, 1):
            for c in clicks:
                d = g[i] - c
                if 0 < d <= COPY_MAX and sum(bool(np.any(np.abs(arr - (t - d)) <= COPY_TOL)) for t in g) >= need:
                    return True
    return False


def classify(g, rows):
    if delayed_copy(g, rows):
        return CLASSES[0]
    ici = median(np.diff(g))
    if ici < BUZZ:
        return CLASSES[1]
    if ici > SLOW:
        return CLASSES[2]
    return CLASSES[3]


def position(g, listed):
    """'0-2' or '2-4' if the first listed coda after g's last click is a wearer's, starting (0, 2] or (2, 4] s later."""
    starts = [c["s"] for c in listed]
    k = bisect_right(starts, g[-1])
    if k == len(listed) or listed[k]["spk"] != "W":
        return None
    dt = listed[k]["s"] - g[-1]
    return "0-2" if 0 < dt <= 2 else "2-4" if 2 < dt <= 4 else None


# ---------------------------------------------------------------- pulse structure

def strength(y, rate, t):
    """(strength, lag in s) of the click near t, or None at the recording's edge."""
    c, w, h = round(t * rate), round(PEAK * rate), round(HALF * rate)
    lo, hi = max(c - w, 0), min(c + w + 1, len(y))
    if lo >= hi:
        return None
    p = lo + int(np.argmax(np.abs(y[lo:hi])))
    if p - h < 0 or p + h + 1 > len(y):
        return None
    e = np.abs(hilbert(y[p - h:p + h + 1].astype(np.float64)))
    e = np.maximum(e - np.median(e), 0.0)
    den = float(e @ e)
    if den == 0:
        return None
    n = len(e)
    f = np.fft.rfft(e, 2 * n)
    ac = np.fft.irfft(f * np.conj(f), 2 * n)[:n]
    l0, l1 = round(LAGS[0] * rate), round(LAGS[1] * rate)
    k = int(np.argmax(ac[l0:l1 + 1]))
    return float(ac[l0 + k] / den), (l0 + k) / rate


def has_pulse(y, rate, clicks, offset, s0):
    lags = []
    for t in clicks:
        s = strength(y, rate, t + offset)
        if s is not None and s[0] >= s0:
            lags.append(s[1])
    if len(lags) < PULSE_N:
        return False
    m = median(lags)
    return sum(abs(x - m) <= PULSE_TOL for x in lags) >= PULSE_N


# ---------------------------------------------------------------- per clip

class Clip:
    def __init__(self, rga, rec, rows):
        self.rga, self.rec, self.name, self.tag = rga, rec, rec.name, rec.tag
        self.rows = [c for _, _, c in rows]                     # every annotated row, any voice
        self.other_rows = [c for f, _, c in rows if f is False]
        self.other_clicks = [t for c in self.other_rows for t in c]
        self.searched = rec.offset is not None and len(self.other_clicks) >= MIN_OTHER
        self.threshold = (float(np.percentile(rec.peaks(self.other_clicks, rec.offset), 10))
                          if self.searched else None)
        self._y = None

    @property
    def y(self):
        if self._y is None:
            self._y = self.rga.band(self.rec.path)[0]
        return self._y

    def pulse(self, clicks, s0):
        return has_pulse(self.y, self.rec.rate, clicks, self.rec.offset, s0)

    def groups(self, picks=None):
        keep, long_trains, _ = self.rec.loose(self.threshold, GAP, picks)
        return keep, long_trains

    def faint_half(self):
        coda = [c for c in self.other_rows if len(c) >= 3]
        lv = [median(self.rec.peaks(c, self.rec.offset)) for c in coda]
        if not lv:
            return [], []
        m = median(lv)
        return coda, [c for c, v in zip(coda, lv) if v < m]


def build(rga, t124, data):
    with contextlib.redirect_stdout(io.StringIO()):
        recs, _, sig = t124.read(data / "S04", voice=True)
    clips = []
    for name in rga.RECORDINGS:
        rows = rga.worksheet(data / "S04" / f"{name}.xls")
        clips.append(Clip(rga, rga.Recording(data, name, recs[name], rows, sig, True), rows))
    return recs, clips


def noise_s0(clips):
    """Per searched clip: 95th percentile of the strength at NOISE_N noise times (one generator, clips in order)."""
    rng = np.random.default_rng(SEED)
    out = {}
    for cl in clips:
        if not cl.searched:
            continue
        y, rate = cl.y, cl.rec.rate
        busy = np.sort(np.concatenate([cl.rec.picks(cl.threshold) + cl.rec.offset,
                                       np.asarray([t for c in cl.rows for t in c]) + cl.rec.offset]))
        vals, h = [], round((HALF + PEAK) * rate) + 1
        while len(vals) < NOISE_N:
            t = int(rng.integers(h, len(y) - h)) / rate
            k = np.searchsorted(busy, t)
            near = min(abs(t - busy[k]) if k < len(busy) else math.inf, abs(t - busy[k - 1]) if k else math.inf)
            if near < NOISE_AWAY:
                continue
            s = strength(y, rate, t)
            if s is not None:
                vals.append(s[0])
        out[cl.name] = float(np.percentile(vals, 95))
    return out


def inject(clips, recs):
    """Plant faint-half non-wearer codas so that they end g s before each wearer coda; count recoveries."""
    rng = random.Random(SEED)
    tally, skipped = Counter(), Counter()
    for cl in clips:
        if not cl.searched:
            continue
        _, donors = cl.faint_half()
        if not donors:
            skipped["clip without faint donors"] += 1
            continue
        donors = sorted(donors)
        y, rate, rec, off = cl.y, cl.rec.rate, cl.rec, cl.rec.offset
        listed = recs[cl.name]
        for coda in sorted(rec.wearer):
            w = coda[0]
            for g in GRID:
                donor = rng.choice(donors)
                start = (w - g) - (donor[-1] - donor[0])
                stop = w - g
                i0, i1 = round((donor[0] + off - PAD) * rate), round((donor[-1] + off + PAD) * rate)
                j0 = round((start + off - PAD) * rate)
                j1 = j0 + i1 - i0
                if rec.marked([start, stop]):
                    skipped["touches an annotated row"] += 1
                    continue
                if any(stop < c["s"] < w for c in listed):
                    skipped["a listed coda starts in between"] += 1
                    continue
                if start - COPY_MAX <= donor[0] <= start:
                    skipped["donor starts within 3 s before"] += 1
                    continue
                if min(i0, j0) < 0 or max(i1, j1) > len(y):
                    skipped["outside the recording"] += 1
                    continue
                saved = rec.env[j0:j1].copy()
                rec.env[j0:j1] = np.abs(y[j0:j1] + y[i0:i1])
                try:
                    picks = rec.picks(cl.threshold)
                finally:
                    rec.env[j0:j1] = saved
                found = any(f[0] <= stop + PAD and f[-1] >= start - PAD and classify(f, cl.rows) == CLASSES[3]
                            and position(f, listed) == "0-2" for f in cl.groups(picks)[0])
                tally[g, "n"] += 1
                tally[g, "found"] += found
    return tally, skipped


# ---------------------------------------------------------------- statistics

def augmented(recs, added):
    return {name: sorted(codas + [{"s": g[0], "d": g[-1] - g[0], "spk": "O", "date": name[:6]}
                                  for g in added.get(name, [])], key=lambda c: c["s"]) for name, codas in recs.items()}


def oe_interval(t124, recs, draws=BOOT, shuffle_seed=0, boot_seed=1):
    obs, exp = t124.per_recording(recs, shuffle_seed)
    O, E, observed = t124.ratio(obs, exp, t124.FILES, "W")
    rng = random.Random(boot_seed)
    vals = []
    for _ in range(draws):
        pick = [rng.choice(t124.FILES) for _ in t124.FILES]
        vals.append(t124.ratio(obs, exp, pick, "W")[2])
    vals = sorted(x for x in vals if x == x)
    return O, E, observed, vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def seeds(data, rga, t124):
    """Post hoc, after scoring: the primary under T-124's shuffle seeds 0-9 and bootstrap seeds 1-10."""
    recs, clips = build(rga, t124, data)
    possible = {n: [g for g, c, _ in gs if c == CLASSES[3]] for n, gs in candidates(clips, recs).items()}
    for label, added in (("annotated only", {}), ("possible codas added", possible)):
        aug = augmented(recs, added)
        for kind, runs in (("shuffle seed", [dict(shuffle_seed=s) for s in range(10)]),
                           ("bootstrap seed", [dict(boot_seed=s) for s in range(1, 11)])):
            res = [oe_interval(t124, aug, **kw) for kw in runs]
            print(f"POST HOC {label}, {kind} varied: O/E " + ", ".join(f"{r[2]:.6f}" for r in res))
            print(f"   upper ends " + ", ".join(f"{r[4]:.6f}" for r in res)
                  + f"; below 1 in {sum(r[4] < 1 for r in res)} of {len(res)}")


PAIR = ("sw140a_Coda_15", "sw140b_Coda_19")


def paired(data, rga, t124):
    """Addendum (faint-groups-paired-plan.md): which possible codas of sw140a_Coda_15 also arrive on sw140b_Coda_19."""
    from scipy.signal import find_peaks
    entries = Path(__file__).with_name("sensor-shape.sha256").read_text().split()
    digests = dict(zip(entries[1::2], entries[0::2]))
    for suffix in ("xls", "flac"):
        rga.verify(data / "S04" / f"{PAIR[1]}.{suffix}", digests[f"{PAIR[1]}.{suffix}"])
    recs, clips = build(rga, t124, data)
    cl = next(c for c in clips if c.name == PAIR[0])
    rows_a = [(f, c) for f, _, c in rga.worksheet(data / "S04" / f"{PAIR[0]}.xls") if f is not None]
    rows_b = [(f, c) for f, _, c in rga.worksheet(data / "S04" / f"{PAIR[1]}.xls") if f is not None]
    links = [cb[0] - ca[0] for _, ca in rows_a for _, cb in rows_b if len(ca) == len(cb) >= 3
             and all(abs((y - x) - (v - u)) <= 0.002 for x, y, u, v in zip(ca, ca[1:], cb, cb[1:]))]
    mode = Counter(round(d) for d in links).most_common(1)[0][0]
    links = [d for d in links if abs(d - mode) <= 3]
    s = median(links)
    lo = max(min(c[0] for _, c in rows_a), min(c[0] for _, c in rows_b) - s)
    hi = min(max(c[-1] for _, c in rows_a), max(c[-1] for _, c in rows_b) - s)
    env, maxed, rate = rga.envelope(data / "S04" / f"{PAIR[1]}.flac")
    other_b = [t for f, c in rows_b if f is False for t in c]
    thr = float(np.percentile(maxed[np.round(np.asarray(other_b) * rate).astype(int)], 10))
    picks = np.sort(find_peaks(env, height=thr, distance=round(rga.SPACING * rate))[0] / rate)
    print(f"ADDENDUM {PAIR[0]} / {PAIR[1]}: {len(links)} shared codas, shift {s:.6f} s, overlap {lo:.3f} to {hi:.3f} s; "
          f"sw140b threshold {thr:.6f} (alignment offset 0 assumed), picks {len(picks)}")

    def best(clicks):
        top = 0
        for step in range(-100, 101):
            d = s + step / 10000
            k = np.searchsorted(picks, np.asarray(clicks) + d)
            near = [min(abs(picks[j] - (t + d)) if j < len(picks) else math.inf,
                        abs(picks[j - 1] - (t + d)) if j else math.inf) for j, t in zip(k, clicks)]
            top = max(top, sum(x <= 0.002 for x in near))
        return top

    def heard(clicks):
        return best(clicks) >= max(3, len(clicks) - 1)
    inside = lambda c: lo <= c[0] and c[-1] <= hi
    cand = candidates(clips, recs)
    units = [(g, p) for g, c, p in cand[PAIR[0]] if c == CLASSES[3] and inside(g)]
    print("ADDENDUM units: first click s, clicks, position, best count, heard on both tags")
    out = {}
    for g, p in units:
        b = best(g)
        out[g[0]] = b >= max(3, len(g) - 1)
        print(f"  {g[0]:.4f} {len(g)} {p} {b} {'yes' if out[g[0]] else 'no'}")
    pos = [c for c in cl.other_rows if len(c) >= 3 and inside(c)]
    neg = [[t + m for t in g] for g, _ in units for m in (5, 7, 11, 13)]
    neg = [c for c in neg if inside(c) and not cl.rec.marked([c[0], c[-1]])]
    n_pos, n_neg = sum(map(heard, pos)), sum(map(heard, neg))
    print(f"ADDENDUM units heard {sum(out.values())}/{len(out)}; positive control {n_pos}/{len(pos)} "
          f"({n_pos / len(pos):.6f}); negative control {n_neg}/{len(neg)} ({n_neg / len(neg) if neg else math.nan:.6f})")
    informative = n_pos / len(pos) >= 0.8
    one_tag = []
    for g, p in units:
        if p == "0-2":
            verdict = ("two-tag" if out[g[0]] else "one-tag only") if informative else "not informative"
            print(f"ADDENDUM 0-2 s group at {g[0]:.4f}: {verdict}")
            if informative and not out[g[0]]:
                one_tag.append(g[0])
    possible = {n: [g for g, c, _ in gs if c == CLASSES[3] and not (n == PAIR[0] and g[0] in one_tag)]
                for n, gs in cand.items()}
    show_oe(rga, t124, augmented(recs, possible), "ADDENDUM, EXPLORATORY: possible codas minus one-tag-only groups")


def show_oe(rga, t124, recs, label):
    O, E, oe, lo, hi = oe_interval(t124, recs)
    _, lo2, hi2 = rga.oe_with_interval(t124, recs)
    print(f"{label}: O {O}, E {E:.6f}, O/E {oe:.6f}; recording bootstrap {BOOT} draws {lo:.6f} to {hi:.6f} "
          f"(2,000 draws {lo2:.6f} to {hi2:.6f})")
    return hi


def t738_model(data, added, label):
    m, oc = load_t738(data)
    rows, sample, clip_of = m.worksheets(oc, data / "S04")
    flagged = oc.flag_duplicates(rows, m.DATES)               # reading 4: flags from annotated rows only
    for name in sorted(added):
        tag, clip = name[:6], int(name.rsplit("_", 1)[1])
        for g in added[name]:
            times = [round(Fraction(repr(float(t))), 12) for t in g]
            row = m.make(oc, len(rows) + 1, tag, clip, times, 0, None)
            rows.append(row)
            sample.append(row)
            clip_of[row["line"]] = (tag, clip)
    ivs, _, ctx = oc.build(sample, m.DATES, flagged, censor_flags=True)
    oth = {t: oc.ends_index(c["group"]) for t, c in ctx.items()}
    own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"] and r["line"] not in flagged)
           for t, c in ctx.items()}
    m.report(oc, label, ivs, clip_of, lambda iv: oc.design(iv, oc.risk_sets(iv), oth, own), oc.FULL)


# ---------------------------------------------------------------- modes

def candidates(clips, recs):
    out = {}
    for cl in clips:
        if cl.searched:
            keep, long_trains = cl.groups()
            out[cl.name] = [(g, classify(g, cl.rows), position(g, recs[cl.name])) for g in keep]
            cl.long_trains = long_trains
    return out


def pulse_report(clips, s0):
    hit = Counter()
    for cl in clips:
        if cl.name not in s0:
            continue
        coda, faint = cl.faint_half()
        for c in coda:
            ok = cl.pulse(c, s0[cl.name])
            hit["all", "n"] += 1
            hit["all", "ok"] += ok
            if any(c is f for f in faint):
                hit["faint", "n"] += 1
                hit["faint", "ok"] += ok
    return hit


def gate(data, rga, t124):
    recs, clips = build(rga, t124, data)
    print(f"clips {len(clips)}; aligned with offsets "
          f"{ {cl.name: cl.rec.offset for cl in clips if cl.rec.offset} or 'none'}; "
          f"dropped {[cl.name for cl in clips if cl.rec.offset is None] or 'none'}")
    cand = candidates(clips, recs)
    s0 = noise_s0(clips)
    total, cls = 0, Counter()
    for cl in clips:
        if not cl.searched:
            print(f"  {cl.name}: not searched ({len(cl.other_clicks)} annotated non-wearer clicks)")
            continue
        picks = cl.rec.picks(cl.threshold)
        gs = cand[cl.name]
        total += len(gs)
        cls.update(c for _, c, _ in gs)
        npulse = sum(cl.pulse(g, s0[cl.name]) for g, c, _ in gs if c == CLASSES[3])
        print(f"  {cl.name}: threshold {cl.threshold:.6f}, picks {len(picks)}, candidates {len(gs)}, "
              f"long trains {cl.long_trains}, s0 {s0[cl.name]:.6f}, possible codas with pulse structure {npulse}")
    print(f"searched clips {len(cand)}; candidates {total}: " + ", ".join(f"{c} {cls[c]}" for c in CLASSES))
    hit = pulse_report(clips, s0)
    for key in ("all", "faint"):
        n, ok = hit[key, "n"], hit[key, "ok"]
        print(f"pulse recall on annotated non-wearer codas ({key}): {ok}/{n} ({ok / n:.6f})")
    faint_recall = hit["faint", "ok"] / hit["faint", "n"]
    print(f"pulse result {'used' if faint_recall >= PULSE_RECALL else 'not used'} "
          f"(faint-half recall {faint_recall:.6f}, needs >= {PULSE_RECALL})")
    tally, skipped = inject(clips, recs)
    print("injection skips: " + ", ".join(f"{k} {v}" for k, v in sorted(skipped.items())))
    n_all = f_all = 0
    for g in GRID:
        n, f = tally[g, "n"], tally[g, "found"]
        n_all, f_all = n_all + n, f_all + f
        print(f"  planted {g} s before a wearer coda: {f}/{n} recovered ({f / n:.6f})")
    print(f"injection recovery overall: {f_all}/{n_all} ({f_all / n_all:.6f})")
    return recs, clips, cand, s0, faint_recall, f_all / n_all


def score(data, rga, t124):
    recs, clips, cand, s0, faint_recall, recovery = gate(data, rga, t124)
    print("== Score")
    byname = {cl.name: cl for cl in clips}
    pos = Counter()
    for name, gs in cand.items():
        for g, c, p in gs:
            pos[c, p] += 1
            pos["all", p] += 1
    for c in (*CLASSES, "all"):
        print(f"  {c}: 0-2 s {pos[c, '0-2']}, 2-4 s {pos[c, '2-4']}, no position {pos[c, None]}")
    print("cases at 0-2 s and 2-4 s: clip, first click s, clicks, median ICI s, class, position, pulse structure")
    for name, gs in cand.items():
        cl = byname[name]
        for g, c, p in gs:
            if p is not None:
                pu = cl.pulse(g, s0[name])
                print(f"  {name} {g[0]:.4f} {len(g)} {median(np.diff(g)):.4f} {c} {p} {'yes' if pu else 'no'}")
    base_hi = show_oe(rga, t124, recs, "T-124 statistic, annotated codas only")
    possible = {n: [g for g, c, _ in gs if c == CLASSES[3]] for n, gs in cand.items()}
    hi = show_oe(rga, t124, augmented(recs, possible), "PRIMARY: possible codas added")
    show_oe(rga, t124, augmented(recs, {n: [g for g, _, _ in gs] for n, gs in cand.items()}),
            "secondary: every candidate added")
    pulsed = {n: [g for g in gs if byname[n].pulse(g, s0[n])] for n, gs in possible.items()}
    show_oe(rga, t124, augmented(recs, pulsed), "secondary: possible codas with pulse structure added"
            + ("" if faint_recall >= PULSE_RECALL else " (pulse result not used)"))
    t738_model(data, {}, "T-738 frozen model, annotated codas only")
    t738_model(data, possible, "secondary: T-738 frozen model, possible codas added")
    if hi >= 1:
        verdict = "faint groups could explain the 2018 shortage"
    elif recovery >= 0.8:
        verdict = "faint groups do not explain the 2018 shortage"
    else:
        verdict = "not informative (injection recovery below 0.8)"
    print(f"baseline upper end {base_hi:.6f}; primary upper end {hi:.6f}; recovery {recovery:.6f}")
    print(f"DECISION: {verdict}")


def self_test():
    row = [10.0, 10.2, 10.45, 10.9]
    echo = [t + 0.7 for t in row]
    assert delayed_copy(echo, [row]) and delayed_copy(echo[1:], [row])
    assert delayed_copy([echo[0], echo[1] + 0.0005, echo[2], echo[3] + 0.01], [row])        # n - 1 of 4 match
    assert not delayed_copy([echo[0], echo[1] + 0.01, echo[2], echo[3] + 0.01], [row])
    assert not delayed_copy([t + 3.5 for t in row], [row])                                  # too late
    assert classify([1.0, 1.03, 1.06, 1.09], []) == "buzz-like"
    assert classify([1.0, 1.6, 2.2, 2.8], []) == "slow train"
    assert classify([1.0, 1.2, 1.4], []) == "possible coda"
    listed = [{"s": 5.0, "spk": "W"}, {"s": 9.0, "spk": "O"}, {"s": 12.5, "spk": "W"}]
    assert position([3.0, 3.2, 3.4], listed) == "0-2"
    assert position([1.0, 1.2, 1.3], listed) == "2-4"
    assert position([6.0, 6.2, 6.3], listed) is None and position([13.0, 13.2, 13.4], listed) is None
    assert position([7.0, 7.2, 7.5], listed) is None                                         # next listed is not W
    rate = 60000
    y = np.random.default_rng(1).normal(0, 0.01, rate)
    t = np.arange(48) / rate
    pulse = np.sin(2 * np.pi * 12000 * t) * np.hanning(48)
    for k, a in ((30000, 1.0), (30000 + 240, 0.6)):                                         # P0 and P1, 4 ms apart
        y[k:k + 48] += a * pulse
    s, lag = strength(y, rate, 30000 / rate)
    assert abs(lag - 0.004) <= 0.0001 and s > 0.2, (s, lag)
    y1 = np.random.default_rng(2).normal(0, 0.01, rate)
    y1[30000:30048] += pulse
    assert strength(y1, rate, 30000 / rate)[0] < s / 2
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_dir", type=Path, nargs="?")
    mode = parser.add_mutually_exclusive_group(required=True)
    for m in ("--test", "--gate", "--score", "--seeds", "--paired"):
        mode.add_argument(m, action="store_true")
    args = parser.parse_args()
    if args.test:
        return self_test()
    if args.data_dir is None:
        parser.error("DATA_DIR is required unless using --test")
    rga, t124 = load(args.data_dir)
    if args.gate:
        gate(args.data_dir, rga, t124)
    elif args.paired:
        paired(args.data_dir, rga, t124)
    elif args.seeds:
        seeds(args.data_dir, rga, t124)
    else:
        score(args.data_dir, rga, t124)


if __name__ == "__main__":
    main()
