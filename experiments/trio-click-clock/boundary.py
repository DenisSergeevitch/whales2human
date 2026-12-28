"""Secondary clock comparison from addition.md. Times in integer microseconds."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import TAGS, score, audit_columns

S = 1000000


def sequences(times):
    segments = []
    for t in times:
        if not segments or not 300000 <= t-segments[-1][-1] <= 2*S:
            segments.append([])
        segments[-1].append(t)
    return [(r[0], r[-1]) for r in segments if len(r) >= 4]


def annotated(ids, t, d, labels, tag):
    rows = sorted((round(x*S), round((x+y)*S)) for x, y in zip(
        t[(ids == tag) & (labels == b"RC")], d[(ids == tag) & (labels == b"RC")])
                  if np.isfinite(y) and y > 0)
    runs = []
    for x, y in rows:
        if runs and x <= runs[-1][1]:
            runs[-1][1] = max(y, runs[-1][1])
        else:
            runs.append([x, y])
    return runs


def matches(ref, observed, shift, width):
    i = j = n = 0
    while i < len(ref) and j < len(observed):
        dt = observed[j]+shift*S-ref[i]
        if dt < -width:
            j += 1
        elif dt > width:
            i += 1
        else:
            n += 1
            i += 1
            j += 1
    return n


def cases(clall, archive):
    ids, t, u, d, labels, _ = audit_columns(archive)
    tab = score.tables(archive)
    for tag, raw in score.clicks(clall, TAGS):
        i = TAGS.index(tag)
        m = tab[tag][1]
        mid = round(S*(m[0, 0]+m[-1, 0])/2)
        times = sorted(set(round(x*S) for x in raw[:, 0]))
        obs = sequences(times)
        ref = annotated(ids, t, d, labels, i+2)
        if i == 2:
            end = ref[152][1]
            cue = round(S*(sorted(t[(ids == 3) & (labels == b"SC")])[6]
                           + np.median((u-t)[ids == 3])-np.median((u-t)[ids == 4])))
            assert abs(end-cue-500000) <= 10
            for start, stop in obs:
                if abs(stop-end) <= S:
                    j = times.index(stop)+1
                    delta = times[j]-stop if j < len(times) else None
                    print("target last minus nominal SC (ms)", round((stop-cue)/1000, 1),
                          "next", "missing" if delta is None else "faster" if delta < 300000 else "longer")
        for k, kind in enumerate(("start", "end")):
            for half in (0, 1):
                def keep(x):
                    return (x >= mid) == half and (i != 2 or abs(x-end) > 600*S)
                a = [pair[k] for pair in ref if keep(pair[k])]
                b = [pair[k] for pair in obs if keep(pair[k])]
                yield tag, kind, half, a, b


if __name__ == "__main__":
    print("tag kind half RC trains width_ms zero depth best_nonzero shifts")
    for tag, kind, half, ref, seq in cases(*map(Path, sys.argv[1:])):
        for width in [500, 200, 1000]:
            counts = {x: matches(ref, seq, x, width*1000) for x in range(-30, 31)}
            peak = max(v for k, v in counts.items() if k)
            ties = [k for k, v in counts.items() if k and v == peak]
            print(tag, kind, half, len(ref), len(seq), width, counts[0],
                  counts[[0, -1, -7][TAGS.index(tag)]], peak,
                  ties if len(ties) <= 5 else f"{len(ties)} tied")
