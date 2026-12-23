"""Eight codas on Watkins tape 75011: find low click series, then measure click length.

two_kinds.py AUDIO_DIR search    series of low clicks on 238 cuts of tape 75011, forwards and backwards, and 238 control cuts,
                                 checked against the entries of the second pass in reviewed.csv
two_kinds.py AUDIO_DIR measure   click lengths, order, background and added noise for the eight codas
two_kinds.py AUDIO_DIR staff     where the archive's staff list more than we counted (written after the review of #1652)

AUDIO_DIR holds the FLAC files pinned in cuts.sha1, or the publisher's WAV files. `measure` and `staff` need only the
12 cuts of samples.csv, which pins the sound itself (16-bit samples), whatever the file format.
"""
import csv
import hashlib
import itertools
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, hilbert, sosfiltfilt, welch

AUDIO = Path(sys.argv[1])
REVIEWED = Path(__file__).with_name("reviewed.csv")
MANIFEST = dict(line.split()[::-1] for line in Path(__file__).with_name("cuts.sha1").read_text().splitlines())
with open(Path(__file__).with_name("samples.csv")) as f:
    SAMPLES = {r["cut"]: (int(r["rate_hz"]), r["sha256_of_samples"]) for r in csv.DictReader(f)}
# Cut, its start after the first cut (s), clicks read by eye (s into the cut)
CODAS = [
    ("75011042", 0.000, [.197, .27, .354, .441, .534, .633, .744, .903]),
    ("75011043", 1.785, [1.71, 1.87, 2.045, 2.255, 2.58]),
    ("75011045", 6.222, [.259, .363, .466, .571, .681, .793, .909, 1.032, 1.166, 1.325]),
    ("75011046", 9.740, [.13, .35, .585, .84, 1.15, 1.5, 2.0]),
    ("75011047", 12.681, [1.116, 1.222, 1.33, 1.441, 1.55, 1.657, 1.871, 1.981, 2.106, 2.263]),
    ("75011048", 16.750, [.753, .946, 1.137, 1.365, 1.685, 2.19, 2.68]),
    ("7501104D", 40.812, [.315, .481, .614, .75, .875, 1.001, 1.126, 1.246, 1.368, 1.491, 1.626, 1.803]),
    ("7501104E", 43.814, [.278, .409, .526, .654, .759, .845, 1.024, 1.143, 1.297, 1.507]),
]


def read(name):
    path = AUDIO / name
    if path.exists():
        if hashlib.sha1(path.read_bytes()).hexdigest() != MANIFEST[name]:
            raise SystemExit(f"{name} differs from cuts.sha1")
    else:  # The publisher's own file is measured either way; a difference from the sound we measured is reported.
        path = path.with_suffix(".wav")
        x, rate = sf.read(path, dtype="int16")
        if (rate, hashlib.sha256(x.astype("<i2").tobytes()).hexdigest()) != SAMPLES.get(path.stem):
            print(f"{path.name}: not the samples pinned in samples.csv", file=sys.stderr)
    x, rate = sf.read(path)
    return (x if x.ndim == 1 else x[:, 0]), rate


def envelope(x, rate, smooth, band=(800, 4500)):
    """Envelope at 0.8-4.5 kHz, below most pilot whale sound, thinned to about 10 kHz."""
    y = sosfiltfilt(butter(4, band, "band", fs=rate, output="sos"), x)
    n, step = int(rate * smooth), rate // 10000
    return np.convolve(np.abs(hilbert(y)), np.ones(n) / n, "same")[::step], rate / step


def series(x, rate):
    """Click times (s) of runs of at least four: 6 times the median, highest within 30 ms, split at long gaps."""
    e, r = envelope(x, rate, .002)
    w, found = int(.03 * r), []
    top = np.flatnonzero((e[1:-1] >= e[:-2]) & (e[1:-1] > e[2:]) & (e[1:-1] >= 6 * np.median(e))) + 1

    def split(run):
        kept = [i for i in run if e[i] >= .25 * np.median(e[run])] if len(run) >= 4 else []
        if len(kept) < 4:
            return
        gaps = np.diff(kept) / r
        breaks = np.flatnonzero((gaps > .45) | (gaps > 2.2 * np.median(gaps))) + 1
        if not len(breaks) and len(kept) == len(run):
            found.append(np.array(kept) / r)
            return
        edges = [0, *breaks, len(kept)]
        for a, b in zip(edges, edges[1:]):
            split(kept[a:b])

    split([i for i in top if e[i] >= e[max(0, i - w):i + w + 1].max()])
    return found


def spans(x, rate, clicks, height):
    """Per click: time (ms) above height * peak, ended by 3 ms below it; peak over median; peak time."""
    e, r = envelope(x, rate, .001)
    hold, out = int(.003 * r), []
    for t in clicks:
        a = int((t - .03) * r)
        p = a + int(np.argmax(e[a:int((t + .03) * r)]))
        above, left, right = e >= height * e[p], p, p
        while right < len(e) - hold and above[right:right + hold].any():
            right += 1
        while left > hold and above[left - hold:left].any():
            left -= 1
        out.append(((right - left) / r * 1000, e[p] / np.median(e), p / r))
    return np.array(out)


def centre(x, rate, t):
    s = x[int((t - .005) * rate):int((t + .02) * rate)]
    f, p = np.fft.rfftfreq(len(s), 1 / rate), np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2
    k = (f > 300) & (f < 20000)
    return (p * f)[k].sum() / p[k].sum() / 1000


