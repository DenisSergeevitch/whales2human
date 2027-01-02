"""Second implementation of the measurements of plan.md. measure.py LIST OUT ; LIST = virginia listed pilot north sperm"""
import csv, json, sys, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from scipy.ndimage import median_filter
from scipy.signal import butter, sosfiltfilt, find_peaks

S = os.environ["TICKS"].rstrip("/") + "/"; FS = 16000
BANDS = dict(a=((1500, 7600), (1800, 7400)), b=((500, 7600), (600, 7400)))      # filter, band of the spectrum that is read
F = np.fft.rfftfreq(1024, 1 / FS); STEP = 1 / (4096 * (F[1] - F[0])); Q = np.arange(4096) * STEP * 1e3; KEEP = Q < 12.5; Q = Q[KEEP]
MED = int(1.2 / (Q[1] - Q[0])) | 1
some = lambda t, n: t if len(t) <= n else t[np.linspace(0, len(t) - 1, n).astype(int)]


def spectra_of_log(x, t, band):
    k = np.round(t * FS).astype(int); k = k[(k > 110) & (k < x.shape[1] - 400)]; use = (F > band[0]) & (F < band[1]); w = np.hanning(use.sum()); out = np.empty((len(k), 4, KEEP.sum()), "f4")
    for n, i in enumerate(k):
        p = np.log(np.abs(np.fft.rfft(x[:, i - 64:i + 352], 1024))[:, use] ** 2 + 1e-12)
        out[n] = np.abs(np.fft.fft((p - p.mean(1, keepdims=True)) * w, 4096))[:, KEEP]
    return out


def top(y):
    i, a = find_peaks(y, prominence=0); m = (Q[i] >= 1.9) & (Q[i] <= 9.0)
    if not m.any(): return np.nan, 0.0
    i, v = i[m], a["prominences"][m]; j = i[v.argmax()]; l, c, r = y[j - 1:j + 2]
    return Q[j] + 0.5 * (l - r) / (l - 2 * c + r) * (Q[1] - Q[0]), float(v.max())


def rule(c):
    """The rule of T-1978 on (clicks, hydrophones, lags), and the two halves in time beside it"""
    def norm(h): return h / np.median(h[..., Q > 5], axis=-1, keepdims=True)
    h = norm(np.stack([c[0::2].mean(0), c[1::2].mean(0)])); m = h.mean((0, 1)); base = median_filter(m, MED); far = (m - base)[(Q > 7) & (Q < 11)]
    s, v = top(m - base); height = v / (1.48 * np.median(np.abs(far - np.median(far))) + 1e-9)
    halves = [top(y - base)[0] for y in h.mean(1)]; phones = [top(y - base)[0] for y in h.mean(0)]
    ok = bool(height > 6 and max(abs(y - s) for y in halves) < 0.08 and sum(abs(y - s) < 0.12 for y in phones) >= 3)
    n = len(c) // 2; g = norm(np.stack([c[:n].mean(0), c[n:].mean(0)])).mean(1); early, late = (top(y - base)[0] for y in g)
    return dict(spacing=float(s), height=float(height), clear=ok, intime=bool(abs(early - late) < 0.15))


def beats(x, t):
    """Mean autocorrelation of the clicks with its sign: highest peak from 1.9 to 9 ms, and the value at twice the delay"""
    k = np.round(t * FS).astype(int); k = k[(k > 110) & (k < x.shape[1] - 400)]; w = np.stack([x[:, i - 64:i + 352] for i in k]).astype(float)
    r = np.fft.irfft(np.abs(np.fft.rfft(w, 1024, axis=2)) ** 2, 1024, axis=2)[:, :, :400]; mean = (r / r[:, :, :1]).mean((0, 1)); pooled = r.sum((0, 1)) / r[:, :, 0].sum()
    # the same without what noise of the recording adds to the lag of zero: level just before each click
    fine = np.arange(0, 399, 0.125); out = {}
    for name, y in (("", mean), ("pooled", pooled)):
        z = np.interp(fine, np.arange(400), y) if False else np.fft.irfft(np.fft.rfft(np.r_[y, 0, y[:0:-1]]), 800 * 8)[:3200] * 8
        ms = np.arange(3200) / 8 / 16; i, _ = find_peaks(z); i = i[(ms[i] >= 1.9) & (ms[i] <= 9)]; j = i[z[i].argmax()]; two = np.abs(ms - 2 * ms[j]) <= 0.1
        low = find_peaks(-z)[0]; low = low[(ms[low] >= 1.9) & (ms[low] <= 9)]
        out |= {name + "second": float(z[j]), name + "delay": float(ms[j]), name + "third": float(z[two].max()), name + "exact": float(np.interp(2 * ms[j], ms, z)), name + "deep": float(z[low].min())}
    out["double"] = out["second"] > 0.2 and out["third"] < 0.1; out["pooleddouble"] = out["pooledsecond"] > 0.2 and out["pooledthird"] < 0.1
    return out


def machine(t):
    g = np.diff(t); m = np.median(g[g < 6]); a, b = g[:-1], g[1:]; q = (np.abs(a / m - 1) < .3) & (np.abs(b / m - 1) < .3); uneven = float(np.median(np.abs(b - a)[q]) / m * 100) if q.sum() >= 5 else np.nan
    ok = np.abs(g / m - 1) < 0.3; best = (0, 0); start = None
    for i, v in enumerate(np.r_[ok, False]):
        if v and start is None: start = i
        if not v and start is not None: best = max(best, (i - start, start)); start = None
    n, s = best; r = t[s:s + n + 1]; j = np.arange(n + 1); beat = float(np.std(r - np.polyval(np.polyfit(j, r, 1), j))) * 1e3 if n >= 4 else np.nan
    return dict(uneven=uneven, run=n + 1, beat=beat, machine=bool(uneven < 0.5 or (n >= 9 and beat < 5)))


