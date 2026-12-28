"""Second program for the plan "can the temperature foretell the gap", written from the text of the plan alone, with
four readings of the measure settled in that text after a first comparison on known recordings.
    python3 second_forecast.py measure SOUND OUT.csv
    python3 second_forecast.py known OUT.csv FLOOR
    python3 second_forecast.py score PIECES.csv FLOOR
"""
import csv, glob, os, sys
from datetime import datetime, timezone
from math import gcd
from multiprocessing import Pool
import numpy as np
from numba import njit
from scipy.linalg import block_diag
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, hilbert, resample_poly, sosfiltfilt
from scipy.stats import t as student

RATE, FINE, DAY = 8000, 8, 86400.0
SLOPE, STEEP, FLATTER, WEAK = -0.047, -0.053, -0.040, -0.023   # forecast change per degree, its interval, the least
LEVEL, FLAT = 4.35, 4.21                         # the forecast gap at 11 C, and the forecast without temperature, in ms
HOURS = {"VAC2018-506": (2018062020, 2018111208), "VAC2018-510": (2018111220, 2019071113),
         "VAC2019-510": (2019102122, 2020063016)}

@njit
def longest_row(t):
    """Double pulses in the longest row. size[j, i]: longest row that ends with pulse i, then j."""
    size, best = np.zeros((len(t), len(t)), np.int16), min(len(t), 1)
    for j in range(len(t)):
        for i in range(j - 1, -1, -1):
            if t[j] - t[i] > 6.2:
                break
            for k in (1, 2):                      # k = 2: one pulse is missing between i and j
                step = (t[j] - t[i]) / k
                if step < 1.4 or step > 3.1:
                    continue
                size[j, i] = max(size[j, i], 2)
                for h in range(i - 1, -1, -1):
                    if t[i] - t[h] > 6.2:
                        break
                    for q in (1, 2):
                        before = (t[i] - t[h]) / q
                        if 1.4 <= before <= 3.1 and k + q < 4 and abs(step - before) < 0.12 * step:
                            size[j, i] = max(size[j, i], size[i, h] + 1)
                best = max(best, size[j, i])
    return best

def pulses(x):
    """Filtered sound, loud pulses in order of time and their height over the background."""
    x = sosfiltfilt(butter(4, [1200, 3700], "bandpass", fs=RATE, output="sos"), x)
    env = uniform_filter1d(np.abs(hilbert(x)), 12)    # from 6 before to 5 after
    floor = np.array([np.median(env[a:a + RATE]) for a in range(0, len(env), RATE)])
    floor = np.minimum(floor, 3 * np.median(floor))
    over = env / np.repeat(floor, RATE)[:len(env)]
    top = find_peaks(over, height=10 ** (12 / 20), distance=160)[0]
    top = top[(top >= 200) & (top < len(x) - 400)]
    height = over[top]
    loud = np.sort(np.argsort(-height, kind="stable")[:6000])
    return x, top[loud], height[loud]

def gaps(x, top):
    """Gap in ms of each pulse, nan where the pulse is not double."""
    shape, out = np.ones(220), np.full(len(top), np.nan)
    shape[:8], shape[-16:] = np.hanning(16)[:8], np.hanning(32)[16:]
    ms = RATE * FINE / 1000                       # fine steps in one ms
    span = lambda a, b: slice(int(np.ceil(a * ms)), int(np.floor(b * ms)) + 1)
    for a in range(0, len(top), 400):
        cut = x[top[a:a + 400, None] + np.arange(-80, 140)] * shape
        acf = np.fft.irfft(np.abs(np.fft.rfft(cut, 1024)) ** 2, 1024 * FINE)[:, :125 * FINE]
        acf /= acf[:, :1]
        env = np.abs(hilbert(acf, axis=1))
        first = span(2.8, 6.6)
        for i, (r, e) in enumerate(zip(acf, env)):
            g = first.start + np.argmax(e[first])
            g += np.argmax(r[g - 2 * FINE:g + 2 * FINE + 1]) - 2 * FINE
            twice = r[2 * g - 3 * FINE:2 * g + 3 * FINE + 1]
            if 3.0 < g / ms < 6.4 and r[g] > 0.3 and r[g] >= 0.85 * r[span(1.5, 9)].max() and twice.max() < 0.15:
                out[a + i] = g / ms
    return out

