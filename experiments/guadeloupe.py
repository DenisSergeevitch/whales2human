"""T02 / #188. Surface return candidates on one 40 m recorder."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path

import numpy as np
from scipy import signal, ndimage
import soundfile as sf

MS = 256
FS = 1000*MS
FILTER = signal.butter(4, [4000, 30000], btype="bandpass", fs=FS, output="sos")
MODES = ("inverted", "positive", "long")


# ZIP member byte ranges, including local headers, in manifest order.
RANGES = [
    (0, 31753566), (322239498, 353339915), (636556944, 670652368),
    (957729244, 989323120), (1279401063, 1310899647), (1596708537, 1628121333),
    (1921256688, 1954411412), (2245788768, 2277755846), (2563735257, 2595735660),
    (2886439372, 2919904987), (3204924641, 3235961496), (3524904739, 3556762040),
    (3843982378, 3875783402), (4168373481, 4202268677), (4497644948, 4530109856),
    (4834893013, 4868656873), (5165720481, 5198705710), (5501254960, 5534261272),
    (5833538928, 5866016466), (6165446502, 6198255237), (6491997218, 6525099008),
    (6826539327, 6859925854), (7159364507, 7193062884), (7494891109, 7528314461),
    (7831738472, 7865102602),
]


def download(path, sha, start, end):
    """Fetch one deflated member by inclusive byte range in the pinned ZIP."""
    import struct
    import subprocess
    import zlib

    url = "https://www.seanoe.org/data/00965/107662/data/121020.zip"
    payload = subprocess.check_output([
        "curl", "-fsSL", "--retry", "2", "--max-filesize", str(end-start+1),
        "--range", f"{start}-{end}", url])
    if len(payload) != end-start+1 or not payload.startswith(b"PK\x03\x04"):
        raise ValueError("Check byte-range support or extract WAV files manually")
    offset = 30+sum(struct.unpack_from("<HH", payload, 26))
    data = zlib.decompress(payload[offset:], -15)
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Unexpected member for {path.name}")
    with path.open("xb") as f:
        f.write(data)


def inject(x):
    rms = np.std(signal.sosfilt(FILTER, x[:FS]))
    rng = np.random.default_rng(188)
    planted = []
    for start, period, lag in [(3000, 680, 19), (3170, 720, 39)]:
        for i in range(75):
            t = (start+i*period)*MS
            pulse = np.hanning(MS)*rng.normal(size=MS)
            pulse *= 20*rms/np.std(pulse)
            for k, scale in [(t, 1), (t+lag*MS, -.5)]:
                x[k-MS//2:k+MS//2] += pulse*scale
            planted.append((t, lag*MS))
    return planted


def peaks(x):
    blocks = x.reshape(-1, MS//4)
    power = np.einsum("ij,ij->i", blocks, blocks)
    noise = np.median(power.reshape(-1, 4000), axis=1)
    loud = power >= 16*np.repeat(np.r_[np.inf, noise[:-1]], 4000)
    local = power == ndimage.maximum_filter1d(power, 25)
    t = np.flatnonzero(loud & local & (power > 0))*(MS//4)+MS//8
    return t[t < len(x)-4*MS]


def matches(x, t):
    """Match both signs in one search. Peak centers and lags use samples."""
    out = {k: [] for k in MODES}
    counts = Counter()
    half = 3*MS//4
    slack = MS//2
    for p in t:
        direct = x[p-half:p+half]
        norm = direct@direct
        for q in t[np.searchsorted(t, p+12*MS-slack):np.searchsorted(t, p+102*MS+slack+1)]:
            if 54*MS+slack < q-p < 60*MS-slack:
                continue
            long = q-p > 57*MS
            counts["long" if long else "short"] += 1
            v = x[q-half-slack:q+half+slack]
            sq = np.r_[0., np.cumsum(v*v)]
            energy = sq[len(direct):]-sq[:-len(direct)]
            cos = np.correlate(v, direct)/np.sqrt(norm*np.maximum(energy, 1e-30))
            lag = np.arange(q-p-slack, q-p+slack+1)
            lo = (60 if long else 12)*MS
            j = np.argmax(np.where((lag >= lo) & (lag <= lo+42*MS), abs(cos), -1))
            if abs(cos[j]) < .65 or not .07**2*norm <= energy[j] <= norm:
                continue
            if long and cos[j] > 0:
                continue
            mode = "long" if long else ("inverted" if cos[j] < 0 else "positive")
            out[mode].append((p, q, lag[j], cos[j]))
    return counts, out


def unique(hits):
    starts = Counter(p for p, *_ in hits)
    ends = Counter(q for _, q, *_ in hits)
    marks = []
    lost = Counter()
    for p, q, lag, score in hits:
        if starts[p] > 1:
            lost["multiple"] += 1
        elif ends[q] > 1:
            lost["shared"] += 1
        elif p in ends:
            lost["earlier"] += 1
        else:
            marks.append((p, lag))
    return lost, np.asarray(marks, dtype=int).reshape(-1, 2)


def trains(marks, size=4):
    tight, regular = 0, []
    for j, (t, lag) in enumerate(marks):
        idx = np.flatnonzero(abs(marks[:j+1, 1]-lag) <= MS)[-size:]
        if len(idx) < size or np.ptp(marks[idx, 1]) > MS:
            continue
        tight += 1
        gaps = np.diff(marks[idx, 0])
        period = int(np.median(gaps))
        if (min(gaps) >= 350*MS and max(gaps) <= 1500*MS
                and 100*max(abs(gaps-period)) <= 15*period):
            regular.append((idx, period))
    return tight, regular


def score(marks, runs, mode, label):
    delay = (110 if mode == "long" else 60)*MS
    why = Counter()
    cases = []
    for j, (ib, b) in enumerate(runs):
        tb, lb = marks[ib].T
        for ia, a in reversed(runs[:j]):
            ta, la = marks[ia].T
            age = tb[-1]-ta[-1]
            if age >= 1500*MS:
                break
            if age >= a or max(min(lb)-max(la), min(la)-max(lb)) < 4*MS:
                continue
            if np.ptp(tb-ta) <= 3*MS:
                continue
            break
        else:
            why["noA"] += 1
            continue
        if age >= 1500*MS:
            why["noA"] += 1
            continue
        diff = b-a+age
        if not 10*MS <= abs(diff) <= 100*MS:
            why["far"] += 1
            continue
        why["near"] += 1
        t = tb[-1]
        if t+2*FS+delay+60*MS > 60*FS:
            why["edge"] += 1
            continue
        z = marks[(marks[:, 0] > t) & (marks[:, 0] <= t+2*FS+60*MS)
                  & (abs(marks[:, 1]-lb[-1]) <= MS), 0]
        if not len(z) or z[0] > t+2*FS:
            why["missing"] += 1
            continue
        if z[0] <= t+delay:
            why["early"] += 1
            continue
        if len(z) > 1 and z[1]-z[0] <= 60*MS:
            why["ambiguous"] += 1
            continue
        step = 10*MS*np.sign(diff)
        decoy = 10*MS*np.sign(diff-np.sign(diff)*a/2)
        last = t-tb[-2]
        forecast = np.array([b, b+step, last, b-step, b+decoy])
        errors = abs(forecast-(z[0]-t))/MS
        print("case", label, mode, ta[-1], t, z[0], *errors)
        cases.append((ta[-1], age > 100*MS, step*(last-b) <= 0, errors))
    return why, cases


def audit(x, y, pairs, marks, runs, label):
    """Post hoc diagnostics before the separation cut. No extra forecasts."""
    uses = Counter(i for ids, _ in runs for i in ids)
    shared = sum(any(uses[i] > 1 for i in ids) for ids, _ in runs)
    print("history", label, len(uses), shared, max(uses.values(), default=0))
    for j, (ib, b) in enumerate(runs):
        tb, lb = marks[ib].T
        for ia, a in runs[:j]:
            ta, la = marks[ia].T
            if tb[-1]-ta[-1] >= a:
                continue
            overlap = len(set(ib) & set(ia))
            gap = max(min(lb)-max(la), min(la)-max(lb))
            print("recent", label, ta[-1], tb[-1], a, b, overlap, gap)
    if len(marks):
        keep = set(marks[:, 0])
        p, q, lag, cos = min((row for row in pairs if row[0] in keep), key=lambda r: r[3])
        print("strongest", label, p, q, lag, round(cos, 7), end=" ")
        for data in (x, y):
            a = data[p-192:p+192].copy()
            b = data[p+lag-192:p+lag+192].copy()
            print(round(float(np.corrcoef(a, b)[0, 1]), 6), end=" ")
        print()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true", help="use curl for missing files")
    parser.add_argument("--plant", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    manifest = Path(__file__).with_suffix(".sha256").read_text().splitlines()
    assert len(manifest) == 25
    totals = {m: Counter() for m in MODES}
    for line, span in zip(manifest[:1] if args.plant else manifest, RANGES):
        sha, file = line.split()
        path = args.folder/file
        if args.download and not path.exists():
            download(path, sha, *span)
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == sha
        x, fs = sf.read(path)
        assert fs == FS and x.shape == (60*FS,)
        label = file[-10:-4]
        if args.plant:
            planted = inject(x)
        y = signal.sosfilt(FILTER, x)
        t = peaks(y)
        tested, hits = matches(y, t)
        print("minute", label, len(t), dict(tested))
        for mode, pairs in hits.items():
            lost, marks = unique(pairs)
            tight, runs = trains(marks)
            why, cases = score(marks, runs, mode, label)
            tally = Counter(hits=len(pairs), unique=len(marks), tight=tight, trains=len(runs),
                            cases=len(cases), donors=len({row[0] for row in cases}))
            for size in (2, 3):
                tally[f"regular{size}"] = len(trains(marks, size)[1])
            tally.update(lost)
            tally.update(why)
            totals[mode].update(tally)
            print(label, mode, dict(tally))
            if args.details:
                if mode == "inverted":
                    audit(x, y, pairs, marks, runs, label)
                for p, q, lag, cos in pairs:
                    print("match", label, mode, p, q, lag, round(cos, 7))
                for idx, period in runs:
                    print("train", label, mode, *marks[idx, 0], *marks[idx, 1], period)
            if args.plant:
                recovered = sum(np.any((abs(marks[:, 0]-p) <= MS/2) &
                                       (abs(marks[:, 1]-d) <= .05*MS)) for p, d in planted)
                print("injected", mode, recovered, len(planted))
    for mode, counts in totals.items():
        print("total", mode, dict(counts))


if __name__ == "__main__":
    main()
