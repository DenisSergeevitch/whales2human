"""Inter-pulse interval (IPI) from tag audio with a half/double guard and a confidence flag.

Implements Part 1 of experiments/audio-ipi-plan.md. Per click: anchor peak,
SNR, clipping, envelope pulses, envelope autocorrelation and power cepstrum.
Per coda: period chosen on the click-averaged autocorrelation with a
sub-multiple guard, sub-sample IPI per click near that period, coda median,
and a confident / low / abstain flag. No audio or table rows are written to
the repository; per-view output goes to --out (keep it outside the tree).

    python -I experiments/audio_ipi.py --self-test
    python -I experiments/audio_ipi.py --s04 "$D/S04" --s07 "$D/S07" \
        --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --out "$O"
"""
import argparse
import csv
import math
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

CFG = dict(
    band=(2000.0, 40000.0),   # Hz, upper edge capped at 0.45 fs
    pad=0.030,                # s of context filtered around each click
    search=0.002,             # s, anchor search around the mark
    win=(-0.006, 0.014),      # s, analysis window around the anchor
    noise=(-0.014, -0.007),   # s, noise window before the anchor
    pulse_rel=0.10,           # pulse threshold relative to the anchor envelope
    pulse_noise=4.0,          # pulse threshold relative to the noise median
    pulse_sep=0.0005,         # s, minimum spacing between listed pulses
    tau=(0.0010, 0.0080),     # s, autocorrelation and cepstrum range
    tau_top=(0.0012, 0.0080), # s, range for the top period
    guard_ratio=0.5,          # sub-multiple AC peak must reach this share of the top
    guard_odd=0.25,           # odd-tooth pulse energy relative to the top comb
    guard_tol=0.04,           # relative window for the sub-multiple peak
    refine=0.08,              # relative window for the per-click refinement
    min_snr_db=10.0,
    use_clipped=True,         # clipped clicks keep their pulse timing (development change, see plan addendum)
    min_r=0.2,
    comb_tol=0.00006,         # s, absolute tolerance of a comb tooth
    xcheck=0.00005,           # s, agreement of pulse spacing / cepstrum with the click IPI
    conf_agree=0.6,
    conf_mad=0.025,           # ms, about 1.5 samples at 60 kHz (development change, see plan addendum)
    conf_xcheck=0.5,
)

_SOS = {}


def bandpass(fs):
    if fs not in _SOS:
        hi = min(CFG["band"][1], 0.45 * fs)
        _SOS[fs] = butter(4, (CFG["band"][0], hi), btype="bandpass", fs=fs, output="sos")
    return _SOS[fs]


def parabolic(y, i):
    if 0 < i < len(y) - 1:
        a, b, c = y[i - 1], y[i], y[i + 1]
        den = a - 2 * b + c
        if den != 0:
            off = 0.5 * (a - c) / den
            if abs(off) <= 1:
                return i + off, b - 0.25 * (a - c) * off
    return float(i), float(y[i])


def local_max(y, lo, hi):
    """Index of the largest strict local maximum of y in [lo, hi], or None."""
    lo, hi = max(lo, 1), min(hi, len(y) - 2)
    best = None
    for i in range(lo, hi + 1):
        if y[i] >= y[i - 1] and y[i] > y[i + 1] and (best is None or y[i] > y[best]):
            best = i
    return best


# ---------------------------------------------------------------- per click

