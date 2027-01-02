"""Reproduce the four retrospective waveform checks. Cache stays outside git."""
import csv
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "third-buoy"
for line in (HERE/"replay.sha256").read_text().splitlines():
    digest, filename = line.split()
    if hashlib.sha256((HERE.parents[1]/filename).read_bytes()).hexdigest() != digest:
        raise ValueError(filename)
Recording = runpy.run_path(PARENT/"ranges.py")["Recording"]
CASES = [("2023-12-29", 1792315, 2, 4, "C"), ("2023-12-29", 9776523, 0, 7, "A"),
         ("2024-01-11", 13232374, 10, 1, "A"), ("2024-01-11", 19348358, 16, 17, "A")]
RATE = 100000


def fetch(cache):
    cache.mkdir(exist_ok=True, parents=True)
    with (PARENT/"slices.csv").open() as stream:
        index = {r["date"]: r for r in csv.DictReader(stream) if r["device"] == "B"}
    for day in sorted({c[0] for c in CASES}):
        f = index[day]
        src = Recording(cache, f["file"])
        roots = list(src.channels("B"))
        for dt, tick, *_ in CASES:
            if dt != day:
                continue
            start = tick//RATE - 2
            data = np.stack([src.read(key, start+int(f["start"]), 8) for key in roots])
            assert data.shape == (4, 800000) and np.isfinite(data).all()
            raw = data.astype("<f4").tobytes()
            filename = f"{day}-{start}.f32"
            (cache/filename).write_bytes(raw)
            print(hashlib.sha256(raw).hexdigest(), filename, sep="  ", flush=True)


def setup():
    alt = runpy.run_path(HERE/"other.py")
    _, tracks = alt["source"]["tracks"]()
    partners = {}
    for r in alt["read"](alt["folder"]/"partner_timestamps.csv.gz"):
        partners.setdefault((r["date"], r["buoy"]), []).append(int(r["c"]))
    for dt, tick, a, b, buoy in CASES:
        group = tracks[dt]
        seq = group[b]
        j, = [j for j, p in enumerate(seq) if p[0] == tick]
        bounds = [x[0] for x in seq[j-2:j+2]]
        peaks = sorted(partners[dt, buoy])
        links, = alt["fit"](bounds, peaks)
        middle = (links[2]+links[3])/2
        candidate = alt["nearest"]([x for x in peaks if x not in links], middle)
        assert abs(candidate-middle) <= 3000
        fraction = (candidate-links[2])/(links[3]-links[2])
        center = round(tick + fraction*(bounds[3]-tick))
        first, last = seq[j:j+2]
        target = np.array(first[1])*(1-fraction) + np.array(last[1])*fraction
        contact = min((x for x in group[a] if x[0]>tick),
                      key=lambda x: (abs(x[0]-(tick+bounds[3])/2), x[0]))
        assert abs(contact[0]-(tick+bounds[3])/2) <= 1500
        marks = [p[0] for tr in group.values() for p in tr]
        yield dt, tick, center, target, contact, first, last, marks


def vector(window):
    # Positive lag means Top is later. Retain the published channel order.
    size = window.shape[1]
    strength = np.linalg.norm(window, axis=1)
    if not min(strength):
        return np.zeros(3), 0.
    peaks, correlations = [], []
    for k in range(1, 4):
        xc = np.correlate(window[0], window[k], mode="full")[size-46:size+45]
        i = xc.argmax()
        peaks.append(i-45)
        correlations.append(xc[i]/(strength[0]*strength[k]))
    return np.array(peaks)/100, min(correlations)


def pick(y, noise, center, target, rival, radius, width, exclude=None):
    top = abs(y[0])
    candidates = []
    for k in range(center-radius, center+radius+1):
        if exclude is not None and abs(k-exclude) < 100:
            continue
        if not (top[k-1] < top[k] >= top[k+1]):
            continue
        level = np.linalg.norm(y[0,k-25:k+25])/np.sqrt(50)
        if level < noise * 10**(13/20):
            continue
        v, rho = vector(y[:, k-width:k+width])
        d1, d2 = np.linalg.norm(v-target), np.linalg.norm(v-rival)
        if rho >= .55 and d1 <= .040 and d1 < d2:
            candidates.append((rho, -k, v, d1, d2))
    if candidates:
        rho, neg, v, d1, d2 = max(candidates, key=lambda x: x[:2])
        return -neg, rho, v, d1, d2


def audit(cache):
    expected = {name: h for h, name in (s.split() for s in (HERE/"blocks.sha256").read_text().splitlines())}
    sos = butter(4, [2000, 20000], btype="bandpass", fs=RATE, output="sos")
    for day, tick, center, target, a, first, last, marks in setup():
        start = tick//RATE-2
        offset = start*RATE
        filename = f"{day}-{start}.f32"
        buf = (cache/filename).read_bytes()
        if hashlib.sha256(buf).hexdigest() != expected[filename]:
            raise ValueError(filename)
        raw = np.frombuffer(buf, "<f4").reshape((4, 8*RATE))
        y = sosfiltfilt(sos, raw, axis=-1)
        noise = np.median(np.sqrt(np.mean(y[0].reshape(-1, 50)**2, axis=1)))
        anchors = [first, last, a]
        discrepancy = []
        for t, _, _ in anchors:
            c = t-offset
            discrepancy.append(abs(int(np.argmax(abs(y[0, c-50:c+51])))-50))
        print(day, tick, "center", center, "A", a[0], "anchor_max_error", max(discrepancy))
        print("predicted_B", *(f"{v:.4f}" for v in target), "A", *(f"{v:.4f}" for v in a[1]))
        for width in (50, 250):
            results = []
            for t, vec, _ in anchors:
                rival = target if t == a[0] else a[1]
                results.append(int(pick(y, noise, t-offset, vec, rival, 100, width) is not None))
            print("width", width*2, "known_B0_B1_A", *results)
            for shift in (0,-6000,6000):
                result = pick(y, noise, center+shift-offset, target, a[1], 400, width, a[0]-offset)
                if result is None:
                    print("shift", shift, "no peak passed")
                    continue
                k, rho, v, db, da = result
                sample = int(k+offset)
                sep = abs(a[0]-sample)
                nearest = min(abs(s-sample) for s in marks)
                print(f"shift {shift} sample {sample} rho {rho:.4f} tau", *(f"{x:.2f}" for x in v),
                      f"to_B {db:.5f} to_A {da:.5f} from_A {sep} nearest_mark {nearest} "
                      f"unlisted_and_below_limit {nearest>100 and sep<1001}")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    if "--fetch" in sys.argv[2:]:
        fetch(folder)
    audit(folder)