def search():
    """Every series of 4-12 clicks, and every longer one with a middle gap of 65 ms or more, went to the eye."""
    shown = set()
    for label, target, step in (("tape 75011", True, 1), ("control tapes", False, 1), ("tape 75011 backwards", True, -1)):
        short = slow = total = 0
        for name in sorted(MANIFEST):
            if name.startswith("75011") != target:
                continue
            x, rate = read(name)
            for t in series(x[::step], rate):
                few, wide = len(t) <= 12, np.median(np.diff(t)) >= .065
                total, short, slow = total + 1, short + few, slow + (wide and not few)
                if few or wide:
                    shown.add((label, name[:-5], f"{t[0]:.3f}", str(len(t))))
        print(f"{label}: {total} series, {short} of 4-12 clicks and {slow} longer and slow, {short + slow} for the eye")
    with open(REVIEWED) as f:
        seen = [r for r in csv.DictReader(f) if r["pass"] == "2"]
    same = shown == {(r["set"], r["cut"], r["first_click_s"], r["clicks_found"]) for r in seen}
    print(f"{len(shown)} for the eye in all, {len(seen)} entries reviewed, the same ones: {same}")
    if not same:
        raise SystemExit(1)


def measure():
    rng, kinds = np.random.default_rng(1), ""
    print("start_s clicks median_gap_ms quarter_ms half_ms peak/noise centre_kHz background_dB(0.5-2,2-5,5-10kHz)")
    sharp = []
    for name, offset, clicks in CODAS:
        x, rate = read(name + ".flac")
        quarter, half = spans(x, rate, clicks, .25), spans(x, rate, clicks, .5)
        at, away = quarter[:, 2], np.ones(len(x), bool)
        for t in at:
            away[int((t - .02) * rate):int((t + .08) * rate)] = False
        f, p = welch(x[away], rate, nperseg=4096)
        level = [10 * np.log10(p[(f >= a) & (f < b)].mean()) for a, b in ((500, 2000), (2000, 5000), (5000, 10000))]
        width = np.median(half[:, 0])
        kinds += "D" if width > 5 else "s"
        print(f"{offset + at[0] - CODAS[0][2][0]:5.1f} {len(at):3d} {np.median(np.diff(at)) * 1000:5.0f} "
              f"{np.median(quarter[:, 0]):5.1f} {width:5.1f} {np.median(quarter[:, 1]):4.0f} "
              f"{np.median([centre(x, rate, t) for t in at]):4.1f} ", *(f"{v:.0f}" for v in level))
        if width <= 5:
            sharp.append((offset, x, rate, clicks, at))
    alternate = lambda order: all(a != b for a, b in zip(order, order[1:]))
    for text in (kinds[:6], kinds):
        orders = set(itertools.permutations(text))
        print(text, "first six alternate in", sum(alternate(o[:6]) for o in orders), "of", len(orders), "orders")
    print("sharp codas under the cut's own click-free sound, 40 tries: start_s power peak/noise largest_half_ms")
    for offset, x, rate, clicks, at in sharp:
        quiet = x[int((at[-1] + .15) * rate):] if at[-1] + .6 < len(x) / rate else x[:int((at[0] - .05) * rate)]
        loop = np.concatenate([quiet, quiet[::-1]] * (len(x) // (2 * len(quiet)) + 1))[:len(x)]
        for power in (4, 10, 20):
            tries = [np.median(spans(x + power ** .5 * np.roll(loop, rng.integers(len(x))), rate, clicks, .5), 0)
                     for _ in range(40)]
            print(f"{offset + at[0] - CODAS[0][2][0]:5.1f} {power:3d} {np.mean([t[1] for t in tries]):5.1f} "
                  f"{max(t[0] for t in tries):5.1f}")


def peaks(x, rate, smooth, band, least, alone):
    """Time (s) and level (times the median) of every envelope peak, the highest within `alone` s either side."""
    e, r = envelope(x, rate, smooth, band)
    e, w = e / np.median(e), int(alone * r)
    return [(i / r, e[i]) for i in np.flatnonzero(e >= least) if e[i] == e[max(0, i - w):i + w + 1].max()]


def staff():
    x, rate = read("75011046.flac")
    print("75011046, 0.3-1.5 kHz, peaks over 4 times the median: s (level)")
    print("  " + " ".join(f"{t:.2f} ({v:.0f})" for t, v in peaks(x, rate, .004, (300, 1500), 4, .05)))
    x, rate = read("75011047.flac")
    n = rate // 500
    level = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1))
    dips = np.flatnonzero(level < .35 * np.median(level)) / 500
    print("75011047, 2 ms pieces under 35% of the median level: s", *(f"{t:.3f}" for t in dips))
    print("faint clicks: peaks over 2.5 times the median at 0.8-4.5 kHz and, within 5 ms, over 5 times at 2-20 kHz")
    for name in ("75011049", "7501104A", "7501104B", "7501104C"):
        x, rate = read(name + ".flac")
        high = [t for t, _ in peaks(x, rate, .001, (2000, 20000), 5, .03)]
        at = [t for t, _ in peaks(x, rate, .002, (800, 4500), 2.5, .03) if any(abs(t - u) < .005 for u in high)]
        half = f", half height {np.median(spans(x, rate, at, .5)[:, 0]):.1f} ms" if at else ""
        print(f"  {name} ({len(x) / rate:.1f} s): {len(at)} at", " ".join(f"{t:.2f}" for t in at) + half)


{"search": search, "measure": measure, "staff": staff}[sys.argv[2]]()