def click(x, fs, t):
    """Measure one click near mark time t (s) in the 1-D signal x. None if outside the file."""
    P = int(round(CFG["pad"] * fs))
    c = int(round(t * fs))
    if c - P < 0 or c + P > len(x):
        return None
    raw = x[c - P:c + P]
    seg = sosfiltfilt(bandpass(fs), raw)
    env = np.abs(hilbert(seg))
    s = int(round(CFG["search"] * fs))
    p = P - s + int(np.argmax(env[P - s:P + s + 1]))
    a, b = p + int(round(CFG["win"][0] * fs)), p + int(round(CFG["win"][1] * fs))
    na, nb = max(0, p + int(round(CFG["noise"][0] * fs))), max(0, p + int(round(CFG["noise"][1] * fs)))
    a, b = max(a, 0), min(b, len(env))
    noise = float(np.median(env[na:nb])) if nb - na > 10 else float(np.median(env))
    noise = max(noise, 1e-12)
    out = dict(time=t - CFG["pad"] + p / fs, snr_db=20 * math.log10(env[p] / noise), peak=float(env[p]))
    # clipping: samples at full scale, or a flat top of three equal extreme samples
    w = raw[a:b]
    m = float(np.max(np.abs(w)))
    near = np.abs(w) >= 0.999 * m
    run = best = 0
    for v in near:
        run = run + 1 if v else 0
        best = max(best, run)
    out["clipped"] = bool(m >= 0.995 or best >= 3)
    # pulses on the envelope (times relative to the anchor, s)
    e = env[a:b]
    h = max(CFG["pulse_rel"] * env[p], CFG["pulse_noise"] * noise)
    idx, _ = find_peaks(e, height=h, distance=max(1, int(CFG["pulse_sep"] * fs)))
    pulses = []
    for i in idx:
        pos, val = parabolic(e, int(i))
        pulses.append(((a + pos - p) / fs, float(val)))
    out["pulses"] = pulses
    # envelope autocorrelation (noise floor removed)
    e0 = np.clip(e - noise, 0, None)
    ac = np.correlate(e0, e0, mode="full")[len(e0) - 1:]
    ac = ac / ac[0] if ac[0] > 0 else ac
    nmax = int(CFG["tau"][1] * fs) + 2
    out["ac"] = ac[:nmax] if len(ac) >= nmax else np.pad(ac, (0, nmax - len(ac)))
    # power cepstrum of the windowed band-passed waveform, band bins only
    n = b - a
    nfft = 1 << int(math.ceil(math.log2(4 * n)))
    spec = np.abs(np.fft.rfft(seg[a:b] * np.hanning(n), nfft)) ** 2
    f = np.fft.rfftfreq(nfft, 1 / fs)
    band = (f >= CFG["band"][0]) & (f <= min(CFG["band"][1], 0.45 * fs))
    logp = np.log(spec + 1e-20 * spec.max() + 1e-30)
    logp = np.where(band, logp - logp[band].mean(), 0.0)
    cep = np.fft.irfft(logp) ** 2
    out["cep"] = cep[:nmax]
    # free pick: the click's own top AC peak
    k = local_max(out["ac"], int(CFG["tau_top"][0] * fs), int(CFG["tau_top"][1] * fs))
    out["free"] = parabolic(out["ac"], k)[0] / fs if k is not None else None
    return out


def comb_energy(pulses, tau, tol):
    """Pulse energy (excluding the anchor) on the comb k*tau anchored at 0."""
    on = 0.0
    for t, amp in pulses:
        if abs(t) < 1e-9 or abs(t) < tol:
            continue
        k = round(t / tau)
        if k != 0 and abs(t - k * tau) <= max(tol, 0.02 * abs(k) * tau):
            on += amp * amp
    return on


# ---------------------------------------------------------------- per coda

