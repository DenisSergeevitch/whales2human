"""Read paired cuts from verified originals or from a local range cache."""
from hashlib import sha256
from pathlib import Path
import runpy

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "missed-alternates"
DONOR = "AMAR700.20230714T102138Z.flac"
F = 16000


def design():
    if not __debug__:
        raise RuntimeError("parent checks require assertions")
    script = (PARENT / "check.py").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(script).hexdigest() == "4a6bad1fd410375ff611d79059f2476f3f55d3b949f03720d0e01252dd7cbf89"
    parent = runpy.run_path(str(PARENT / "check.py"))
    queries, _ = parent["design"](parent["labels"]())
    return parent, {name: [q for q in rows if q.target is None or name == DONOR]
                    for name, rows in queries.items() if any(q.target is None for q in rows)}


def grid(t):
    return round(F * t) // 160 * 160


def cuts(root, name, rows, pin):
    centers = set()
    for q in rows:
        mid = (q.a + q.b) / 2
        centers.update(map(grid, (q.a, q.b, mid, mid + q.shift)))
        if q.target is not None:
            centers.add(grid(q.target))
    path = root / name
    data = {}
    if path.exists():
        assert sha256(path.read_bytes()).hexdigest() == pin, name
        with sf.SoundFile(path) as audio:
            assert audio.samplerate == F and audio.channels == 4
            for c in sorted(centers):
                start, stop = max(c - 40000, 0), min(c + 40000, audio.frames)
                audio.seek(start)
                data[c] = audio.read(stop - start, dtype="int32")[:, [0, 3]].T.copy()
    else:
        assert name != DONOR
        with np.load(str(path) + ".npz", allow_pickle=False) as archive:
            data = {c: archive[str(c)] for c in sorted(centers)}
    digest = sha256()
    for c, samples in data.items():
        digest.update(c.to_bytes(8, "little"))
        digest.update(samples.astype("<i4", copy=False).tobytes())
    return digest.hexdigest(), data
