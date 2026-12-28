"""Probe ch4 for missing beats, with ch1 selection and matched shifted windows."""
import csv
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

F = 16000
TICKS = 80000
PIN = "d48e94974a9f8200b283bb39f00dffaab4031509809ea2e2f63a36b90b6545db"
HERE = Path(__file__).resolve().parent
SOS = butter(3, (800, 4500), btype="bandpass", fs=F, output="sos")


@dataclass(frozen=True)
class Probe:
    a: float
    b: float
    target: float | None
    prior: bool
    width: float
    shift: float


def labels():
    raw = (Path("experiments")/"slow-groups-aeon.csv").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == PIN
    groups = defaultdict(list)
    for x in csv.DictReader(raw.decode().splitlines()):
        groups[x["file"]+".flac", int(x["bearing"])].append(float(x["second"]))
    return groups


def design(groups):
    rng = np.random.default_rng(13400)
    queries = defaultdict(list)
    counts = np.zeros(4, int)
    for (file, _), times in sorted(groups.items()):
        t = np.sort(times)
        gaps = np.diff(np.rint(TICKS*t))
        assert np.all(gaps > 0)
        q = gaps[(gaps > 2.5*TICKS) & (gaps < 8*TICKS)]
        if len(q) < 5:
            counts[0] += 1
            continue
        beat = np.median(q[q < 1.5*np.quantile(q, .25)])/TICKS
        ratio = np.diff(t)/beat
        single = (.9 <= ratio) & (ratio <= 1.1)
        long = (1.8 <= ratio) & (ratio <= 2.2)
        pair = long[:-1] & long[1:]
        counts[1:] += [pair.sum(), pair.any(), long.any()]
        for size, mask in [(1, long), (2, single[:-1] & single[1:])]:
            for i in np.flatnonzero(mask):
                u = rng.random()
                shift = -(.25+.3*u) if u < .5 else .25+.3*(u-.5)
                prior = i >= 2 and single[i-2:i].all()
                hidden = t[i+1] if size == 2 else None
                queries[file].append(Probe(t[i], t[i+size], hidden, prior, .06*beat, shift*beat))
    return queries, counts


def manifest():
    text = (HERE/"plan.md").read_text(encoding="utf8")
    pins = dict(row.split() for row in text.splitlines() if row.startswith("AMAR700."))
    assert len(pins) == 17
    return pins


def audio(path, pin):
    assert sha256(path.read_bytes()).hexdigest() == pin
    with sf.SoundFile(path) as handle:
        assert handle.samplerate == F and handle.channels == 4
        x = handle.read(dtype="float64", always_2d=True)
        assert len(x) == handle.frames and np.isfinite(x).all()
    return x[:, [0, 3]].T.copy()


def strength(x):
    z = sosfiltfilt(SOS, x)
    energy = uniform_filter1d(z*z, size=128, mode="reflect")
    noise = median_filter(energy[::160], size=301, mode="reflect")
    return energy/np.maximum(np.repeat(noise, 160)[:len(x)], 1e-20)


def peak(signal, center, width):
    c, w = round(center*F), round(width*F)
    if c-w < 0 or c+w >= len(signal):
        return None
    p = c-w+np.argmax(signal[c-w:c+w+1])
    return signal[p], p


def probe(s, q):
    mid = (q.a+q.b)/2
    left, right = peak(s, q.a, .025), peak(s, q.b, .025)
    truth = peak(s, q.target, .025) if q.target is not None else None
    pred, decoy = peak(s, mid, q.width), peak(s, mid+q.shift, q.width)
    if any(z is None for z in (left, right, pred, decoy)) or (q.target is not None and truth is None):
        return None
    baseline = min(left[0], right[0])
    threshold = max(4., baseline/8)
    hit = pred[0] >= threshold
    exact = q.target is not None and abs(round(F*q.target)-pred[1]) <= 400
    inside = q.target is not None and abs(round(F*q.target)-round(F*mid)) <= round(F*q.width)
    return (baseline >= 4., truth is not None and truth[0] < baseline, inside,
            hit, decoy[0] >= threshold, hit and exact)


def read_all(root, pins, queries, measure=strength, score=probe):
    # Queries and ch1 decisions are finished before the corresponding ch4 probes.
    records = []
    for name, pin in sorted(pins.items()):
        a, b = audio(root/name, pin)
        s = measure(a)
        first = [score(s, q) for q in queries[name]]
        del s
        s = measure(b)
        for q, c in zip(queries[name], first):
            d = score(s, q)
            assert (c is None) == (d is None)
            records.append((name, q, c, d))
        del s, a, b
    return records


def summarize(records, files, prior):
    print("prior_two", prior)
    groups = defaultdict(list)
    for file, q, c, d in records:
        if prior and not q.prior:
            continue
        label = "natural" if q.target is None else "planted"
        groups[label].append((file, c, d))
        if c is None:
            continue
        if label == "natural":
            if c[0] and not c[3]:
                groups["ch1_clear"].append((file, c, d))
        else:
            groups["weak" if c[1] else "other"].append((file, c, d))
    gates = []
    for kind in ("natural", "ch1_clear", "planted", "weak", "other"):
        rows = groups[kind]
        complete = [(f, c, d) for f, c, d in rows if c is not None]
        inc = [(f, c, d) for f, c, d in complete if c[0] and d[0]]
        n = len(inc)
        k = len({f for f, _, _ in inc})
        print(kind, "total,edge,fail1,fail4,both_fail,covered,files,time_inside",
              len(rows), len(rows)-len(complete), sum(not c[0] for _, c, d in complete),
              sum(not d[0] for _, c, d in complete), sum(not c[0] and not d[0] for _, c, d in complete),
              n, k, sum(int(d[2]) for _, c, d in inc))
        for pos, channel in ((2, 4), (1, 1)):
            z = np.array([x[pos][3:] for x in inc], int).reshape(-1, 3)
            hit, decoy, exact = z.sum(0)
            diff = z[:, 0]-z[:, 1]
            deleted = []
            for name in files:
                keep = np.array([x[0] != name for x in inc], bool)
                if keep.any():
                    deleted.append([diff[keep].mean(), z[keep, 2].mean()])
            limits = "na"
            if deleted:
                t = np.array(deleted)
                limits = " ".join(f"{v:.4f}" for v in [*t.min(0), *t.max(0)])
            excess = f"{diff.mean():.4f}" if n else "na"
            print(" ch", channel, "hit,decoy,exact,excess", hit, decoy, exact, excess,
                  "deleted (excess,exact rate) minima then maxima", limits)
            if channel == 4 and kind in ("weak", "natural", "ch1_clear"):
                ok = n >= 20 and k >= 3
                if kind == "weak":
                    ok = ok and 10*exact >= 7*n and 5*decoy <= n
                else:
                    ok = ok and 2*hit >= n and 5*(hit-decoy) >= n and t[:, 0].min() > 0
                gates.append(bool(ok))
    print("natural, ch1_clear, weak pass", *gates)


def main(root):
    groups, pins = labels(), manifest()
    assert set(pins) == {k[0] for k in groups}
    queries, counts = design(groups)
    print("labels,series,files", sum(map(len, groups.values())), len(groups), len(pins))
    print("no beat, adjacent long pairs, series with pair, series with long", *counts)
    rows = read_all(root, pins, queries)
    for prior in (False, True):
        summarize(rows, pins, prior)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    main(Path(sys.argv[1]))