def coda(cues, fs, size):
    """Combine click measurements of one coda. Returns a dict with ipi (ms) and confidence."""
    found = [c for c in cues if c is not None]
    valid = [c for c in found if c["snr_db"] >= CFG["min_snr_db"] and (CFG["use_clipped"] or not c["clipped"])]
    out = dict(n_clicks=len(cues), n_found=len(found), n_ok=len(valid),
               n_clipped=sum(c["clipped"] for c in found), ipi=None, conf="abstain",
               tau1=None, guard=0, mad=None, agree=None, xcheck=None, n_valid=0,
               snr_db=float(np.median([c["snr_db"] for c in found])) if found else None)
    if len(valid) < 2:
        return out
    rbar = np.mean([c["ac"] for c in valid], axis=0)
    lo, hi = int(CFG["tau_top"][0] * fs), int(CFG["tau_top"][1] * fs)
    k1 = local_max(rbar, lo, hi)
    if k1 is None:
        return out
    tau1 = parabolic(rbar, k1)[0] / fs
    out["tau1"] = 1000 * tau1
    tau_c = tau1
    for m in (3, 2):   # prefer the smallest acceptable sub-multiple
        tm = tau1 / m
        if tm < CFG["tau"][0]:
            continue
        km = local_max(rbar, int(tm * (1 - CFG["guard_tol"]) * fs), int(math.ceil(tm * (1 + CFG["guard_tol"]) * fs)))
        if km is None or rbar[km] < CFG["guard_ratio"] * rbar[k1]:
            continue
        tm = parabolic(rbar, km)[0] / fs
        odd = [comb_energy(c["pulses"], tm, CFG["comb_tol"]) - comb_energy(c["pulses"], tau1, CFG["comb_tol"])
               for c in valid]
        top = [comb_energy(c["pulses"], tau1, CFG["comb_tol"]) for c in valid]
        ratio = np.median([o / t if t > 0 else (np.inf if o > 0 else 0.0) for o, t in zip(odd, top)])
        if ratio >= CFG["guard_odd"]:
            tau_c, out["guard"] = tm, m
            break
    # per-click refinement near the coda period
    ipis, xs = [], []
    for c in valid:
        k = local_max(c["ac"], int(tau_c * (1 - CFG["refine"]) * fs), int(math.ceil(tau_c * (1 + CFG["refine"]) * fs)))
        if k is None or c["ac"][k] < CFG["min_r"]:
            c["ipi"] = None
            continue
        c["ipi"] = parabolic(c["ac"], k)[0] / fs
        # cross-checks: pulse spacing on the comb and the cepstral peak
        teeth = sorted(t for t, _ in c["pulses"]
                       if abs(t - round(t / tau_c) * tau_c) <= max(CFG["comb_tol"], 0.02 * abs(round(t / tau_c)) * tau_c))
        sp = [b - a for a, b in zip(teeth, teeth[1:]) if abs((b - a) / tau_c - 1) <= CFG["refine"]]
        kc = int(np.argmax(c["cep"][int(tau_c * (1 - CFG["refine"]) * fs):int(math.ceil(tau_c * (1 + CFG["refine"]) * fs)) + 1]))
        kc += int(tau_c * (1 - CFG["refine"]) * fs)
        qc = parabolic(c["cep"], kc)[0] / fs
        ok_sp = bool(sp) and abs(np.median(sp) - c["ipi"]) <= CFG["xcheck"]
        ok_cep = abs(qc - c["ipi"]) <= CFG["xcheck"] and kc == local_max(c["cep"], kc - 1, kc + 1)
        c["spacing"], c["cepq"] = (float(np.median(sp)) if sp else None), qc
        ipis.append(c["ipi"])
        xs.append(ok_sp or ok_cep)
    out["n_valid"] = len(ipis)
    need = 2 if size <= 3 else 3
    if len(ipis) < 2:
        return out
    ipi = float(np.median(ipis))
    out["ipi"] = 1000 * ipi
    out["mad"] = 1000 * float(np.median(np.abs(np.array(ipis) - ipi)))
    frees = [c["free"] for c in valid if c["free"] is not None]
    hit = [any(abs(f / (ipi * r) - 1) <= CFG["refine"] for r in (0.5, 1.0, 2.0)) for f in frees]
    out["agree"] = float(np.mean(hit)) if hit else 0.0
    out["xcheck"] = float(np.mean(xs))
    ok = (len(ipis) >= need and out["agree"] >= CFG["conf_agree"] and out["mad"] <= CFG["conf_mad"]
          and out["xcheck"] >= CFG["conf_xcheck"])
    out["conf"] = "confident" if ok else "low"
    return out


def measure(x, fs, marks, size):
    cues = [click(x, fs, t) for t in marks]
    return cues, coda(cues, fs, size)


# ---------------------------------------------------------------- synthetic validation

