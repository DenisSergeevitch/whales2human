"""Caller attribution from raw tag audio: wearer or another whale, per coda view.

Implements experiments/caller-audio-plan.md. Reads S04 (Gubnitsky et al.
FLAC + worksheets), the 120 kHz stereo clips of S07 (DSWP/WhAM) and the
S19A table, measures level, inter-pulse interval (IPI), spectral centroid
and stereo lag from the waveform, and scores a leave-one-date-out logistic
rule against the table-IPI baseline. No audio or table rows are written,
only aggregate numbers (and optional per-view features to --out, kept
outside the repository).

    python -I experiments/caller_audio.py --s04 "$D/S04" --s07 "$D/S07" \
        --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" [--exploratory]
"""
import argparse
import bisect
import csv
import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, hilbert, sosfiltfilt

HERE = Path(__file__).resolve().parent
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S07_DIGEST = "69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea"
DATES = {"sw140a": "2018-05-20", "sw140b": "2018-05-20", "sw143a": "2018-05-23",
         "sw061b": "2015-03-02"}
BAND = (2000, 24000)
PAD = 0.05          # s of context filtered around each click
SEARCH = 0.002      # s, locate the click peak within this of the mark
IPI_LAGS = (0.0015, 0.0055)
IPI_MIN_R = 0.2
LAG_MAX = 0.0002    # s, stereo lag search
LAMBDA = 1.0
ABSTAIN = (0.2, 0.8)


# ---------------------------------------------------------------- inputs

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_s04(folder):
    want = {}
    for name in ("may-audio.sha256", "sensor-shape.sha256", "inputs.sha256"):
        for line in (HERE / name).read_text().splitlines():
            digest, _, rel = line.partition("  ")
            base = rel.split("/")[-1]
            if base.startswith("sw14") and (rel.startswith("S04/") or "/" not in rel):
                want[base] = digest
    files = sorted(p for p in Path(folder).iterdir() if p.suffix in (".flac", ".xls"))
    bad = [p.name for p in files if p.name in want and sha256(p) != want[p.name]]
    unknown = [p.name for p in files if p.name not in want]
    if bad:
        raise SystemExit(f"S04 checksum mismatch: {bad}")
    return len(files) - len(unknown), unknown


def verify_s07(folder):
    h = hashlib.sha256()
    for i in range(1, 1502):
        h.update(bytes.fromhex(sha256(Path(folder) / f"{i}.wav")))
    if h.hexdigest() != S07_DIGEST:
        raise SystemExit("S07 inventory digest mismatch")


def read_s04(folder):
    """One dict per worksheet row: tag, file, row, focal (None if blank), clicks."""
    views = []
    for xls in sorted(Path(folder).glob("sw14*_Coda_*.xls")):
        sheet = xlrd.open_workbook(xls).sheet_by_index(0)
        tag = xls.name.split("_")[0]
        for r in range(1, sheet.nrows):
            v = sheet.row_values(r)
            if v[0] == "":
                continue
            toa = [float(x) for x in v[4:] if x != ""]
            views.append(dict(
                tag=tag, date=DATES[tag], file=xls.with_suffix(".flac"), key=f"{xls.stem}:{r + 1}",
                focal=None if v[1] == "" else int(v[1]), size=int(v[0]),
                table_ipi=float(v[3]) if v[3] != "" else None, clicks=toa, click_ipi=None,
                intensity=float(v[2]) if v[2] != "" else None))
    return views


def read_s19a(path):
    if sha256(path) != S19A_SHA:
        raise SystemExit("S19A checksum mismatch")
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def join_s07(folder, rows, rate=120000, channels=2):
    """Join clips to S19A rows by clip length − 1 s = Duration (±2 samples). Default: stereo 120 kHz."""
    durs = sorted((float(r["Duration"]), i) for i, r in enumerate(rows))
    keys = [d for d, _ in durs]
    views, seen, counts = [], set(), Counter()
    for c in range(1, 1502):
        path = Path(folder) / f"{c}.wav"
        info = sf.info(path)
        if info.samplerate != rate or info.channels != channels:
            continue
        counts["clips"] += 1
        d, tol = info.frames / info.samplerate - 1.0, 2.0 / info.samplerate
        cand = [durs[k][1] for k in range(bisect.bisect_left(keys, d - tol),
                                          bisect.bisect_right(keys, d + tol))]
        if len(cand) != 1:
            counts["no_unique_join"] += 1
            continue
        i = cand[0]
        if i in seen:
            counts["duplicate_clip"] += 1
            continue
        seen.add(i)
        r = rows[i]
        n = int(r["nClicks"])
        gaps = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
        times = list(0.5 + np.cumsum([0.0] + gaps))
        ipis = [float(r[f"IPI{k}"]) for k in range(1, min(n, 40) + 1)]
        ipis = [x if 0 < x < 100 else None for x in ipis]
        valid = [x for x in ipis if x is not None]
        views.append(dict(
            tag=r["Tag"], date=DATES.get(r["Tag"], "?"), file=path, key=f"S19A:{i + 2}:clip{c}",
            focal=int(float(r["Focal"])) if r["Focal"] not in ("", None) else None,
            size=n, table_ipi=float(np.median(valid)) if valid else None,
            clicks=times, click_ipi=ipis, rec=r["REC"]))
    counts["joined_rows"] = len(views)
    return views, counts