def halfway(x, t, w=0.08):
    """dB of the loudest moment around the middle of a gap over those around 0.3 and 0.7, hydrophones lined up on the train"""
    k = np.round(t * FS).astype(int); k = k[(k > 200) & (k < x.shape[1] - 200)]; shift = [0]
    for c in (1, 2, 3):
        s = 0
        for i in k:
            a, b = x[0, i - 40:i + 40], x[c, i - 40:i + 40]; v = np.fft.irfft(np.fft.rfft(a, 256).conj() * np.fft.rfft(b, 256)); s = s + v / np.sqrt((a @ a) * (b @ b) + 1e-20)
        v = np.r_[s[-10:], s[:11]]; shift.append(int(v.argmax()) - 10)
    n = x.shape[1]; beam = sum(np.roll(x[c], -shift[c]) for c in range(4)); p = np.convolve(beam ** 2, np.ones(16) / 16, "same"); g = np.diff(t); m = np.median(g[g < 6]); d = []
    for a, q in zip(t[:-1], g):
        if abs(q / m - 1) > 0.3: continue
        l = [10 * np.log10(p[int((a + (f - w) * q) * FS):int((a + (f + w) * q) * FS)].max() + 1e-20) for f in (0.3, 0.5, 0.7)]
        d.append(l[1] - (l[0] + l[2]) / 2)
    return float(np.median(d)) if d else np.nan


def file(job):
    (rec, name), rows = job; x, fs = sf.read(S + f"sound/{rec}.{name}.flac", dtype="float32"); assert fs == FS and x.shape[1] == 4; x = x.T; out = []
    f = {b: sosfiltfilt(butter(4, v[0], "band", fs=FS, output="sos"), x, axis=1).astype("f4") for b, v in BANDS.items()}
    z = np.load(S + f"second/clicks-{rec}.npz")
    for r in rows:
        t = z[str(r["j"])][:, 0].astype(float); n = r["n"]; o = dict(r)
        for tag, u in (("", some(t, n)), ("first", t[:n])):
            if tag and len(t) == len(u) and o["role"] != "usual": continue
            for b, v in BANDS.items():
                for key, y in rule(spectra_of_log(f[b], some(u, 600), v[1])).items(): o[f"{tag}{b}_{key}"] = y
            o[tag + "clear"] = o[f"{tag}a_clear"] or o[f"{tag}b_clear"]
            for key, y in beats(f["a"], some(u, 600)).items(): o[tag + "t_" + key] = y
        o |= machine(t); o["halfway"] = halfway(f["a"], t); o["halfway_taken"] = halfway(f["a"], t[::2]); out.append(o)
    return out


if __name__ == "__main__":
    for which in sys.argv[1:]:
        rows = list(csv.DictReader(open(S + f"out/{which}.csv"))); T = {n: json.load(open(S + f"second/trains-{n}.json")) for n in {r["recorder"] for r in rows}}; jobs = {}
        slow = {r["mate"]: int(r["clicks"]) for r in rows if r["role"] == "slow"}
        for i, r in enumerate(rows):
            j = [j for j, q in enumerate(T[r["recorder"]]) if q["recording"] == r["recording"] and q["first"] == int(r["first"]) and q["last"] == int(r["last"]) and q["clicks"] == int(r["clicks"])]; assert len(j) == 1; q = T[r["recorder"]][j[0]]
            n = slow[r["mate"]] if r["role"] == "usual" else int(r["clicks"])
            jobs.setdefault((r["recorder"], r["recording"]), []).append(dict(i=i, j=j[0], n=n, role=r["role"], mate=r["mate"], recorder=r["recorder"], recording=r["recording"], first_half=q["first"], bearing=q["bearing"], interval=float(r["interval"]), interval3=q["interval"], clicks=q["clicks"], loud=q["loud"], khz=q["khz"], level=q["height"], paces=q["paces"]))
        out, bad = [], []
        with ProcessPoolExecutor(4) as p:
            futures = {k: p.submit(file, (k, v)) for k, v in jobs.items()}
            for k, u in futures.items():
                try: out += u.result()
                except Exception as e: bad.append((k, repr(e)))
        json.dump(sorted(out, key=lambda o: o["i"]), open(S + f"second/measured-{which}.json", "w"))
        m = lambda role, key: (sum(bool(o[key]) for o in out if o["role"] == role), sum(o["role"] == role for o in out))
        print(which, len(out), "of", len(rows), "failed", bad)
        for role in sorted({o["role"] for o in out}):
            q = [o for o in out if o["role"] == role]
            print(" ", role, "clear %d of %d" % m(role, "clear"), "band 1.8 %d, band 0.6 %d" % (m(role, "a_clear")[0], m(role, "b_clear")[0]), "double %d" % m(role, "t_double")[0], "pooled %d" % m(role, "t_pooleddouble")[0], "highest second %.2f" % max(o["t_second"] for o in q), "machine %d" % m(role, "machine")[0], "halfway>2: %d, every second taken out: %d" % (sum(o["halfway"] > 2 for o in q), sum(o["halfway_taken"] > 2 for o in q)), "smallest beat ms %.1f uneven %.2f" % (np.nanmin([o["beat"] for o in q]), np.nanmin([o["uneven"] for o in q])))
