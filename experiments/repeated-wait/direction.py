"""Check the annotated run on the other three hydrophones of each buoy."""
import argparse
import csv
from collections import defaultdict
import hashlib
from itertools import combinations
from pathlib import Path
from runpy import run_path

import h5py
import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).parent
audit = run_path(str(HERE/"audit.py"))
reader = run_path(str(HERE.parent/"lead_download.py"))
delay = run_path(str(HERE.parent/"lead_local.py"))["delay"]


def recordings(root, local):
    name = reader["FILES"][0][0]
    hashes = {k: v for v, k in (s.split() for s in (HERE/"local.sha256").read_text().splitlines())}
    src = None
    for b in "BCD":
        dest = root/f"wait-local-{b}.npy"
        if dest.exists():
            data = np.load(dest, allow_pickle=False)
        else:
            if src is None:
                src = root/name if local else reader["Archive"](name)
            with h5py.File(src, "r") as f:
                group = f[f"recorders/Rec-{b}/channels"]
                chans = [group["Tetra-"+k] for k in ("A", "B", "C", "Top")]
                data = np.array([ch[157300000:158200000] if local else src.piece(ch, 1573, 9)
                                 for ch in chans], dtype="<f4")
        assert data.shape == (4, 900000) and hashlib.sha256(data).hexdigest() == hashes[dest.name]
        if not dest.exists():
            with dest.open("xb") as out:
                np.save(out, data, allow_pickle=False)
        yield b, data


def echo_test(t, mark):
    """First-to-fourth span if the paths carry the same four emissions."""
    for required in (True, False):
        spans = []
        for x, mask in zip((t[:8], t[8:]), (mark[:8], mark[8:])):
            spans.append([v-x[i] for i, v in enumerate(x[3:])
                          if not required or all(mask[i:i+4])])
        # Each span has 20 ms endpoint uncertainty. Even if both emitter
        # and receiver move at 15 m/s, the ratio is bounded by (1415/1385)^2.
        excess = [(max(a, b)-2000)*1385**2 - (min(a, b)+2000)*1415**2
                  for a in spans[0] for b in spans[1]]
        print("marked" if required else "all", "spans ms",
              *[(int(min(p))/100, int(max(p))/100) for p in spans], "excluded",
              sum(v > 0 for v in excess), "of", len(excess),
              "min excess ms", round(min(excess)/1385**2/100, 3))
        # Challenge with missed marks on either train. Test all pairs of
        # emission indices, even when both sequences have gaps.
        limits = []
        for n in (2, 3, 4):
            banks = []
            for series, mask in zip((t[:8], t[8:]), (mark[:8], mark[8:])):
                allowed = [x for x, ok in zip(series, mask) if ok or not required]
                banks.append([[v-u for u, v in combinations(c, 2)]
                              for c in combinations(allowed, n)])
            x, y = np.array(banks[0])[:, None, :], np.array(banks[1])[None, :, :]
            possible = ((np.maximum(x, y)-2000)*1385**2 <=
                        (np.minimum(x, y)+2000)*1415**2).all(axis=2)
            limits.append((int(possible.sum()), possible.size))
        print("skips allowed, surviving/total at 2, 3, 4", limits)


def inspect(root, log, local):
    files, rows = audit["read_log"](log)
    clip, = [name for name in files if name.endswith(".wav")]
    audit["check"](root/clip)
    paths = defaultdict(set)
    for status, a, b, *marks in rows[clip]:
        assert status == "scored"
        paths[a].update(marks[:4])
        paths[b].update(marks[4:])
    a, b = [sorted(paths[k]) for k in sorted(paths)]
    assert len(a) == 8 and len(b) == 7
    labels = root/"annotated_no_orca_clicks.csv"
    audit["check"](labels)
    with labels.open(encoding="utf-8-sig") as src:
        spans = [(float(r["onset"]), float(r["offset"])) for r in csv.DictReader(src)
                 if r["species"] == "sperm whale" and r["channelIndex"] == "1"]
    mark = [any(s-.002 <= p[0]/50000 <= e+.002 for s, e in spans) for p in a+b]
    # S87M starts at 1325.14030 s, downloaded S09 slice at 1573 s.
    origin = 24785970
    sos = signal.butter(4, [4000, 20000], "band", fs=100000, output="sos")
    clip_data, fs = sf.read(root/clip, start=origin, frames=900000)
    assert fs == 100000
    for i, (buoy, data) in enumerate(recordings(root, local)):
        raw = signal.sosfilt(sos, data)
        x = signal.sosfilt(sos, clip_data[:, i+1])[100000:-100000]
        y = raw[3, 99900:800100]
        sums = np.r_[0, np.cumsum(y*y)]
        norm = np.sqrt((sums[len(x):]-sums[:-len(x)])*(x@x))
        score = signal.correlate(y, x, mode="valid", method="fft")/norm
        offset = score.argmax()-100
        print(buoy, "offset in samples, correlation", offset, round(score.max(), 6))
        if abs(offset) > 1 or score.max() < .95:
            continue
        times = [2*p[i]-origin+offset for p in a+b]
        print("assigned")
        echo_test(times, mark)
        power = np.convolve(raw[3]**2, np.ones(50), "same")
        centered = [t-200+np.argmax(power[t-200:t+201]) for t in times]
        print("Top recentered, max change us", max(abs(x-y) for x, y in zip(times, centered))*10)
        echo_test(centered, mark)
        lag, ok = np.array([[delay(raw[3], y, t) for y in raw[:3]] for t in times]).transpose(2, 0, 1)
        sep = abs(np.median(lag[:8], axis=0)-np.median(lag[8:], axis=0))
        spread = np.maximum(np.ptp(lag[:8], axis=0), np.ptp(lag[8:], axis=0))
        passed = ok.all() and max(spread) <= 6 and max(sep) >= 10
        print("usable of 45, spread and contrast (us), passed", int(ok.sum()),
              spread*10, sep*10, bool(passed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--local", action="store_true", help="use full local S09 HDF5")
    args = parser.parse_args()
    inspect(args.root, args.log, args.local)
