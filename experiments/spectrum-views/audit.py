"""Match triples by peak times above 15 kHz, then compare their 1–10 kHz spectra."""
from collections import Counter
from hashlib import file_digest
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
from scipy import signal
from scipy.ndimage import uniform_filter1d

RATE = 96000
CHANNELS = [3, 4, 5]
MINUTES = (1, 5, 9, 13, 17)
ARMS = [("pulse5", 720, 0), ("pulse10", 1440, 0), ("early5", 720, -5760)]
PAIRS = [(3, 4), (3, 5), (4, 5)]


def peaks(raw):
    x = signal.resample_poly(raw.astype(float), 1, 3)
    sos = signal.butter(4, (15000, 35000), fs=RATE, btype="bandpass", output="sos")
    power = uniform_filter1d(signal.sosfiltfilt(sos, x)**2, 24)
    blocks = power.reshape(-1, RATE//2)
    baseline = np.median(blocks, axis=1)
    if np.min(baseline) <= 0:
        raise ValueError("nonpositive noise floor")
    centers = (np.arange(len(blocks))+.5)*(RATE//2)
    sn = power/np.interp(np.arange(len(x)), centers, baseline)
    events = signal.find_peaks(sn, height=20, distance=960)[0]
    near = np.minimum(events % RATE, RATE-events % RATE)
    ok = (events >= 4800) & (len(x)-events >= 4800) & (near >= 288)
    return events[ok], 10*np.log10(sn[events[ok]])


def matches(t, target):
    radius = 17*96
    choices = [target[np.searchsorted(target, p-radius):np.searchsorted(target, p+radius, side="right")]
               for p in t]
    return [np.array(y) for y in product(*choices) if 10*np.ptp(y-t) <= 6*96]


def align(events, level, low, high):
    ref = events[3]
    status = Counter()
    triples = []
    for i in range(len(ref)-2):
        t = ref[i:i+3]
        gaps = np.diff(t)
        if np.min(gaps) < low*96 or np.max(gaps) > high*96:
            continue
        a, b = (matches(t, events[k]) for k in (4, 5))
        if not a or not b:
            status["absent"] += 1
        elif len(a) > 1 or len(b) > 1:
            status["multiple"] += 1
        else:
            status["unique"] += 1
            triples.append(({3:t, 4:a[0], 5:b[0]}, np.mean(level[i:i+3])))
    return triples, status


def donors(triples):
    links = []
    for i, (left, a) in enumerate(triples):
        t = left[3]
        candidates = []
        for j, (right, b) in enumerate(triples):
            u = right[3]
            if max(t[0]-u[-1], u[0]-t[-1]) < 4800:
                continue
            diff = abs(np.diff(t)-np.diff(u))
            if np.any(5*diff > np.diff(t)) or abs(a-b) > 6:
                continue
            cost = np.sum(diff/np.diff(t)) + abs(a-b)/6
            candidates.append((cost, u[0], j))
        if candidates:
            links.append((i, min(candidates)[2]))
    return links


def select(data):
    levels = {k:peaks(data[:, k-1]) for k in CHANNELS}
    events = {k:levels[k][0] for k in CHANNELS}
    runs = {}
    for kind, low, high in (("short", 50, 350), ("regular", 400, 800)):
        triples, status = align(events, levels[3][1], low, high)
        for ms in (17, 13):
            sub = [(group, v) for group, v in triples
                   if all(max(abs(group[k]-group[3])) <= ms*96 for k in [4, 5])]
            links = donors(sub)
            runs[kind, ms] = (sub, links)
            used = {t for i, _ in links for t in sub[i][0][3]}
            print(kind, ms, *map(len, events.values()), sum(status.values()), status["absent"],
                  status["multiple"], status["unique"], len(sub), len(sub)-len(links), len(links),
                  len(used), len({j for _, j in links}))
    return runs


def strongest(x, h):
    y = np.hanning(2*h)*(x-x.mean())
    amp = np.abs(np.fft.rfft(y))
    step = 288000//(2*h)
    band = amp[1000//step:10000//step+1]
    return 1000+np.argmax(band)*step if band.max() > 0 else np.nan


def measure(data, sub, links, h, shift):
    freq = {}
    for idx in {j for pair in links for j in pair}:
        freq[idx] = {}
        for channel, ticks in sub[idx][0].items():
            centers = 3*ticks+shift
            freq[idx][channel] = np.array([strongest(data[t-h:t+h, channel-1], h)
                                           for t in centers])
    out = []
    for i, j in links:
        same = [np.mean(abs(freq[i][a]-freq[i][b])) for a, b in PAIRS]
        decoy = [np.mean(abs(freq[i][a]-freq[j][b])) for a, b in PAIRS]
        if np.isfinite(same+decoy).all():
            out.append(np.column_stack([same, decoy]))
    return np.array(out).reshape(-1, 3, 2)


def values(x):
    return " ".join(f"{s:.3f}" for s in x)


def summary(runs):
    verdict = []
    for kind in ("short", "regular"):
        for ms in (17, 13):
            checks = []
            gains = {}
            for arm, _, _ in ARMS:
                support = [(m, result[kind, ms, arm]) for m, result in runs.items()
                           if len(result[kind, ms, arm])]
                count = sum(len(r) for m, r in support)
                print("support", kind, ms, arm, count, len(support))
                if count < 10 or len(support) < 3:
                    checks.append(None)
                if not support:
                    continue
                mean = np.stack([r.mean(axis=0) for m, r in support])
                delta = mean[:, :, 1]-mean[:, :, 0]
                gains[arm] = delta.mean(axis=0)
                print("minute", kind, ms, arm, "gains34_35_45_Hz")
                for (m, r), gain in zip(support, delta):
                    print(m, len(r), values(gain))
                drop = np.array([np.delete(delta, i, axis=0).mean(axis=0) for i in range(len(delta))]) \
                    if len(delta)>1 else np.full((1, 3), np.nan)
                for k, pair in enumerate(PAIRS):
                    print("mean", kind, ms, arm, *pair, values([*mean[:, k].mean(axis=0),
                          gains[arm][k], drop[:, k].min(), drop[:, k].max()]))
                if arm == "pulse5":
                    checks.append((gains[arm][:2] >= 200).all() and (drop[:, :2] > 0).all())
                if arm == "pulse10":
                    checks.append((gains[arm][:2] > 0).all())
            if "pulse5" in gains and "early5" in gains:
                checks.append((gains["pulse5"][:2] > gains["early5"][:2]).all())
            if kind == "short":
                verdict.extend(checks)
    print("primary", "abstain" if None in verdict or len(runs) < 3 else ("pass" if all(verdict) else "fail"))


def run(folder):
    manifest = Path("experiments/vertical.sha256").read_text().splitlines()
    frozen = {}
    for m in MINUTES:
        pin, name = manifest[m-1].split()
        path = folder/name
        if not path.exists():
            print("missing", m)
            continue
        with path.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != pin:
                raise ValueError(name)
        fs, x = wavfile.read(path, mmap=True)
        assert fs == 288000 and x.shape == (60*fs, 5) and x.dtype == np.int16
        print("file", m, "screen events3_4_5 candidates absent multiple unique kept no_donor queries unique_marks unique_donors")
        frozen[m] = (path, select(x))
    runs = {}
    for m, (path, runspec) in frozen.items():
        fs, x = wavfile.read(path, mmap=True)
        runs[m] = {}
        for (kind, ms), (triples, links) in runspec.items():
            for arm, h, shift in ARMS:
                result = measure(x, triples, links, h, shift)
                runs[m][kind, ms, arm] = result
                if len(result) < len(links):
                    print("zero maximum exclusions", m, kind, ms, arm, len(links)-len(result))
    summary(runs)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("replay needs assertions")
    run(Path(sys.argv[1]))
