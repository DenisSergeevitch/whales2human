"""Retrieve possible excerpts for #506. No inference of clip identity from timing."""
import argparse
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recipient import clips
from rhythm_return import load, SECOND
from two_tag_audio import filtered, peaks, residuals

EXAMPLES = {
    "Near_field_audioclip.flac": "04e75c4331cd52ff1dc3bf1b1ea9f1b675256dcac246c95d89f0b04cb4209636",
    "Clicks_example.wav": "8b097aaf1a3b674213e5e3e44f4ec9351305e60e0fc79ba5f0de5f2df63f6043",
}


def offsets(row, reverse=False):
    gaps = row.gaps[::-1] if reverse else row.gaps
    return np.array([float(t / SECOND) for t in accumulate(gaps, initial=0)])


def compare_neighbours(rows, fs, frames, points, origins, clip, ch, details):
    """Do the same offsets predict either neighbouring series in the same channel?"""
    for no in (892, 894):
        times = offsets(rows[no]) + float((rows[no].t - rows[893].t) / SECOND)
        for origin in origins:
            where = origin + times * fs
            covered = (where >= 0) & (where <= frames - 1)
            good = [np.any(abs(points - t) <= .00015 * fs) for t in where[covered]]
            if details or all(covered):
                print("neighbour", clip, ch, origin, no, "covered, matched", sum(covered), sum(good))


def main(root, unpack, examples, details):
    folder = root / "wav"
    if unpack:
        clips.extract([root / f"{i}.parquet" for i in (0, 1)], folder)
    clips.check(folder)
    rows = {r.row: r for r in load(root)}
    target = rows[893]
    real = offsets(target)
    patterns = {"actual": real, "reversed": offsets(target, True),
                "delayed": real + [0, 0, .030, .030, .030]}
    counts, files, channels = Counter(), defaultdict(set), defaultdict(set)
    pairs, single, formats, controls = Counter(), Counter(), Counter(), Counter()
    crops = []

    def scan(clip, rate, pcm, groups, stereo=False):
        radius = round(rate / 1000)
        amp = filtered(pcm, rate)
        marks = peaks(amp, radius)
        if stereo:
            loose = maximum_filter1d(amp, 2 * radius + 1, axis=0) == amp
        for name, pattern in patterns.items():
            ungated = []
            for ch, track in enumerate(marks.T, 1):
                pts = np.flatnonzero(track)
                err = residuals(pts, rate, pattern)
                outer = np.max(err[:, [2, 3, 4]], axis=1)
                full = np.maximum(outer, err[:, 1])
                for tol in (.15, 1.):
                    for part, scores in (("outer", outer), ("five", full)):
                        n = np.count_nonzero(scores <= tol)
                        for group in groups:
                            key = group, name, tol, part
                            counts[key] += n
                            if n:
                                files[key].add(clip)
                                channels[key].add((clip, ch))
                if name == "actual":
                    hits = pts[full <= .15]
                    if hits.size:
                        print("tight", clip, rate, ch, *hits)
                        compare_neighbours(rows, rate, len(pcm), pts, hits, clip, ch, details)
                    if clip in (1258, 1260):
                        ref = offsets(rows[{1258: 56, 1260: 58}[clip]])
                        scores = residuals(pts, rate, ref).max(axis=1)
                        for tol in (.15, 1.):
                            if np.any((scores <= tol) & (abs(pts / rate - .5) <= .001)):
                                controls[clip, tol] += 1
                if stereo:
                    raw = np.flatnonzero(loose[:, ch-1])
                    ungated.append(raw[residuals(raw, rate, pattern).max(axis=1) <= .15])
            if stereo:
                a, b = ungated
                single[name] += int(bool(a.size or b.size))
                if np.any(abs(a[:, None] - b) <= radius):
                    pairs[name] += 1
                    print("ungated stereo candidate", clip, name)

    for i in range(1, 1502):
        rate, pcm = clips.pcm(folder, i)
        formats[rate, pcm.shape[1]] += 1
        stereo = rate == 120000 and pcm.shape[1] == 2
        if any(abs(len(pcm) - (1 + d) * rate) <= 2
               for d in (real[-1], float(target.duration / SECOND))):
            crops.append(i)
        scan(i, rate, pcm, ["all", "120k"] if stereo else ["all"], stereo)
    if examples:
        for name, expected in EXAMPLES.items():
            path = root / "examples" / name
            with path.open("rb") as f:
                if file_digest(f, "sha256").hexdigest() != expected:
                    raise ValueError(name)
            data, rate = sf.read(path, dtype="int16", always_2d=True)
            scan(name, rate, data, [name])
    print("formats", dict(formats), "crop fits", crops)
    print("controls near 0.5 s, channels", dict(controls))
    print("ungated tight stereo files, any/both channels",
          {k: (single[k], pairs[k]) for k in patterns})
    print("group pattern ms marks files channels offsets")
    for key, n in sorted(counts.items()):
        print(*key, len(files[key]), len(channels[key]), int(n))
    if controls != Counter({(k, t): 2 for k in (1258, 1260) for t in (.15, 1.)}):
        raise ValueError("Positive controls failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--unpack", action="store_true", help="requires a new wav directory")
    parser.add_argument("--examples", action="store_true", help="also check two Project CETI files")
    parser.add_argument("--details", action="store_true", help="print partial neighbour coverage too")
    args = parser.parse_args()
    main(args.root, args.unpack, args.examples, args.details)