# ---------------------------------------------------------------- waveform cues

_SOS = {}


def bandpass(fs):
    if fs not in _SOS:
        _SOS[fs] = butter(4, (BAND[0], min(BAND[1], 0.45 * fs)), btype="bandpass", fs=fs, output="sos")
    return _SOS[fs]


def parabolic(y, i):
    if 0 < i < len(y) - 1:
        a, b, c = y[i - 1], y[i], y[i + 1]
        den = a - 2 * b + c
        if den != 0:
            off = 0.5 * (a - c) / den
            return i + off, b - 0.25 * (a - c) * off
    return float(i), y[i]


def measure_click(x, fs, t, shift=0.0):
    """Locate the click near time t (s) and return its cues, or None outside the file."""
    t = t + shift
    lo, hi = int(round((t - PAD) * fs)), int(round((t + PAD) * fs))
    if lo < 0 or hi > x.shape[0]:
        return None
    seg = sosfiltfilt(bandpass(fs), x[lo:hi], axis=0)
    ch1 = seg[:, 0]
    env = np.abs(hilbert(ch1))
    c = int(round(PAD * fs))
    s = int(round(SEARCH * fs))
    p = c - s + int(np.argmax(env[c - s:c + s + 1]))
    out = dict(time=(lo + p) / fs, snr=env[p] / max(np.median(env), 1e-12),
               level=20 * math.log10(max(np.max(np.abs(ch1[p - int(.0005 * fs):p + int(.0005 * fs) + 1])), 1e-9)))
    # IPI: envelope autocorrelation
    a, b = p - int(.004 * fs), p + int(.012 * fs)
    e = env[a:b] - np.median(env[a:b])
    ac = np.correlate(e, e, mode="full")[len(e) - 1:]
    ac = ac / ac[0] if ac[0] > 0 else ac
    l0, l1 = int(IPI_LAGS[0] * fs), int(IPI_LAGS[1] * fs)
    k = l0 + int(np.argmax(ac[l0:l1 + 1]))
    pos, val = parabolic(ac, k)
    out["ipi"] = 1000 * pos / fs if val >= IPI_MIN_R and l0 < k < l1 else None
    out["ipi_r"] = float(val)
    # spectral centroid on raw samples, 2-20 kHz
    w0, n = p - int(.001 * fs), int(.004 * fs)
    frame = x[lo + w0:lo + w0 + n, 0] * np.hanning(n)
    spec = np.abs(np.fft.rfft(frame, 4 * n)) ** 2
    f = np.fft.rfftfreq(4 * n, 1 / fs)
    m = (f >= 2000) & (f <= 20000)
    out["centroid"] = float((f[m] * spec[m]).sum() / spec[m].sum() / 1000) if spec[m].sum() > 0 else None
    # stereo lag
    out["lag"] = None
    if seg.shape[1] == 2:
        r = int(.001 * fs)
        u, v = seg[p - r:p + r + 1, 0], seg[p - r:p + r + 1, 1]
        L = int(LAG_MAX * fs)
        cc = np.array([np.dot(u[L:-L], v[L + j:len(v) - L + j]) for j in range(-L, L + 1)])
        j = int(np.argmax(cc))
        if 0 < j < len(cc) - 1:
            out["lag"] = 1e6 * (parabolic(cc, j)[0] - L) / fs
    return out


def measure_views(views, shift=0.0):
    by_file = defaultdict(list)
    for v in views:
        by_file[v["file"]].append(v)
    for path, group in by_file.items():
        x, fs = sf.read(path, always_2d=True)
        x = x.astype(np.float64)
        for v in group:
            v["fs"], v["channels"] = fs, x.shape[1]
            v["cues"] = [measure_click(x, fs, t, shift) for t in v["clicks"]]


def summarize(v):
    cues = [c for c in v["cues"] if c is not None]
    ipis = [c["ipi"] for c in cues if c["ipi"] is not None]
    cents = [c["centroid"] for c in cues if c["centroid"] is not None]
    lags = [c["lag"] for c in cues if c["lag"] is not None]
    v["n_found"] = len(cues)
    v["level"] = float(np.median([c["level"] for c in cues])) if cues else None
    v["ipi"] = float(np.median(ipis)) if len(ipis) >= 2 else None
    v["n_ipi"] = len(ipis)
    v["centroid"] = float(np.median(cents)) if cents else None
    v["lag"] = float(np.median(lags)) if lags else None


