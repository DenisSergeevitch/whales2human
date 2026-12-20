"""Recount first-minute markers. Recheck scored lags at the original rate."""
import argparse
import csv
import hashlib
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d

from .pascal_directions import energy, filtered

SHA = "4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386"


def align(events, x, rows):
    power, bg = energy(x)
    locs = np.flatnonzero(power == maximum_filter1d(power, 385))
    locs = locs[(locs > 24800) & (locs < len(x)-800)]
    # A millisecond is 96,000 ticks. Sample and metadata clocks are exact
    # integers here, including when a displacement lands on the boundary.
    times = locs[power[locs] >= 18*bg[locs//24000]] * 1000

    def matches(query, pool):
        i = np.searchsorted(pool, query-288000)
        j = np.searchsorted(pool, query+288000, side="right")
        return j > i

    train = np.array([round(q*96e6) for q in events if 1 <= q < 59])
    test = np.array([round(q*96e6) for q in events if 61 <= q < 117])
    offsets = (0, -48000000, -24000000, 24000000, 48000000)
    print("marks", len(train), *(sum(matches(train+o, times)) for o in offsets))
    fit = max(range(-48000000, 48000001, 48000),
              key=lambda v: (sum(matches(train+v, times)), -abs(v), -v))
    print("offset", fit/96e6, sum(matches(train+fit, times)), "test", len(test),
          sum(matches(test, times)), *(sum(matches(test+fit+o, times)) for o in offsets))
    pool = np.sort([round(t*96e6) for t in events])
    idx = np.array([[i*1000 for i, _ in row] for row in rows])
    assert len(set(idx[:, -1])) == len(idx)
    print("literal returns", len(rows), sum(matches(idx[:, -1], pool)))
    for offset in offsets:
        ok = matches(idx, pool+fit+offset)
        pair = ok[:, 3] & ok[:, 8]
        print("matched", offset/96e6, sum(ok[:, 8]), sum(pair), sum(ok.all(axis=1)))
        if not offset and any(pair):
            lag = np.array([[v for _, v in row] for row in rows])[pair]
            delta = lag[:, 8]-lag[:, 7]
            print("pair errors", np.mean(abs(delta)), np.mean(abs(delta-(lag[:, 3]-lag[:, 2])/4)))


def native(f, idx):
    ratio = f.samplerate//96000
    f.seek(idx*ratio-f.samplerate//50)
    raw = f.read(2*(f.samplerate//50))
    sos = signal.butter(4, [6000, 24000], fs=f.samplerate, btype="bandpass", output="sos")
    x, y = signal.sosfiltfilt(sos, raw, axis=0).T
    center = len(x)//2
    half = f.samplerate//2000
    limit = round(.0069*f.samplerate)
    ref = x[center-half:center+half]
    data = y[center-half-limit:center+half+limit]
    power = np.correlate(data**2, np.ones(len(ref)))
    product = np.correlate(data, ref)
    sim = abs(product)/np.maximum(np.sqrt(power*(ref@ref)), 1e-20)
    return (np.argmax(sim)-limit)*1e6/f.samplerate


def recheck(path, rows):
    errors, passed = [], []
    with sf.SoundFile(path) as f:
        ticks = {i: native(f, i) for i in sorted({i for r in rows for i, _ in r})}
    good = set()
    for r in rows:
        agree = [i for i, v in r if abs(ticks[i]-v) <= 25]
        good.update(agree)
        a, delta = r[3][1]-r[2][1], r[8][1]-r[7][1]
        loss = [abs(delta), abs(delta-a/4)]
        errors.append(loss)
        if len(agree) == len(r):
            passed.append(loss)
    print("native", len(good), len(ticks), "all", len(errors), *np.mean(errors, 0),
          "confirmed", len(passed), *(np.mean(passed, 0) if passed else []))
    return np.mean(passed, 0) if passed else None


def main(root, log):
    names = {}
    for ln in Path(__file__).with_name("pascal-files.sha256").read_text().splitlines():
        d, n, _, _, sha = ln.split()
        if n.startswith("DASBR"):
            start = datetime.strptime(n[-20:-5], "%Y%m%d_%H%M%S")
        else:
            start = datetime.strptime(n[-17:-5], "%y%m%d%H%M%S")
        names[n] = (f"PASCAL_{int(d):03}", start, sha)
    cases = defaultdict(list)
    for line in log.read_text().splitlines():
        if line.startswith("file "):
            name = line.split()[2]
        if line.startswith("case "):
            case = []
            for token in line.split()[3:]:
                i, lag = token.split(":")
                case.append((int(i), float(lag)*1e6/96000))
            assert len(case) == 9
            cases[name].append(case)
    path = root/"AllDetections_wGPS.csv"
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA
    times = defaultdict(list)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["species"] == "Pm" and r["DriftName"].startswith("PASCAL_"):
                times[r["DriftName"]].append(datetime.fromisoformat(r["UTC"]))
    retained = []
    for n, (d, t, sha) in names.items():
        events = [(q-t).total_seconds() for q in times[d]]
        print(n, sum(0 <= q < 60 for q in events), sum(60 <= q < 120 for q in events))
        if n not in cases:
            continue
        with (root/n).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == sha
        raw, rate = sf.read(root/n)
        x, _ = filtered(raw, rate)
        align(events, x, cases[n])
        del raw, x, _
        answer = recheck(root/n, cases[n])
        if answer is not None:
            retained.append(answer)
    if retained:
        print("confirmed mean", len(retained), *np.mean(retained, 0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    main(args.root, args.log)
