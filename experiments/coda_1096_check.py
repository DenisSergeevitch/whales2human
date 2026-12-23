"""T-1096 independent 64-sample rolling-sum sieve with full comparisons."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile

L = 64


def recount(path):
    # A sum need only be a necessary condition. Reject collisions by exact bytes.
    stats = Counter()
    with soundfile.SoundFile(path) as f:
        assert f.subtype == "PCM_16" and f.channels == 1 and f.samplerate == 60000
        for offset in range(0, len(f)-2*L+1, 500000):
            f.seek(offset)
            chunk = f.read(500000+2*L-1, dtype="float64")
            v = np.rint(chunk*32768).astype("<i2")
            prefix = np.empty(len(v)+1, dtype=np.int64)
            prefix[0] = 0
            np.cumsum(v, dtype=np.int64, out=prefix[1:])
            rolling = prefix[L:]-prefix[:-L]
            same_sum = np.flatnonzero(rolling[L:] == rolling[:-L])
            stats.update(boundaries=len(v)-2*L+1, equal_sum=len(same_sum))
            for k in same_sum:
                left, right = v[k:k+L], v[k+L:k+2*L]
                if np.array_equal(left, right):
                    stats["raw"] += 1
                    stats["nonzero"] += int(np.any(left))
                    distinct = set(map(int, left))
                    if len(distinct) >= 16 and distinct.isdisjoint({-32768, 32767}):
                        stats["eligible"] += 1
        assert stats["boundaries"] == len(f)-2*L+1
    return stats


def run(directory, manifest):
    joint = Counter()
    files = manifest.read_text().strip().splitlines()
    assert len(files) == 27
    for row in files:
        code, filename = row.split()
        path = directory/Path(filename).name
        if sha256(path.read_bytes()).hexdigest() != code:
            raise ValueError("Pinned FLAC required")
        c = recount(path)
        joint.update(c)
        print(path.stem, dict(c), flush=True)
    print("L=64", {k:joint[k] for k in ("boundaries", "equal_sum", "raw", "nonzero", "eligible")})


if __name__ == "__main__":
    manifest = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name("may-audio.sha256")
    run(Path(sys.argv[1]), manifest)
