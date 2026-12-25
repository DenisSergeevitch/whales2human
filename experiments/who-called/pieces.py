"""What this test takes over from two older ones, unchanged, so that this folder works by itself.

From #3086: which calls of T-1539 are taken and which are copies off the sea floor (direction.py), where their minutes stand and how a click is cut out (known.py), and the row of pulses (voice.py). From #2994: the two filters (whale.py).
One thing is mended: the energy is added up in 64 bits. The older programs do it in 32, and after a very loud moment an error of rounding stays in the sum (found by @GusevV1987 in #2975).
"""
import csv, pathlib
import numpy as np
from collections import defaultdict
from numba import njit
from scipy.signal import butter, firwin

HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent       # the tables of T-1539 stand in the folder above
BUCKET, RATE = "https://storage.googleapis.com/noaa-pifsc-bioacoustic/", 500000          # samples a second
FS, Q = 200000, 4; F4 = FS / Q                                                             # brought to 200 kHz, then thinned by 4
THIN, HIGH = firwin(56, 20500, fs=FS, window=("kaiser", 6.)).astype("f4"), butter(4, 2500, btype="high", fs=F4, output="sos").astype("f4")
PRE, LONG = 48, 444                                                                        # a cut click: from 1 ms before the peak, 9 ms in all
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
BEFORE, AFTER, PULSE, EDGE, LAGS = 20, 400, 80, 12, 340                                    # samples of .02 ms
TAPER = np.ones(PULSE); TAPER[:EDGE] = np.hanning(2 * EDGE)[:EDGE]; TAPER[-EDGE:] = np.hanning(2 * EDGE)[EDGE:]


# ---------------------------------------------------------------- the calls
def tables(): return [list(csv.DictReader(open(UP / f"hawaii-codas{n}.csv"))) for n in ("", "-encounters")]


def rules(R):
    """Two ways to choose calls: likely ones, as the card of T-1539 asks, and clear ones, by loudness over the sound around and steady delay alone. `likely` looks at what comes from there before and after, clearness does not."""
    likely = lambda r: "double" not in r["flags"].split() and float(r["likely"] or 0) >= .5; q = lambda k, p: np.percentile([float(r[k]) for r in R if likely(r)], p); db, ms = q("sharp_db", 10), q("delay_sd_ms", 90)
    return likely, lambda r: "double" not in r["flags"].split() and float(r["sharp_db"] or 0) >= db and float(r["delay_sd_ms"]) <= ms


def late(R):
    """Rows that repeat a row of the 8 s before click by click at one lag, all clicks but one, within 3 ms: far whales come back from the sea floor after 1.5 s and more, from the same direction. T-1539 marks echoes up to 1.5 s."""
    by, o = defaultdict(list), set(); [by[r["encounter"]].append((float(r["start"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps_ms"].split()])] / 1e3, r["start"])) for r in R]
    for e, v in by.items():
        v.sort(key=lambda x: x[0][0])
        for j, (b, name) in enumerate(v):
            for a, _ in v[:j]:
                x = b[None] - a[:, None]
                if b[0] - a[0] <= 8 and any((np.abs(x - q).min(1) <= .003).sum() >= max(4, min(len(a), len(b)) - 1) for q in x[x > .02]): o.add((e, name)); break
    return o


def chosen():
    """Calls that are clear or likely and whose angle can be used, with file and second in it."""
    R, E = tables(); likely, clear = rules(R); enc = {r["encounter"]: r for r in E}; M = defaultdict(list); o = []
    for r in csv.DictReader(open(UP / "hawaii-codas-minutes.csv")): M[r["encounter"]].append((float(r["start"]), r["file"]))
    for v in M.values(): v.sort()
    for r in R:
        if not (likely(r) or clear(r)) or {"endfire", "turning"} & set(r["flags"].split()): continue
        v = M[r["encounter"]]; t = float(r["start"]); a, f = v[int(np.searchsorted([m[0] for m in v], t, "right")) - 1]; o.append(dict(encounter=r["encounter"], start=r["start"], file=f, at=t - a + np.r_[0, np.cumsum([float(g) for g in r["gaps_ms"].split()])] / 1e3, ear=int(enc[r["encounter"]]["pair"].split()[0]), other=int(enc[r["encounter"]]["far"]), delay=float(r["delay_ms"])))
    return o


def minutes():
    """The minutes that hold the chosen calls: {name: calls}, and the lists of T-1539: {name: (path, its MD5 or SHA-256)}."""
    by = defaultdict(list); [by[c["file"]].append(c) for c in chosen()]
    return by, {pathlib.Path(n).stem: (n, s) for f in ("far-groups.sha256", "beat-clicks.md5", "hawaii-codas.md5") for s, n, *_ in (l.split(maxsplit=2) for l in (UP / f).read_text().splitlines())}


# ---------------------------------------------------------------- a click
@njit(fastmath=True, cache=True)
def _thin(x, h, q):
    m = len(h); half = m // 2; n = (len(x) - m) // q + 1; y = np.empty(n, np.float32)
    for i in range(n):
        s = np.float32(0.); a = i * q
        for k in range(half): s += h[k] * (x[a + k] + x[a + m - 1 - k])
        y[i] = s
    return y


@njit(fastmath=True, cache=True)
def _high(y, sos):
    z = np.zeros((len(sos), 2), np.float32)
    for i in range(len(y)):
        v = y[i]
        for k in range(len(sos)):
            o = sos[k, 0] * v + z[k, 0]; z[k, 0] = sos[k, 1] * v - sos[k, 4] * o + z[k, 1]; z[k, 1] = sos[k, 2] * v - sos[k, 5] * o; v = o
        y[i] = v


def shape(x, t):
    """444 thinned samples of the click near second t, its strongest pulse at sample 48."""
    from scipy.signal import resample_poly
    a = round((t - .03) * RATE)
    if a < 0 or a + 25000 > len(x): return None
    y = _thin(np.concatenate([np.zeros(28, "f4"), resample_poly(x[a:a + 25000].astype("f4"), 2, 5).astype("f4"), np.zeros(28, "f4")]), THIN, Q); _high(y, HIGH); s = np.r_[0., np.cumsum(y.astype(float) ** 2)]; e = s[1356:1657] - s[1346:1647]; p = 1350 + int(e.argmax()); return y[p - PRE:p + LONG - PRE]


def align(shapes):
    """420 samples of each click, its main pulse at sample 20."""
    x = np.asarray(shapes, float); k = np.abs(x[:, 24:96]).argmax(1) + 24; return np.stack([np.pad(v, (0, BEFORE + AFTER))[j - BEFORE:j + AFTER] for v, j in zip(x, k)])


def match(y):
    """Each click against its own main pulse, at delays of 0 to 339 samples, 1 at delay 0."""
    n = 1024; m = np.fft.irfft(np.fft.rfft(y, n, axis=1) * np.conj(np.fft.rfft(y[:, :PULSE] * TAPER, n, axis=1)), n, axis=1)[:, :LAGS]; return m / np.maximum(np.abs(m[:, :1]), 1e-9)
