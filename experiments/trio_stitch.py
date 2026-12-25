"""Check and optionally reconstruct the post-score example. No animal identification."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.io import wavfile

RATE = 120000
N = RATE // 100  # 10 ms


def offsets(x, key):
    raw = np.ascontiguousarray(x).tobytes()
    pattern = np.ascontiguousarray(key).tobytes()
    size = len(pattern)//len(key)
    start = raw.find(pattern)
    while start >= 0:
        if start % size == 0:
            yield start//size
        start = raw.find(pattern, start+1)


def joins(before, after):
    return [len(before)-i for i in offsets(before, after[:N])
            if np.array_equal(before[i:], after[:len(before)-i])]


def shape(frames):
    return (frames[1:4]-frames[0])/(frames[4]-frames[0])


def main(root, output):
    csv_file = root/"S01/sperm-whale-dialogues.csv"
    assert sha256(csv_file.read_bytes()).hexdigest() == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    with csv_file.open() as stream:
        calls = dict(enumerate(csv.DictReader(stream), 2))

    def times(i):
        r = calls[i]
        assert int(r["nClicks"]) == 5
        return float(r["TsTo"]) + np.cumsum([0.] + [float(r[f"ICI{k}"]) for k in range(1, 5)])

    manifest = Path(__file__).parent/"lead-runs/clips.sha256"
    files = {int(Path(f).stem): (root/f, digest)
             for digest, f in map(str.split, manifest.read_text().splitlines())}

    def checked(i):
        p, sha = files[i]
        assert sha256(p.read_bytes()).hexdigest() == sha
        rate, samples = wavfile.read(p)
        assert rate == RATE and samples.shape[1] == 2
        return samples

    a, b = checked(1362), checked(1382)
    overlap, = joins(a, b)
    for name, x, y in (("stereo", a, b), ("left", a[:,0], b[:,0]), ("right", a[:,1], b[:,1])):
        print(name, "join", joins(x,y), "other order", joins(y,x), "backwards", joins(x,y[::-1]))
    print("distinct samples", [len(np.unique(ch)) for ch in a[-overlap:].T])
    first, last = [], []
    for i in files:
        clip = checked(i)
        first.extend((i, j) for j in offsets(clip, b[:N]))
        last.extend((i, j) for j in offsets(clip, a[-N:]))
    print("files and offsets", first, last)
    joined = np.concatenate((a, b[overlap:]))
    assert np.array_equal(joined[:len(a)], a) and np.array_equal(joined[-len(b):], b)
    prior = [shape(times(i)) for i in (177, 172)]
    implied = (times(180)[0]-times(179)[0])*RATE
    print("combined frames", len(joined), "separation in frames", len(a)-overlap,
          "expected", round(implied, 4), "overlap ms", round(1000*overlap/RATE, 6))
    for label, series in zip(("cue","next"), (times(179), times(180))):
        print(label, "relative times ms", np.round((series-times(179)[0])*1000, 4))
    centers = np.rint((np.r_[times(179), times(180)]-times(179)[0]+.5)*RATE).astype(int)
    for channel, track in enumerate(joined.T):
        diff = abs(np.diff(track.astype(float), prepend=0))
        peaks = np.array([i-120+np.argmax(diff[i-120:i+121]) for i in centers])
        print("channel", channel+1, "peaks", *peaks, "delta", *(peaks-centers))
        print("gap ms", round((peaks[5]-peaks[4])/120, 4), "shape distances B C",
              np.round([np.linalg.norm(shape(peaks[:5])-h) for h in prior], 6))
    if output:
        if output.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
            raise ValueError("Keep audio outside this checkout")
        wavfile.write(output, RATE, joined)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    main(args.data, args.out)
