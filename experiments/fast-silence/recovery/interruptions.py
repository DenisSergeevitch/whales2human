"""Post hoc check of the ten joint windows. Share the NOAA reader and detector,
but reconstruct and match the probes independently of probe.analyze.
"""
import hashlib
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import FS, GULF, HERE, PINS, Remote, rows
import tracks
import vla

GAINS = (0, -3, 3)
RAMP = np.sin(np.arange(24) * np.pi / 48)**2
TAPER = np.r_[RAMP, np.ones(49), RAMP[::-1]]


def sequence(d, sine):
    beam = d[abs(tracks.sine(d) - sine) <= .03]
    beam = beam[beam[:, 0].argsort()]
    t = beam[:, 0]
    kept = []
    for i, time in enumerate(t):
        if not kept or time - t[kept[-1]] >= .1:
            kept.append(i)
    gaps = np.diff(t[kept])
    valid = (.35 < gaps) & (gaps < 1.6)
    starts = np.flatnonzero(valid[1:] & valid[:-1] & (abs(np.diff(gaps)) < .2 * gaps[1:]))
    triples = [tuple(kept[i:i+3]) for i in starts]
    if len(triples) != (tracks.steady(t)[0] if len(t) else 0):
        raise ValueError("steady count differs")
    return beam, kept, triples


def excerpts(x, d, end):
    beam, _, triples = sequence(d, float(end["sine"]))
    n = len(triples)
    if n < 3 or n != int(end["m-1"]):
        raise ValueError("donor changed")
    samples = []
    for k in (1, 3, 5):
        group = []
        for j in triples[n*k//6]:
            ref, a, b, c = beam[j, :4]
            centers = [round(ref*FS + lag) for lag in (a, 0, b, c)]
            if not group:
                origin = centers[1]
            group.append([(t - origin, x[t-48:t+49, i] * TAPER) for i, t in enumerate(centers)])
        samples.append(group)
    return samples


def minute(x, d, sine, samples, slot, counts):
    raw = sequence(d, sine)[0][:, 0]
    y = x.copy()
    targets = []
    for j in range(9):
        gain = GAINS[(slot + j//3) % 3]
        times = []
        for click in samples[j % 3]:
            for ch, (lag, cut) in enumerate(click):
                at = (2 + 6*j)*FS + lag
                y[at-48:at+49, ch] += cut * 10**(gain/20)
                if ch == 1:
                    times.append(at/FS)
        targets.append((gain, times))
    if abs(y).max() > 1:
        raise ValueError("unexpected clipping")
    mixed, kept, triples = sequence(vla.clicks(y)[0], sine)
    t = mixed[:, 0]
    for gain, times in targets:
        c = counts[gain]
        ids = []
        for time in times:
            if np.any(abs(raw - time) <= .002):
                c["background"] += 1
                continue
            near = np.flatnonzero(abs(t - time) <= .002)
            if len(near):
                ids.append(min(near, key=lambda i: abs(t[i] - time)))
        c["hits"] += len(ids)
        if len(ids) != 3:
            continue
        c["complete"] += 1
        if tuple(ids) in triples:
            c["triples"] += 1
            continue
        # Count each group once per mechanism. They can coincide.
        extra = [i for i in kept if ids[0] < i < ids[2] and i not in ids]
        old = any(np.any(abs(raw - t[i]) <= .002) for i in extra)
        skipped = any(i not in kept for i in ids)
        c["broken"] += 1
        c["prior"] += old
        c["skip"] += skipped
        c["skip_only"] += skipped and not old


def check_file(name, source, pairs, ends, table):
    remote = Remote(source)
    with sf.SoundFile(remote) as stream:
        if (stream.samplerate, stream.channels, stream.subtype) != (FS, 4, "PCM_16"):
            raise ValueError(name)

        @lru_cache(maxsize=20)
        def read(start):
            stream.seek(start * FS)
            x = stream.read(60 * FS, dtype="float32")
            if remote.error or x.shape != (60 * FS, 4):
                raise ValueError((name, start))
            return x, vla.clicks(x)[0]

        for p in pairs:
            key = p["whale_1"] + "/" + p["whale_2"]
            for whale in key.split("/"):
                end = ends[name, whale]
                expected = table[name, whale, key]
                donor = int(end["end"]) - 60
                samples = excerpts(*read(donor), end)
                for side, offset in (("pre", int(p["first_end"])-360), ("post", int(p["second_end"])+60)):
                    counts = {g: Counter() for g in GAINS}
                    for slot in range(5):
                        start = offset + 60*slot
                        if abs(start - donor) < 60:
                            raise ValueError("overlapping donor")
                        minute(*read(start), float(end["sine"]), samples, slot, counts)
                    for gain, c in counts.items():
                        for metric in ("triples", "hits", "background", "complete"):
                            field = f"{metric}_{side}_{gain}"
                            if c[metric] != int(expected[field]):
                                raise ValueError((name, key, whale, field, c[metric], expected[field]))
                    yield key, whale, side, counts[0]
        read.cache_clear()


def main():
    for path, digest in PINS.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
    sources = {Path(q["file"]).stem[5:]: q for q in rows(GULF / "inputs.csv") if "canyon/audio/" in q["file"]}
    ends = {(q["file"], q["whale"]): q for q in rows(HERE.parent / "ends-sound.csv")}
    pairs = [p for p in rows(HERE.parent / "review-moments.csv") if p["kind"] == "joint"
             and abs(float(p["end_1"]) - float(p["end_2"])) >= .06]
    table = {(q["file"], q["whale"], q["window"]): q for q in rows(HERE / "counts.csv") if q["window"] != "own"}
    totals = {"pre": Counter(), "post": Counter()}
    fields = ("hits", "complete", "triples", "broken", "prior", "skip", "skip_only")
    print("0 dB: file pair track side", *fields)
    seen = set()
    for name in sorted({p["file"] for p in pairs}):
        group = [p for p in pairs if p["file"] == name]
        for key, whale, side, c in check_file(name, sources[name], group, ends, table):
            seen.add((name, whale, key, side))
            totals[side].update(c)
            print(name, key, whale, side, *(c[f] for f in fields))
    if len(seen) != 40 or seen != {(*k, side) for k in table for side in totals}:
        raise ValueError("joint panel changed")
    for side, c in totals.items():
        print("total", side, *(c[f] for f in fields))
    print("Matched", len(seen)*len(GAINS)*4, "counts at 0, -3 and +3 dB")


if __name__ == "__main__":
    main()