def synth_coda(rng, fs, ipi, snr_db, kind, n_clicks=5):
    """A coda of clicks with known IPI (s). kind: clean, echo, extra, clip."""
    dur = 0.25 * n_clicks + 0.2
    x = np.zeros(int(dur * fs))
    marks = []
    fc = rng.uniform(8000, 15000)
    width = rng.uniform(0.00008, 0.0002)
    amps = [rng.uniform(0.15, 1.0), 1.0, rng.uniform(0.25, 0.6), rng.uniform(0.05, 0.25), rng.uniform(0.0, 0.1)]
    echo_d, echo_g = rng.uniform(0.0003, 0.004), rng.uniform(0.3, 0.8)
    extra_u, extra_a = rng.uniform(0.35, 0.65), rng.uniform(0.2, 0.5)
    tt = np.arange(-int(4 * width * fs), int(4 * width * fs) + 1) / fs
    for j in range(n_clicks):
        t0 = 0.1 + 0.2 * j + rng.uniform(0, 0.02)
        marks.append(t0 + ipi + rng.normal(0, 0.0003))   # mark near the strongest pulse (P1)
        g = 10 ** rng.normal(0, 0.1)
        comps = [(t0 + k * ipi * (1 + rng.normal(0, 0.002)), g * a) for k, a in enumerate(amps)]
        if kind == "extra":
            comps.append((t0 + extra_u * ipi, g * extra_a))
        if kind == "echo":
            comps += [(t + echo_d, -echo_g * a) for t, a in comps]
        for tc, a in comps:
            i = int(round(tc * fs))
            frac = tc * fs - i
            w = a * np.exp(-0.5 * ((tt - frac / fs) / width) ** 2) * np.cos(2 * np.pi * fc * (tt - frac / fs) + 0.3)
            x[i - len(tt) // 2:i - len(tt) // 2 + len(tt)] += w
    peak = np.max(np.abs(x))
    x = x / peak * 0.5
    sigma = 0.5 / 10 ** (snr_db / 20)
    x = x + rng.normal(0, sigma, len(x))
    if kind == "clip":
        lvl = 0.5 * rng.uniform(0.3, 0.7)
        x = np.clip(x, -lvl, lvl)
    return x, marks


def classify(est, true):
    r = est / true
    if abs(r - 1) <= 0.05:
        return "ok"
    if abs(r - 0.5) <= 0.05:
        return "half"
    if abs(r - 2) <= 0.1:
        return "double"
    return "other"


def self_test(n=150, seed=20261221, out=None):
    rng = np.random.default_rng(seed)
    rows = []
    for fs in (60000, 120000):
        for kind in ("clean", "echo", "extra", "clip"):
            for snr in (6, 10, 15, 25, 40):
                for _ in range(n // 5 if kind != "clean" else n):
                    ipi = rng.uniform(0.0015, 0.006)
                    x, marks = synth_coda(rng, fs, ipi, snr, kind)
                    _, r = measure(x, fs, marks, 5)
                    rows.append(dict(fs=fs, kind=kind, snr=snr, ipi=1000 * ipi, est=r["ipi"], conf=r["conf"],
                                     guard=r["guard"]))
    print("## Synthetic validation (coda level, 5 clicks)")
    print("fs      kind   snr  codas  confident  abstain  med|err| ms  p95|err| ms  gross among confident  gross among all valued")
    for fs in (60000, 120000):
        for kind in ("clean", "echo", "extra", "clip"):
            for snr in (6, 10, 15, 25, 40):
                g = [r for r in rows if r["fs"] == fs and r["kind"] == kind and r["snr"] == snr]
                conf = [r for r in g if r["conf"] == "confident"]
                val = [r for r in g if r["est"] is not None]
                err = [abs(r["est"] - r["ipi"]) for r in conf if classify(r["est"], r["ipi"]) == "ok"]
                gc = [classify(r["est"], r["ipi"]) for r in conf]
                ga = [classify(r["est"], r["ipi"]) for r in val]
                bad = lambda L: sum(1 for z in L if z != "ok")
                print(f"{fs:6d} {kind:6s} {snr:4d} {len(g):6d} {len(conf) / len(g):9.1%} "
                      f"{sum(r['est'] is None for r in g) / len(g):7.1%} "
                      f"{np.median(err) if err else float('nan'):11.4f} {np.percentile(err, 95) if err else float('nan'):11.4f} "
                      f"{bad(gc):3d}/{len(gc):<3d} {', '.join(f'{k} {v}' for k, v in sorted(_count(gc).items()) if k != 'ok'):18s} "
                      f"{bad(ga):3d}/{len(ga):<3d}")
    if out:
        with open(Path(out) / "synthetic.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    return rows


def _count(seq):
    d = {}
    for s in seq:
        d[s] = d.get(s, 0) + 1
    return d


# ---------------------------------------------------------------- real data

def sequence_map(folder, rows):
    """Clips 1204-1422 in order = S19A lines 2-219 ordered by (REC first appearance, Whale, line),
    with one clip lacking a row (found as the clip whose length breaks the chain). Each pair is
    checked against Duration within two samples (clip length = Duration + 1 s of padding)."""
    import soundfile as sf
    first = {}
    for i, r in enumerate(rows[:218]):
        first.setdefault(r["REC"], i)
    order = sorted(range(2, 220), key=lambda ln: (first[rows[ln - 2]["REC"]], int(rows[ln - 2]["Whale"]), ln))
    pairs, j = [], 0
    for c in range(1204, 1423):
        info = sf.info(Path(folder) / f"{c}.wav")
        ok = j < len(order) and abs(info.frames / info.samplerate - 1.0
                                    - float(rows[order[j] - 2]["Duration"])) <= 2.0 / info.samplerate
        pairs.append((c, order[j] if ok else None))
        j += ok
    if j != len(order) or sum(ln is None for _, ln in pairs) != 1:
        raise SystemExit("S07 sequence join does not hold")
    return pairs


def map_s07(folder, rows, mapfile):
    """S07 views from a clip -> S19A line map (header = line 1; 'sequence' builds it); each entry re-verified by length."""
    import soundfile as sf
    views, bad = [], 0
    if mapfile == "sequence":
        pairs = sequence_map(folder, rows)
    else:
        with open(mapfile, newline="") as f:
            pairs = [(int(m["clip"]), int(m["s19a_line"]) if m.get("s19a_line") else None) for m in csv.DictReader(f)]
    for c, line in pairs:
        if line is None:
            continue
        r = rows[line - 2]
        path = Path(folder) / f"{c}.wav"
        info = sf.info(path)
        if abs(info.frames / info.samplerate - 1.0 - float(r["Duration"])) > 2.0 / info.samplerate:
            bad += 1
            continue
        n = int(r["nClicks"])
        gaps = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
        ipis = [float(r[f"IPI{k}"]) for k in range(1, min(n, 40) + 1)]
        ipis = [x if 0 < x < 100 else None for x in ipis]
        valid = [x for x in ipis if x is not None]
        views.append(dict(tag=r["Tag"], date="2015-03-02", file=path, key=f"S19A:{line}:clip{c}",
                          focal=int(float(r["Focal"])) if r["Focal"] not in ("", None) else None,
                          size=n, table_ipi=float(np.median(valid)) if valid else None,
                          clicks=list(0.5 + np.cumsum([0.0] + gaps)), click_ipi=ipis, rec=r["REC"],
                          source="S07"))
    if bad:
        raise SystemExit(f"S07 map: {bad} entries fail the length check")
    return views


def load_views(s04, s07, s19a, s07_map=None):
    """S04 worksheet rows and S07 stereo clips joined to S19A (click-confirmed as in caller_audio, or by a map)."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import caller_audio as ca   # same folder; reuses the join and its click check
    ca.verify_s04(s04)
    rows = ca.read_s19a(s19a)
    v04 = ca.read_s04(s04)
    for v in v04:
        v["source"] = "S04"
    if s07_map:
        return v04 + map_s07(s07, rows, s07_map)
    v07, _ = ca.join_s07(s07, rows)
    ca.measure_views(v07)
    for v in v07:
        v["shift"] = 0.0
        v["source"] = "S07"
    ca.join_check(v07)
    v07 = [v for v in v07 if v["join_ok"]]
    for v in v07:
        del v["cues"]
    return v04 + v07


def measure_all(views):
    import soundfile as sf
    by_file = {}
    for v in views:
        by_file.setdefault(v["file"], []).append(v)
    for path, group in by_file.items():
        x, fs = sf.read(path, always_2d=True)
        x = x[:, 0].astype(np.float64)
        for v in group:
            v["fs"] = fs
            cues, r = measure(x, fs, v["clicks"], v["size"])
            v["cues"], v["res"] = cues, r


def stability(views, label):
    vs = [v for v in views if v["res"]["ipi"] is not None]
    print(f"\n## Label-free stability · {label} (views {len(views)}, with IPI {len(vs)})")
    for conf in ("confident", "low"):
        g = [v["res"] for v in vs if v["res"]["conf"] == conf]
        if g:
            print(f"  {conf}: {len(g)} views ({len(g) / len(views):.1%}); click MAD median {np.median([r['mad'] for r in g]):.4f} ms, "
                  f"p90 {np.percentile([r['mad'] for r in g], 90):.4f}; free-pick agreement median {np.median([r['agree'] for r in g]):.2f}; "
                  f"cross-check median {np.median([r['xcheck'] for r in g]):.2f}; guard used {sum(r['guard'] > 0 for r in g)}")
    print(f"  abstain: {sum(v['res']['conf'] == 'abstain' for v in views)}; views with clipped clicks "
          f"{sum(v['res']['n_clipped'] > 0 for v in views)}")


def write_views(views, out):
    keys = ("key", "source", "tag", "date", "focal", "size", "fs", "n_found", "n_ok", "n_valid", "n_clipped",
            "snr_db", "tau1", "guard", "ipi", "mad", "agree", "xcheck", "conf", "table_ipi")
    with open(Path(out) / "views.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for v in views:
            r = v["res"]
            w.writerow([v.get(k, r.get(k)) if k in v else r.get(k) for k in keys])
    with open(Path(out) / "clicks.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("key", "click", "mark", "time", "snr_db", "clipped", "free_ms", "ipi_ms", "spacing_ms", "cep_ms",
                    "table_click_ipi"))
        for v in views:
            tab = v.get("click_ipi") or [None] * len(v["cues"])
            for i, (c, t) in enumerate(zip(v["cues"], v["clicks"])):
                if c is None:
                    w.writerow((v["key"], i, t, "", "", "", "", "", "", "", tab[i] if i < len(tab) else ""))
                    continue
                g = lambda k: "" if c.get(k) is None else f"{1000 * c[k]:.5f}"
                w.writerow((v["key"], i, f"{t:.6f}", f"{c['time']:.6f}", f"{c['snr_db']:.2f}", int(c["clipped"]),
                            g("free"), g("ipi"), g("spacing"), g("cepq"), tab[i] if i < len(tab) else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--s04")
    ap.add_argument("--s07")
    ap.add_argument("--s19a")
    ap.add_argument("--out", help="folder for per-view output (outside the repository)")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--s07-map", help="'sequence' (sequence join of the 218 stereo clips) or a clip,s19a_line CSV; default: duration join + click check")
    ap.add_argument("--unflagged-only", action="store_true",
                    help="development mode: measure only the S04 rows with an empty focal column")
    a = ap.parse_args()
    if a.out:
        Path(a.out).mkdir(parents=True, exist_ok=True)
    if a.self_test:
        self_test(out=a.out)
        return
    views = load_views(a.s04, a.s07, a.s19a, a.s07_map)
    if a.unflagged_only:
        views = [v for v in views if v["source"] == "S04" and v["focal"] is None]
    measure_all(views)
    for src in ("S04", "S07"):
        g = [v for v in views if v["source"] == src]
        if not g:
            continue
        stability(g, f"{src} all")
        for f in (1, 0, None):
            h = [v for v in g if v["focal"] == f]
            if h:
                stability(h, f"{src} focal={f}")
    if a.out:
        write_views(views, a.out)


if __name__ == "__main__":
    main()