def references(views):
    """Label-free wearer reference per tag: codas at or above the 75th level percentile."""
    refs = {}
    for tag in sorted({v["tag"] for v in views}):
        vs = [v for v in views if v["tag"] == tag and v["level"] is not None]
        q = np.percentile([v["level"] for v in vs], 75)
        top = [v for v in vs if v["level"] >= q]
        med = lambda key: float(np.median([v[key] for v in top if v[key] is not None])) \
            if any(v[key] is not None for v in top) else None
        lags = [v["lag"] for v in top if v["lag"] is not None]
        refs[tag] = dict(level=med("level"), ipi=med("ipi"), centroid=med("centroid"),
                         lag=med("lag"), n=len(top),
                         lag_mad=float(np.median(np.abs(np.array(lags) - np.median(lags)))) if lags else None)
    for v in views:
        r = refs[v["tag"]]
        v["f1"] = v["level"] - r["level"] if v["level"] is not None else None
        v["f2"] = abs(v["ipi"] - r["ipi"]) if v["ipi"] is not None and r["ipi"] is not None else None
        v["f3"] = v["centroid"] - r["centroid"] if v["centroid"] is not None else None
        v["f4"] = abs(v["lag"] - r["lag"]) if v["lag"] is not None and r["lag"] is not None else None
    return refs


# ---------------------------------------------------------------- models

def fit_logistic(X, y, lam=LAMBDA):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    w = np.zeros(Z.shape[1])
    pen = np.full(Z.shape[1], lam)
    pen[0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-Z @ w))
        g = Z.T @ (p - y) + pen * w
        H = (Z * (p * (1 - p))[:, None]).T @ Z + np.diag(pen)
        step = np.linalg.solve(H, g)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return dict(w=w, mu=mu, sd=sd)


def predict(m, X):
    Z = np.column_stack([np.ones(len(X)), (X - m["mu"]) / m["sd"]])
    return 1 / (1 + np.exp(-Z @ m["w"]))


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def scores(y, pred, prob=None):
    """pred: 1/0/None (abstain). Balanced accuracy over decided views."""
    y = np.asarray(y)
    dec = [i for i, p in enumerate(pred) if p is not None]
    out = dict(n=len(y), n_wearer=int(y.sum()), decided=len(dec), abstain=1 - len(dec) / len(y))
    if dec:
        yd, pd_ = y[dec], np.array([pred[i] for i in dec])
        out["acc"] = float((yd == pd_).mean())
        out["acc_ci"] = wilson(int((yd == pd_).sum()), len(dec))
        rec = [float((pd_[yd == c] == c).mean()) for c in (0, 1) if (yd == c).any()]
        out["bal"] = float(np.mean(rec))
        out["tp"], out["fn"] = int(((yd == 1) & (pd_ == 1)).sum()), int(((yd == 1) & (pd_ == 0)).sum())
        out["tn"], out["fp"] = int(((yd == 0) & (pd_ == 0)).sum()), int(((yd == 0) & (pd_ == 1)).sum())
    if prob is not None:
        p = np.asarray(prob)
        out["brier"] = float(((p - y) ** 2).mean())
        bins = np.minimum((p * 10).astype(int), 9)
        out["ece"] = float(sum(abs(p[bins == b].mean() - y[bins == b].mean()) * (bins == b).sum()
                               for b in range(10) if (bins == b).any()) / len(y))
    return out


def features(vs, keys):
    return np.array([[v[k] for k in keys] for v in vs], dtype=float)


def lodo(views):
    """Leave one date out. Returns per-date score dicts for A, B0, B1, B2, B3."""
    lab = [v for v in views if v["focal"] is not None and v["f1"] is not None and v["f3"] is not None]
    results = {}
    for date in sorted({v["date"] for v in lab}):
        tr = [v for v in lab if v["date"] != date]
        te = [v for v in lab if v["date"] == date]
        ytr = np.array([v["focal"] for v in tr], float)
        yte = [v["focal"] for v in te]
        full = [v for v in tr if v["f2"] is not None]
        m_full = fit_logistic(features(full, ("f1", "f2", "f3")), np.array([v["focal"] for v in full], float))
        m_red = fit_logistic(features(tr, ("f1", "f3")), ytr)
        m_lvl = fit_logistic(features(tr, ("f1",)), ytr)
        # predict every measurable view of the held-out date, labelled or not
        for v in views:
            if v["date"] != date or v["f1"] is None or v["f3"] is None:
                continue
            if v["f2"] is not None:
                v["p_wearer"] = float(predict(m_full, features([v], ("f1", "f2", "f3")))[0])
            else:
                v["p_wearer"] = float(predict(m_red, features([v], ("f1", "f3")))[0])
        probs = [v["p_wearer"] for v in te]
        decide = lambda p: None if ABSTAIN[0] < p < ABSTAIN[1] else int(p >= ABSTAIN[1])
        r = {}
        r["A"] = scores(yte, [decide(p) for p in probs], probs)
        r["A_noabstain"] = scores(yte, [int(p >= .5) for p in probs], probs)
        major = int(ytr.mean() >= .5)
        r["B0"] = scores(yte, [major] * len(te))
        sig = {}
        for tag in sorted({v["tag"] for v in te}):
            f = [v["table_ipi"] for v in te if v["tag"] == tag and v["focal"] == 1 and v["table_ipi"] is not None]
            sig[tag] = float(np.median(f)) if f else None
        r["B1"] = scores(yte, [None if v["table_ipi"] is None or sig[v["tag"]] is None
                              else int(abs(v["table_ipi"] - sig[v["tag"]]) <= .10) for v in te])
        r["B1_signature"] = sig
        r["B2"] = scores(yte, [None if v["f2"] is None else int(v["f2"] <= .10) for v in te])
        pl = predict(m_lvl, features(te, ("f1",)))
        r["B3"] = scores(yte, [int(p >= .5) for p in pl], pl)
        r["weights_full"] = dict(zip(("intercept", "f1", "f2", "f3"), m_full["w"].round(3).tolist()))
        r["weights_reduced"] = dict(zip(("intercept", "f1", "f3"), m_red["w"].round(3).tolist()))
        r["per_tag"] = {tag: scores([v["focal"] for v in te if v["tag"] == tag],
                                    [decide(v["p_wearer"]) for v in te if v["tag"] == tag],
                                    [v["p_wearer"] for v in te if v["tag"] == tag])
                        for tag in sorted({v["tag"] for v in te})}
        results[date] = r
    return results


