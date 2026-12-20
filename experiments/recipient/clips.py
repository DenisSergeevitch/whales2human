"""Read the pinned WhAM collection. Keep union times in native, multichannel frames."""
from collections import defaultdict
import hashlib
from math import ceil
import wave

import numpy as np
from scipy.ndimage import maximum_filter1d

WAV_HASH = "69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea"


def check(folder):
    h = hashlib.sha256()
    for i in range(1, 1502):
        name = f"{i}.wav"
        with (folder / name).open("rb") as f:
            h.update(hashlib.file_digest(f, "sha256").digest())
    if h.hexdigest() != WAV_HASH:
        raise ValueError("Expected orrp/DSWP a2e5d6dd")


def extract(paths, folder):
    """Optional unpacker for the two public Parquet parts. Never overwrite a WAV."""
    import pyarrow.parquet as pq

    digests = ("88b7c60109c41e3be1b4583ca84321d325304c3def30e3ef7b23554c84ce9804",
               "921eb4a2836a6fed4017d4f5df4001986682adde3b5a22f1e4dd775bd09af1fa")
    for path, digest in zip(paths, digests, strict=True):
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("Unexpected Parquet version. Use the original WAVs.")
    folder.mkdir(parents=True, exist_ok=False)
    allowed = {f"{i}.wav" for i in range(1, 1502)}
    for path in paths:
        for batch in pq.ParquetFile(path).iter_batches(batch_size=20):
            for row in batch.to_pylist():
                item = row["audio"]
                name = item["path"]
                allowed.remove(name)
                with (folder / name).open("xb") as f:
                    f.write(item["bytes"])


def pcm(folder, number):
    with wave.open(str(folder / f"{number}.wav")) as f:
        if f.getsampwidth() != 2:
            raise ValueError(number)
        data = np.frombuffer(f.readframes(f.getnframes()), "<i2")
        return f.getframerate(), data.reshape(-1, f.getnchannels())


def components(folder):
    """Propose alignments with local maxima, then verify every shared frame."""
    buckets = defaultdict(list)
    candidates = defaultdict(set)
    for i in range(1, 1502):
        with wave.open(str(folder / f"{i}.wav")) as f:
            buckets[f.getframerate(), f.getnchannels()].append(i)
    for (fs, _), numbers in buckets.items():
        previous = defaultdict(list)
        for i in numbers:
            _, x = pcm(folder, i)
            y = np.abs(x[:, 0].astype(np.int32))
            local = maximum_filter1d(y, 2*ceil(.003*fs)+1)
            for p in np.flatnonzero((y == local) & (y > 0)):
                if p < 5 or p+5 > len(y) or y[p] <= max(y[p-1], y[p+1]):
                    continue
                key = x[p-5:p+5].tobytes()
                for j, q in previous[key]:
                    if j != i:
                        candidates[j, i].add(int(q-p))
                previous[key].append((i, p))
    edges = defaultdict(list)
    for (i, j), offsets in candidates.items():
        fs, x = pcm(folder, i)
        _, y = pcm(folder, j)
        for shift in offsets:
            a, b = max(0, shift), min(len(x), len(y)+shift)
            if (b-a >= .050*fs and np.array_equal(x[a:b], y[a-shift:b-shift])
                    and len(np.unique(x[a:b, 0])) >= 16):
                edges[i].append((j, shift))
                edges[j].append((i, -shift))
    groups = {}
    seen = set()
    for start in range(1, 1502):
        if start in seen:
            continue
        pending, offsets = [(start, 0)], {}
        while pending:
            i, x = pending.pop()
            if i in offsets:
                if x != offsets[i]:
                    raise ValueError("Inconsistent shared PCM offsets")
                continue
            offsets[i] = x
            pending.extend((j, x+lag) for j, lag in edges.get(i, []))
        seen.update(offsets)
        first = min(offsets.values())
        groups[start] = {i: x-first for i, x in sorted(offsets.items())}
    print("Shared pairs, affected files, groups including singletons",
          sum(map(len, edges.values()))//2, len(edges), len(groups))
    return groups
