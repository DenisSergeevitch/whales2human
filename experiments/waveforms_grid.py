"""Independent Q17 replay using 10 ms blocks instead of pulse anchors."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import wave

import numpy as np

PIN = "de394d8e50f0e8d006387ed01a199932bff9f4c4e6337b57e891d2c211eac71d"


def qualifies(raw, channels, radius):
    first = np.frombuffer(raw, dtype="<i2")[::channels]
    if len(set(first[:100])) < 16 and len(np.unique(first)) < 16:
        return False
    a = np.abs(first.astype(int))
    peaks = np.flatnonzero((a[1:-1] > a[:-2]) & (a[1:-1] > a[2:])) + 1
    for i in peaks:
        if radius <= i < len(a)-radius:
            if a[i] > max(a[i-radius:i].max(), a[i+1:i+radius+1].max()):
                return True
    return False


def expand(x, y, i, j, width):
    """Extend a block to the nearest disagreement in either direction."""
    left = min(i, j)
    right = min(len(x)-i, len(y)-j)
    dtype = "<u" + str(width)
    xs = np.frombuffer(x[i-left:i+right], dtype)
    ys = np.frombuffer(y[j-left:j+right], dtype)
    mismatch = np.flatnonzero(xs != ys)*width
    k = np.searchsorted(mismatch, left)
    a = mismatch[k-1]+width if k > 0 else 0
    b = mismatch[k] if k < len(mismatch) else right+left
    return i-left+a, j-left+a, b-a


def read_clips(folder):
    clips = defaultdict(dict)
    digest = sha256()
    for n in range(1, 1502):
        path = folder / f"{n}.wav"
        digest.update(f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n".encode())
        with wave.open(str(path), "rb") as f:
            assert f.getsampwidth() == 2 and f.getnchannels() in (1, 2)
            fmt = f.getframerate(), f.getnchannels()
            clips[fmt][n] = f.readframes(f.getnframes())
    if digest.hexdigest() != PIN:
        raise ValueError("Unexpected S07 WAV set")
    return clips


def search(hz, channels, files):
    width = 2*channels
    step = (hz//100)*width
    # Index 20-frame prefixes on a 10 ms grid. Very quiet sections can be missed.
    starts = defaultdict(list)
    for b, y in files.items():
        for j in range(0, len(y)-step+1, step):
            prefix = y[j:j+20*width]
            if len(set(prefix)) > 2:
                starts[prefix].append((b, j))
    codes = np.array(sorted({int.from_bytes(k[:4], "little") for k in starts}),
                     dtype=np.uint32)
    found = {}
    if not len(codes):
        return found
    for a, x in files.items():
        if len(x) < step:
            continue
        # The probe in the other file is free to start on any sample frame.
        heads = np.ndarray(((len(x)-step)//width+1,), dtype="<u4", buffer=x,
                           strides=(width,))
        pos = np.searchsorted(codes, heads)
        matches = (heads != 0) & (codes[np.minimum(pos, len(codes)-1)] == heads)
        for index in np.flatnonzero(matches):
            i = int(index)*width
            for b, j in starts.get(x[i:i+20*width], ()):
                if a >= b or (a, b) in found:
                    continue
                y = files[b]
                if x[i:i+step] != y[j:j+step]:
                    continue
                p, q, size = expand(x, y, i, j, width)
                if size >= (hz//20)*width and qualifies(x[p:p+size], channels, (hz+999)//1000):
                    assert x[p:p+size] == y[q:q+size]
                    found[a, b] = (hz, p//width, q//width, size//width)
    return found


def main(folder):
    results = {}
    for (hz, nc), files in read_clips(folder).items():
        results.update(search(hz, nc, files))
    print("file1 file2 Hz start1 start2 length")
    groups = {i: i for i in range(1, 1502)}
    for (i, j), values in sorted(results.items()):
        print(i, j, *values)
        a, b = groups[i], groups[j]
        groups = {k: a if v == b else v for k, v in groups.items()}
    sizes = list(Counter(groups.values()).values())
    print("pairs", len(results), "touched", sum(n for n in sizes if n > 1),
          "components", Counter(sizes))
    print("cross-split expectation for file assignment")
    for prob in (.5, .8, .9):
        print(prob, "components", round(sum(1-prob**n-(1-prob)**n for n in sizes), 4),
              "links", round(2*prob*(1-prob)*len(results), 4))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input_dir", type=Path)
    main(p.parse_args().input_dir / "S07")