# ---------------------------------------------------------------- reports

def fmt(s):
    if "acc" not in s:
        return f"n={s['n']} decided=0"
    t = (f"n={s['n']} (wearer {s['n_wearer']}) decided={s['decided']} abstain={s['abstain']:.1%} "
         f"acc={s['acc']:.3f} [{s['acc_ci'][0]:.3f},{s['acc_ci'][1]:.3f}] bal={s['bal']:.3f} "
         f"tp/fn/tn/fp={s['tp']}/{s['fn']}/{s['tn']}/{s['fp']}")
    if "brier" in s:
        t += f" brier={s['brier']:.3f} ece={s['ece']:.3f}"
    return t


def join_check(views):
    """S07 join check from the plan: ≥80 % of predicted clicks with a peak ≥6× median within ±1 ms."""
    out = Counter()
    for v in views:
        found = [c for c in v["cues"] if c is not None]
        hits = sum(1 for c, t in zip(v["cues"], v["clicks"])
                   if c is not None and c["snr"] >= 6 and abs(c["time"] - t - v.get("shift", 0)) <= .001)
        ok = len(found) > 0 and hits >= .8 * len(v["clicks"])
        v["join_ok"] = ok
        out["pass" if ok else "fail"] += 1
    return out


def table_audit(views, label):
    rows = []
    for v in views:
        if v["ipi"] is None or v["table_ipi"] is None:
            continue
        rows.append((v["focal"], v["ipi"] - v["table_ipi"], v))
    print(f"\n## Table audit · {label}")
    for f in (1, 0):
        d = np.array([x for g, x, _ in rows if g == f])
        if len(d):
            print(f"  focal={f}: views {len(d)}, within 0.10 ms {np.mean(np.abs(d) <= .10):.1%}, "
                  f"within 0.017 ms {np.mean(np.abs(d) <= .017):.1%}, median signed {np.median(d):+.4f} ms, "
                  f"MAD {np.median(np.abs(d - np.median(d))):.4f}")
    big = sorted(((abs(x), x, v) for _, x, v in rows if abs(x) > .25), key=lambda t: -t[0])
    print(f"  disagreements > 0.25 ms: {len(big)}")
    for _, x, v in big[:40]:
        print(f"    {v['key']} focal={v['focal']} audio={v['ipi']:.3f} table={v['table_ipi']:.3f} diff={x:+.3f}")
    clicks = []
    for v in views:
        if v.get("click_ipi"):
            for c, t in zip(v["cues"], v["click_ipi"]):
                if c is not None and c["ipi"] is not None and t is not None:
                    clicks.append((v["focal"], c["ipi"] - t))
    for f in (1, 0):
        d = np.array([x for g, x in clicks if g == f])
        if len(d):
            print(f"  per click focal={f}: clicks {len(d)}, within 0.017 ms {np.mean(np.abs(d) <= .017):.1%}, "
                  f"within 0.10 ms {np.mean(np.abs(d) <= .10):.1%}, median signed {np.median(d):+.4f} ms")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--s04")
    ap.add_argument("--s07")
    ap.add_argument("--s19a")
    ap.add_argument("--out", help="folder for per-view features (keep outside the repository)")
    ap.add_argument("--exploratory", action="store_true")
    ap.add_argument("--skip-verify", action="store_true", help="skip the slow S07 digest")
    ap.add_argument("--self-test", action="store_true", help="synthetic IPI control only, no data needed")
    ap.add_argument("--s07-join", choices=("checked", "duration", "sequence"), default="checked",
                    help="post hoc (added in review): 'checked' is the frozen duration join + click check; "
                         "'duration' keeps every unique duration join; 'sequence' uses the 218-clip sequence "
                         "join of audio_ipi.sequence_map. Only 'checked' gives the frozen verdict.")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return
    if not (a.s04 and a.s07 and a.s19a):
        ap.error("--s04, --s07 and --s19a are required unless --self-test is given")

    n_ok, unknown = verify_s04(a.s04)
    print(f"S04 files verified {n_ok}, not in manifests {unknown}")
    if not a.skip_verify:
        verify_s07(a.s07)
        print("S07 inventory digest verified")
    rows = read_s19a(a.s19a)

    s04 = read_s04(a.s04)
    s07, jc = join_s07(a.s07, rows)
    print(f"S04 views {len(s04)}; S07 stereo join {dict(jc)}")

    measure_views(s04)
    measure_views(s07)
    for v in s07:
        v["shift"] = 0.0
    check = join_check(s07)
    ctrl = [dict(v) for v in s07]
    measure_views(ctrl, shift=0.030)
    for v in ctrl:
        v["shift"] = 0.030
    check_ctrl = join_check(ctrl)
    print(f"S07 join check {dict(check)}; control +30 ms {dict(check_ctrl)}")
    s07_duration = s07
    if a.s07_join == "checked":
        s07 = [v for v in s07 if v["join_ok"]]
    elif a.s07_join == "duration":
        print(f"POST HOC · S07 duration join kept without the click check: {len(s07)} views")
    else:
        import sys
        sys.path.insert(0, str(HERE))
        import audio_ipi   # same folder; builds and length-verifies the 218-clip sequence join
        seq_keys = {v["key"].split(":clip")[1]: v["key"] for v in audio_ipi.map_s07(a.s07, rows, "sequence")}
        same = sum(seq_keys.get(v["key"].split(":clip")[1]) == v["key"] for v in s07)
        print(f"POST HOC · duration joins that agree with the sequence map: {same}/{len(s07)}")
        s07 = audio_ipi.map_s07(a.s07, rows, "sequence")
        measure_views(s07)
        for v in s07:
            v["shift"] = 0.0
        print(f"POST HOC · S07 sequence join: {len(s07)} views, click check {dict(join_check(s07))}; all kept")

    views = s04 + s07
    for v in views:
        summarize(v)
    refs = references(views)
    print("\n## Label-free wearer references (top-quartile level)")
    for tag, r in refs.items():
        print(f"  {tag}: n={r['n']} level={r['level']:.1f} dBFS ipi={r['ipi']} centroid={r['centroid']:.2f} kHz "
              f"lag={r['lag']} lag_mad={r['lag_mad']}")

    print("\n## Counts")
    for tag in sorted(refs):
        vs = [v for v in views if v["tag"] == tag]
        lab = [v for v in vs if v["focal"] is not None]
        print(f"  {tag} {DATES[tag]}: views {len(vs)} labelled {len(lab)} (wearer {sum(v['focal'] for v in lab)}) "
              f"clicks marked {sum(len(v['clicks']) for v in vs)} located {sum(v['n_found'] for v in vs)} "
              f"with IPI {sum(v['n_ipi'] for v in vs)}; views with audio IPI {sum(v['ipi'] is not None for v in vs)}")

    res = lodo(views)
    print("\n## Leave one date out")
    for date, r in res.items():
        print(f"\n### held out {date}")
        for k in ("A", "A_noabstain", "B0", "B1", "B2", "B3"):
            print(f"  {k:12s} {fmt(r[k])}")
        print(f"  B1 signatures {r['B1_signature']}")
        print(f"  weights full {r['weights_full']} reduced {r['weights_reduced']}")
        for tag, s in r["per_tag"].items():
            print(f"  A on {tag}: {fmt(s)}")

    table_audit(s07, "S07 clips vs S19A")
    table_audit(s04, "S04 audio vs worksheet IPI")
    if a.s07_join != "checked":
        print(f"\nPOST HOC · frozen rule applied to the {a.s07_join} join: {frozen_rule(res)}")

    if a.exploratory:
        exploratory(views, refs)
        after_score(views, rows, a.s07)
        review_checks(views, res)
        shift_sweep(s07_duration)

    if a.out:
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        keys = ("key", "tag", "date", "focal", "size", "n_found", "n_ipi", "level", "ipi", "table_ipi",
                "centroid", "lag", "f1", "f2", "f3", "f4", "p_wearer")
        with open(out / "views.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(keys)
            for v in views:
                w.writerow([v.get(k) for k in keys])


def exploratory(views, refs):
    print("\n## Exploratory · stereo lag on sw061b (fixed rule from the plan)")
    st = [v for v in views if v["tag"] == "sw061b" and v["focal"] is not None and v["f4"] is not None]
    r = refs["sw061b"]
    thr = max(3 * r["lag_mad"], 2.0)
    pred = [int(v["f4"] <= thr) for v in st]
    print(f"  reference lag {r['lag']:.2f} µs, MAD {r['lag_mad']:.2f}, threshold {thr:.2f} µs")
    print(f"  all: {fmt(scores([v['focal'] for v in st], pred))}")
    for rec in sorted({v['rec'] for v in st}):
        idx = [i for i, v in enumerate(st) if v["rec"] == rec]
        print(f"  {rec}: {fmt(scores([st[i]['focal'] for i in idx], [pred[i] for i in idx]))}")
    for f in (1, 0):
        lags = np.array([v["lag"] for v in st if v["focal"] == f])
        print(f"  focal={f}: lag median {np.median(lags):+.2f} µs, IQR {np.percentile(lags, 25):+.2f}..{np.percentile(lags, 75):+.2f}")

    print("\n## Exploratory · two tags on 20 May 2018 (rhythm links, level decides the nearer tag)")
    a_v = [v for v in views if v["tag"] == "sw140a" and len(v["clicks"]) >= 4]
    b_v = [v for v in views if v["tag"] == "sw140b" and len(v["clicks"]) >= 4]
    by_pair = defaultdict(list)
    for x in a_v:
        gx = np.diff(x["clicks"])
        for y in b_v:
            if len(y["clicks"]) != len(x["clicks"]):
                continue
            if np.all(np.abs(np.diff(y["clicks"]) - gx) <= .002):
                by_pair[(x["file"].name, y["file"].name)].append((y["clicks"][0] - x["clicks"][0], x, y))
    links = []
    for pair, cand in by_pair.items():
        sec = Counter(int(math.floor(o)) for o, _, _ in cand)
        s, n = sec.most_common(1)[0]
        if n < 3:
            continue
        good = [(o, x, y) for o, x, y in cand if int(math.floor(o)) == s]
        med = np.median([o for o, _, _ in good])
        good = [(o, x, y) for o, x, y in good if abs(o - med) <= .015]
        # unique in both directions
        ca, cb = Counter(id(x) for _, x, _ in good), Counter(id(y) for _, _, y in good)
        good = [(o, x, y) for o, x, y in good if ca[id(x)] == 1 and cb[id(y)] == 1]
        links += [(pair, o - med, x, y) for o, x, y in good]
        print(f"  {pair[0]} / {pair[1]}: {len(good)} links at offset ≈ {med:.3f} s")
    agree, rows = Counter(), []
    for pair, resid, x, y in links:
        near = "a" if x["f1"] > y["f1"] else "b"
        lab = {(1, 0): "a", (0, 1): "b", (1, 1): "both", (0, 0): "neither"}.get((x["focal"], y["focal"]), "unlabelled")
        tool = {(True, False): "a", (False, True): "b"}.get(
            (x.get("p_wearer", 0) >= .8, y.get("p_wearer", 0) >= .8), "unclear")
        agree[(lab, near)] += 1
        rows.append((pair, resid, x, y, near, lab, tool))
    print("  label credit × nearer-by-level counts:", dict(agree))
    for pair, resid, x, y, near, lab, tool in rows:
        print(f"    {x['key']} / {y['key']} resid {1000 * resid:+.2f} ms dL(a)={x['f1']:+.1f} dL(b)={y['f1']:+.1f} "
              f"ipi a={x['ipi']} b={y['ipi']} label={lab} nearer={near} tool={tool}")


# ---------------------------------------------------------------- added after the primary score

def auc(pos, neg):
    """Probability that a random positive exceeds a random negative (ties count half)."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return float("nan")
    gt = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(gt / (len(pos) * len(neg)))


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def after_score(views, rows, s07_folder):
    """Diagnostics chosen after seeing the primary score. They cannot change its verdict."""
    print("\n## After score · single-cue separation, AUC of P(focal cue > non-focal cue)")
    for tag in ("sw061b", "sw140a", "sw140b", "sw143a"):
        vs = [v for v in views if v["tag"] == tag and v["focal"] is not None]
        line = []
        for k in ("level", "f2", "f3", "f4"):
            pos = [v[k] for v in vs if v["focal"] == 1 and v[k] is not None]
            neg = [v[k] for v in vs if v["focal"] == 0 and v[k] is not None]
            if pos and neg:
                line.append(f"{k} {auc(pos, neg):.3f} ({len(pos)}/{len(neg)})")
        print(f"  {tag}: " + ", ".join(line))
    print("\n## After score · how much of the focal label is loudness? (S04 worksheets)")
    for tag in ("sw140a", "sw140b", "sw143a"):
        vs = [v for v in views if v["tag"] == tag and v["focal"] is not None and v["intensity"] is not None]
        ia = auc([v["intensity"] for v in vs if v["focal"] == 1], [v["intensity"] for v in vs if v["focal"] == 0])
        la = auc([v["level"] for v in vs if v["focal"] == 1], [v["level"] for v in vs if v["focal"] == 0])
        both = [v for v in vs if v["level"] is not None]
        rho = spearman([v["level"] for v in both], [v["intensity"] for v in both])
        print(f"  {tag}: AUC worksheet intensity {ia:.3f}, AUC audio level {la:.3f}, "
              f"Spearman(audio level, worksheet intensity) {rho:.3f}, views {len(vs)}")

    print("\n## After score · cross-tag timing on 20 May 2018 (located peaks, label-free)")
    a_v = [v for v in views if v["tag"] == "sw140a" and len(v["clicks"]) >= 4]
    b_v = [v for v in views if v["tag"] == "sw140b" and len(v["clicks"]) >= 4]
    for fa, fb in (("sw140a_Coda_15", "sw140b_Coda_19"), ("sw140a_Coda_16", "sw140b_Coda_21")):
        links = []
        for x in (v for v in a_v if v["file"].stem == fa):
            for y in (v for v in b_v if v["file"].stem == fb):
                if len(y["clicks"]) == len(x["clicks"]) and \
                        np.all(np.abs(np.diff(y["clicks"]) - np.diff(x["clicks"])) <= .002):
                    d = [cb["time"] - ca["time"] for ca, cb in zip(x["cues"], y["cues"]) if ca and cb]
                    links.append((x["clicks"][0], float(np.median(d)), x, y))
        sec = Counter(int(math.floor(o)) for _, o, _, _ in links).most_common(1)[0][0]
        links = [l for l in links if int(math.floor(l[1])) == sec]
        med = np.median([o for _, o, _, _ in links])
        links = sorted(l for l in links if abs(l[1] - med) <= .015)
        a_near = [o - med for _, o, x, y in links if x["f1"] > y["f1"]]
        b_near = [o - med for _, o, x, y in links if x["f1"] <= y["f1"]]
        print(f"  {fa}/{fb}: {len(links)} links; offset minus median, ms: louder on a "
              f"{sorted(round(1000 * float(o), 2) for o in a_near)}; louder on b {sorted(round(1000 * float(o), 2) for o in b_near)}; "
              f"P(a-side later than b-side) = {auc(a_near, b_near):.3f}")
        # local version: each link against its nearest neighbours in time of the other side
        wins = n = 0
        for i, (t, o, x, y) in enumerate(links):
            side = x["f1"] > y["f1"]
            others = [(abs(t2 - t), o2) for t2, o2, x2, y2 in links if (x2["f1"] > y2["f1"]) != side]
            if not others:
                continue
            o2 = min(others)[1]
            n += 1
            wins += (o > o2) if side else (o < o2)
        print(f"    nearest opposite-side neighbour in time: physics order holds in {wins}/{n} links")

    print("\n## After score · do the other DSWP formats join to S19A? (inventory)")
    for rate, ch in ((96000, 2), (48000, 2), (44100, 2), (44100, 1)):
        vs, jc = join_s07(s07_folder, rows, rate, ch)
        if not vs:
            print(f"  {rate} Hz × {ch}: {dict(jc)}")
            continue
        measure_views(vs)
        for v in vs:
            v["shift"] = 0.0
        ok = join_check(vs)
        ctrl = [dict(v) for v in vs]
        measure_views(ctrl, shift=0.030)
        for v in ctrl:
            v["shift"] = 0.030
        bad = join_check(ctrl)
        tags = Counter(v["tag"] for v in vs if v["join_ok"])
        print(f"  {rate} Hz × {ch}: {dict(jc)}; click check {dict(ok)}; +30 ms control {dict(bad)}; "
              f"passing tags {dict(tags)}")


# ---------------------------------------------------------------- added in review (post hoc)

def frozen_rule(res):
    """The plan's pass/fail rule, applied to any set of leave-one-date-out results."""
    beat_b0 = all(r["A"]["bal"] > r["B0"]["bal"] for r in res.values())
    beat_b1 = sum(r["A"]["bal"] > r["B1"]["bal"] for r in res.values())
    abst = [r["A"]["abstain"] for r in res.values()]
    ece = sum(r["A"]["ece"] <= .10 for r in res.values())
    if beat_b0 and beat_b1 >= 2 and max(abst) <= .30 and ece >= 2:
        return "pass"
    if beat_b1 < 2 or sum(x > .30 for x in abst) >= 2:
        return "fail"
    return "inconclusive"


def review_checks(views, res):
    """Requested by review after the score: level only at the tool's abstention, and accuracy per file."""
    lab = [v for v in views if v["focal"] is not None and v["f1"] is not None and v["f3"] is not None]
    decide = lambda p: None if ABSTAIN[0] < p < ABSTAIN[1] else int(p >= ABSTAIN[1])
    print("\n## Added in review · level only (B3) at the same abstention as the tool")
    for date in sorted(res):
        tr = [v for v in lab if v["date"] != date]
        te = [v for v in lab if v["date"] == date]
        y = [v["focal"] for v in te]
        m = fit_logistic(features(tr, ("f1",)), np.array([v["focal"] for v in tr], float))
        pl = predict(m, features(te, ("f1",)))
        band = scores(y, [decide(p) for p in pl])
        k = sum(decide(v["p_wearer"]) is None for v in te)
        keep = set(np.argsort(np.abs(pl - .5))[k:].tolist())
        same_n = scores(y, [int(p >= .5) if i in keep else None for i, p in enumerate(pl)])
        print(f"  {date}: tool bal {res[date]['A']['bal']:.3f} (abstain {res[date]['A']['abstain']:.1%}); "
              f"level, 0.2-0.8 band bal {band['bal']:.3f} (abstain {band['abstain']:.1%}); "
              f"level, abstaining on its own {k} least certain views bal {same_n['bal']:.3f}")
    print("\n## Added in review · tool accuracy per file (S04) or recording chunk (S07 REC), decided views")
    for date in sorted(res):
        groups = defaultdict(list)
        for v in (v for v in lab if v["date"] == date):
            groups[v.get("rec") or v["file"].stem].append(v)
        line, accs = [], []
        for g, vs in sorted(groups.items()):
            d = [v for v in vs if decide(v["p_wearer"]) is not None]
            ok = sum(decide(v["p_wearer"]) == v["focal"] for v in d)
            line.append(f"{g} {ok}/{len(d)} of {len(vs)}")
            if d:
                accs.append(ok / len(d))
        print(f"  {date}: {len(groups)} groups, accuracy min {min(accs):.2f} median {np.median(accs):.2f}")
        print("    " + "; ".join(line))
    print("\n## Added in review · clipped clicks (at least 2 raw samples >= 0.999 of full scale within 0.5 ms of the peak)")
    tally = Counter()
    by_file = defaultdict(list)
    for v in views:
        by_file[v["file"]].append(v)
    for path, group in by_file.items():
        x, fs = sf.read(path, always_2d=True)
        h = int(.0005 * fs)
        for v in group:
            hit = 0
            for c in v["cues"]:
                if c is None:
                    continue
                i = int(round(c["time"] * fs))
                k = int(np.sum(np.abs(x[max(i - h, 0):i + h + 1, 0]) >= 0.999) >= 2)
                tally[(v["tag"], v["focal"], "clicks")] += 1
                tally[(v["tag"], v["focal"], "clipped")] += k
                hit |= k
            tally[(v["tag"], v["focal"], "views")] += 1
            tally[(v["tag"], v["focal"], "views_clipped")] += hit
    for tag, f in sorted({k[:2] for k in tally}, key=str):
        n, k = tally[(tag, f, "clicks")], tally[(tag, f, "clipped")]
        nv, kv = tally[(tag, f, "views")], tally[(tag, f, "views_clipped")]
        print(f"  {tag} focal={f}: clicks {n}, clipped {k} ({k / max(n, 1):.1%}); views {nv}, with one {kv} ({kv / max(nv, 1):.1%})")


def shift_sweep(s07):
    """Added in review: the click check on the duration joins with all marks shifted earlier or later."""
    print("\n## Added in review · click check with shifted marks (duration joins)")
    for sh in (-0.030, -0.010, 0.010, 0.030):
        ctrl = [dict(v) for v in s07]
        measure_views(ctrl, shift=sh)
        for v in ctrl:
            v["shift"] = sh
        res = join_check(ctrl)
        foc = Counter(v["focal"] for v in ctrl if v["join_ok"])
        print(f"  {1000 * sh:+.0f} ms: {dict(res)}; passing by focal flag {dict(sorted(foc.items(), key=str))}")


def self_test(seed=1):
    """Synthetic positive control: three-pulse clicks with known IPI in noise."""
    rng = np.random.default_rng(seed)
    for fs in (60000, 120000):
        errs = []
        for ipi in np.linspace(2.0, 4.5, 26):
            x = rng.normal(0, .002, (int(.2 * fs), 2))
            t0 = .1
            for k, amp in enumerate((.3, 1.0, .4)):
                c = t0 + k * ipi / 1000
                n = np.arange(int(.0006 * fs))
                pulse = amp * np.sin(2 * np.pi * 12000 * n / fs) * np.hanning(len(n))
                i = int(round(c * fs))
                x[i:i + len(n), 0] += pulse
                x[i + 1:i + 1 + len(n), 1] += pulse
            m = measure_click(x, fs, t0 + ipi / 1000)
            errs.append(m["ipi"] - ipi if m["ipi"] is not None else np.nan)
        errs = np.array(errs)
        print(f"  {fs} Hz: IPI error median {np.nanmedian(errs):+.4f} ms, max |error| {np.nanmax(np.abs(errs)):.4f} ms, "
              f"missing {int(np.isnan(errs).sum())}/26")


if __name__ == "__main__":
    main()
