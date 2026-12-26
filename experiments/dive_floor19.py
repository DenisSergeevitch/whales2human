"""T-1659. One forecast per recipient dive on S160W."""
import argparse
from collections import Counter
import gzip
import hashlib
from pathlib import Path
import struct

import numpy as np

from .dive_floor import M, dives, ms
from . import buzz_level as level

# Same local primitive reader as #3355. No dependency on the other branch.
OSF = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"


def intervals(path):
    # XDR locations from @gulldan, click-imprint/intervals.py (#2648).
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != OSF:
            raise ValueError("Expected S2648R v1")
    base, n = 527381899, 53567
    with gzip.open(path) as f:
        f.seek(base)
        data = f.read(534988661-base+1024)

    def strings(pos, size):
        if struct.unpack_from(">II", data, pos) != (16, size):
            raise ValueError("Unexpected string vector")
        pos += 8
        for _ in range(size):
            kind, length = struct.unpack_from(">Ii", data, pos)
            pos += 8
            if kind & 255 != 9 or not -1 <= length < 65536:
                raise ValueError("Unexpected string")
            yield data[pos:pos+max(0, length)]
            pos += max(0, length)

    def vector(start, dtype):
        pos = start-base
        if struct.unpack_from(">I", data, pos+4)[0] != n:
            raise ValueError("Unexpected event count")
        return np.frombuffer(data, dtype, count=n, offset=pos+8)

    tags = list(strings(data.index(struct.pack(">II", 16, 44), 16+4*n), 44))
    ids = vector(527381907, ">i4")
    start = vector(528025525, ">f8")
    duration = vector(528454145, ">f8")
    buzz = np.array(list(strings(528882689-base, n))) == b"BUZZ"
    result = {}
    for tag in sum(level.TEST, ()):
        take = buzz & (ids == tags.index(("sw19_"+tag).encode())+1)
        if not take.any() or not np.all(np.isfinite(start[take])):
            raise ValueError(tag)
        ok = np.isfinite(duration[take]) & (duration[take] > 0)
        print("events", tag, take.sum(), ok.sum())
        if not ok.all():
            raise ValueError("Unexpected duration")
        result[tag] = [(ms(start[i]+duration[i]), ms(start[i]), i+1, duration[i])
                       for i in np.flatnonzero(take)]
    return result


def choose(t, shift, times, depth, sender, receiver):
    j = times.searchsorted(t-shift, side="right")-1
    if j < 11 or t-shift-times[j] >= M or not np.isfinite(depth[j-11:j+1]).all():
        return "coverage"
    pair = []
    for lag in (1, 6):
        pool = [x for x in sender if lag*M <= t-shift-x[0] < (lag+5)*M]
        if not pool:
            return f"missing{lag}"
        end, start, row, duration = min(pool, key=lambda x: (-x[0], x[1], x[2]))
        if any(e <= t and abs(e-end-shift) <= 1000 and abs(s-start-shift) <= 1000
               for e, s, *_ in receiver):
            return "copy"
        pair.append(("L" if duration >= 10 else "S", row, start+shift, duration))
    return pair


def run(tracks, events, shift):
    means = {}
    for left, right in level.TEST:
        scores = []
        slopes = []
        for a, b in ((left, right), (right, left)):
            at, ad = tracks[a][:2]
            bt, bd, _, _, rows, _ = tracks[b]
            counts = Counter()
            # NaN marks a coverage break, including non-baseline samples.
            for t in dives(dict(zip(bt, bd)), counts):
                i = bt.searchsorted(t)
                cue = choose(t, shift, at, ad, events[a], events[b])
                assert cue == choose(t, shift, at[at+shift <= t], ad[at+shift <= t],
                                     [x for x in events[a] if x[0]+shift <= t],
                                     [x for x in events[b] if x[0] <= t])
                if isinstance(cue, str):
                    counts[cue] += 1
                    continue
                key = ''.join(x[0] for x in cue)
                if i+5 >= len(bt) or not np.isfinite(bd[i:i+6]).all():
                    counts["lost "+key] += 1
                    continue
                counts["score "+key] += 1
                past, actual = [max(bd[j:j+6])-bd[j] for j in (i-5, i)]
                brake = max(0, past-10)
                pred = [past, *(brake if c == "L" else past+10 for c in key), brake]
                err = np.abs(np.array(pred)-actual)
                scores.append(err)
                # Post hoc lower bound on change of MAE per metre of adjustment.
                # Short raises error by h on overpredictions, can save at most h
                # otherwise. A floored long adjustment saves at most h when
                # past > actual and cannot help when past <= actual.
                slope = (1 if past >= actual else -1) if key[0] == "S" else -int(past > actual)
                slopes.append(slope)
                k = bt.searchsorted(cue[0][2])-1
                before = bd[k]-bd[k-1] if k >= 1 else np.nan
                print("case", shift, b, rows[i], key, *(x[1] for x in cue),
                      *(round(float(x), 6) for x in
                        (cue[0][3], cue[1][3], before, bd[i]-bd[i-1], past, actual, *err)))
            print("counts", shift, b, dict(counts))
        if scores:
            means[left] = np.mean(scores, axis=0)
            print("bound", shift, left, sum(slopes), len(slopes))
            print("date", shift, left, len(scores), means[left])
    for omit in [None, *means]:
        subset = [v for key, v in means.items() if key != omit]
        if subset:
            print("omit", shift, omit, np.mean(subset, axis=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("minutes", type=Path)
    parser.add_argument("events", type=Path)
    args = parser.parse_args()
    tracks = level.load(args.minutes, True)
    events = intervals(args.events)
    for shift in (0, -15000, 15000):
        run(tracks, events, shift)