def measure(path):
    import soundfile
    recorder, recording = os.path.basename(path).split(".")[:2]
    rate = soundfile.info(path).samplerate
    x = soundfile.read(path, frames=297 * rate, always_2d=True)[0][:, 0]
    x, top, height = pulses(resample_poly(x, RATE // gcd(rate, RATE), rate // gcd(rate, RATE)))
    gap = gaps(x, top)
    double = np.flatnonzero(np.isfinite(gap))
    double = np.sort(double[np.argsort(-height[double], kind="stable")[:1500]])
    middle = f"{np.median(gap[double]):.4f}" if len(double) else ""
    return recorder, recording, len(double), longest_row(top[double] / RATE), middle

def clock(text, form):
    return datetime.strptime(text, form).replace(tzinfo=timezone.utc).timestamp()

def water(folder, recorder):
    with open(os.path.join(folder, recorder + "-floor.csv")) as f:
        rows = [r for r in csv.DictReader(f) if HOURS[recorder][0] <= int(r["hour"]) <= HOURS[recorder][1]]
    return (np.array([clock(r["hour"], "%Y%m%d%H") + 60 * int(r["minute"]) for r in rows]),
            np.array([float(r["celsius"]) for r in rows]))

def pieces(rows, folder, recorder):
    """Time, log gap, temperature, night and controls (level, hour, night, night squared) of the pieces with a row."""
    rows = [r for r in rows if r["recorder"] == recorder and int(r["row"]) >= 12]
    t = np.array([clock(r["recording"], "%Y%m%dT%H%M%SZ") + 148.5 for r in rows])
    night = np.floor((t - DAY / 2) / DAY)
    hour, night = (t - DAY / 2 - night * DAY) / 3600, (night - night.min()).astype(int)
    base = np.stack([np.ones(len(t)), hour, night, night ** 2.0], 1)
    return t, np.log([float(r["gap"]) for r in rows]), np.interp(t, *water(folder, recorder)), night, base

def rest(base, *columns):
    return [c - base @ np.linalg.lstsq(base, c, rcond=None)[0] for c in columns]

def slope(y, temp, base, night, group=0):
    """Slope, its middle half width from blocks of 7 nights with Student's factor, and the correlation."""
    y, temp = rest(base, y, temp)
    b, half = temp @ y / (temp @ temp), []
    for start in range(7):
        block = np.unique(group * 1000 + (night + start) // 7, return_inverse=True)[1]
        total = np.bincount(block, temp * (y - b * temp))
        error = np.sqrt((total ** 2).sum() * len(total) / (len(total) - 1)) / (temp @ temp)
        half.append(error * student.ppf(0.975, len(total) - 1))
    return b, np.median(half), b * np.sqrt((temp @ temp) / (y @ y))

def show(name, b, half):
    print(f"{name}: {100 * b:.2f}% per degree ({100 * (b - half):.2f} to {100 * (b + half):.2f})")

def known(rows, folder):
    parts = []
    other = [int(r["row"]) >= 12 for r in rows if not r["recorder"].startswith("VAC")]
    rows = [r for r in rows if r["recording"][4:6] in ("03", "04", "05", "06", "07")]
    for recorder in ("VAC2018-510", "VAC2019-510"):
        t, y, temp, night, base = pieces(rows, folder, recorder)
        parts.append((y, temp, night, base, np.sum(rest(base, y)[0] ** 2) / (len(y) - 4)))
        show(f"{recorder}, {len(y)} pieces, {len(set(night))} nights", *slope(y, temp, base, night)[:2])
        print(f"  gap at 11 C {np.exp(np.mean(y - SLOPE * (temp - 11))):.3f} ms, mean {np.exp(y.mean()):.3f} ms")
    y, temp, night = (np.concatenate([p[i] for p in parts]) for i in range(3))
    group = np.repeat([0, 1], [len(p[0]) for p in parts])
    w = np.array([p[4] ** -0.5 for p in parts])[group]
    base = block_diag(parts[0][3], parts[1][3]) * w[:, None]
    show(f"both, {len(y)} pieces", *slope(y * w, temp * w, base, night, group)[:2])
    print(f"other places: {sum(other)} of {len(other)} pieces with a row, {100 * np.mean(other):.2f}%")

def score(rows, folder, recorder="VAC2018-506"):
    t, y, temp, night, base = pieces(rows, folder, recorder)
    print(f"{len(y)} pieces with a row in {len(set(night))} nights")
    if len(y) < 60 or len(set(night)) < 20:
        return print("no verdict")
    b, half, r = slope(y, temp, base, night)
    show("step 1", b, half)
    levels = [np.eye(99)[(night + start) // 14] for start in range(14)]
    b2, half2 = np.median([slope(y, temp, np.column_stack([k, base[:, 1]]), night)[:2] for k in levels], axis=0)
    show("step 2", b2, half2)
    at, celsius = water(folder, recorder)
    moves = [d for d in range(-400, 401) if abs(d) >= 7 and t.min() + d * DAY >= at[0] and t.max() + d * DAY <= at[-1]]
    wrong = np.array([slope(y, np.interp(t + d * DAY, at, celsius), base, night)[2] for d in moves])
    share = np.mean(wrong <= r)
    print(f"step 3: {100 * share:.2f}% of {len(moves)} wrong dates ({(wrong <= r).sum()}), correlation {r:.3f}")
    if b + half < 0 and b2 + half2 < 0 and share < 0.05:
        verdict = ("it follows, more than foretold" if b + half < STEEP else "the forecast holds"
                   if b <= WEAK and b - half <= FLATTER else "it follows, but less than foretold")
    else:
        verdict = "the forecast fails" if b - half > FLATTER else "unclear"
    print("change:", verdict)
    print("-4.7% lies", "in" if abs(b - SLOPE) <= half else "outside", "the interval of step 1")
    nightly = lambda miss: np.array([miss[night == n].mean() for n in np.unique(night)])
    miss, flat = nightly(y - np.log(LEVEL) - SLOPE * (temp - 11)), nightly(y - np.log(FLAT))
    rms = [100 * np.sqrt(np.mean(m ** 2)) for m in (miss, flat)]
    print(f"level error {100 * miss.mean():.2f}%, root mean square {rms[0]:.2f}%, without temperature {rms[1]:.2f}%")
    print("level:", "holds" if abs(miss.mean()) <= 0.02 else "does not hold")

if __name__ == "__main__":
    if sys.argv[1] == "measure":
        with Pool(4) as pool, open(sys.argv[3], "w", newline="") as out:
            table = csv.writer(out, lineterminator="\n")
            table.writerow(["recorder", "recording", "double", "row", "gap"])
            table.writerows(pool.imap(measure, sorted(glob.glob(os.path.join(sys.argv[2], "*.flac")))))
    else:
        with open(sys.argv[2]) as f:
            {"known": known, "score": score}[sys.argv[1]](list(csv.DictReader(f)), sys.argv[3])
