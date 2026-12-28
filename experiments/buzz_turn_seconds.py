"""T-300. Do prior feeding seconds add to movement and the timing of starts?"""
import argparse
from collections import Counter
import gzip
import hashlib
from pathlib import Path
import struct

import numpy as np
import rdata

from . import buzz_ffi as ffi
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
        result[tag] = np.sort(np.rec.fromarrays([start[take], start[take]+duration[take]],
                                                names="start,end"), order="start")
    return result


def inputs(path, pdf, events):
    tracks = level.load(path, True, level.TEST+[("255d",)])
    raw = rdata.read_rda(path)
    m = raw["mtab"]
    usable = np.asarray(raw["fitBool_baseline"], bool) & m.BUZZ_pres.notna().to_numpy()
    for name, expected in (("244a", 140), ("255b", 117)):
        t, d, f, z, row, valid = tracks[name]
        x = np.rint(events[name]["start"]*1000)
        fix = (m.iloc[row-1].BUZZ_pres == 0).fillna(False).to_numpy(bool)
        fix = fix & (np.searchsorted(x, t) < np.searchsorted(x, t+60000))
        if int(fix.sum()) != expected:
            raise ValueError("Changed event join")
        tracks[name] = t, d, f, np.where(fix, 1., z), row, valid
    data = ffi.analyze(tracks, level.cases(tracks, level.TEST), ffi.load(pdf, tracks),
                       6.1, True, 0, False)
    return tracks, usable, data


def window(events, end, drop):
    left = end-60
    begin, stop = events["start"], events["end"]
    inside = (begin >= left) & (begin < end)
    prior = (begin < left) & (stop > left)
    age = end-begin[inside][-1] if inside.any() else 60.
    # Merge clipped intervals. A continuing annotation contributes only elapsed time.
    edge, total = left, 0.
    take = inside if drop else inside | prior
    for a, b in zip(begin[take], stop[take]):
        right = min(b, end)
        total += max(0., right-max(edge, a))
        edge = max(edge, right)
    return [inside.sum(), age/60, int(prior.any())], total/10


def design(tracks, usable, data, events, shift=0, drop=False, common=False):
    keep, features = [], []
    skipped = Counter()
    for r in data.itertuples():
        t, _, _, _, rows, _ = tracks[r.B]
        end = t[r.b_row-rows[0]]/1000-15
        specs = [(r.A, end), (r.B, end)]
        if common:
            specs.append((r.A, end-60))
        for who, cutoff in specs:
            times, _, _, _, ids, _ = tracks[who]
            limit = round((cutoff-shift)*1000)
            first, last = times.searchsorted([limit-60000, limit-1], side="right")-1
            if (first < 0 or limit > times[-1]+60000
                    or not usable[ids[first:last+1]-1].all()):
                skipped[(r.pair, who, int(r.y))] += 1
                break
        else:
            keep.append(r.Index)
            (a, x), (b, y) = [window(events[k], end-shift, drop) for k in (r.A, r.B)]
            features.append((r.both+[r.z]+a+b, x, y,
                             window(events[r.A], end-shift-60, drop)[1] if common else 0.))
    print("excluded", skipped)
    return data.loc[keep].reset_index(drop=True), features


def score(data, features, label, common):
    context, a, b, earlier = map(np.array, zip(*features))
    x = np.column_stack((np.ones(len(data)), context))
    models = [x, np.column_stack((x, b)), np.column_stack((x, a)),
              np.column_stack((x, b, a))]
    if common:
        models.append(np.column_stack((x, b, earlier)))
    y = data.y.to_numpy()
    logits = np.zeros((len(data), len(models)))
    print("version", label)
    for name, g in data.groupby("pair"):
        train = data.pair.to_numpy() != name
        for j, matrix in enumerate(models):
            beta = level.fit(matrix[train], y[train])
            logits[g.index, j] = matrix[g.index] @ beta
            if j == 3:
                print("coefficient", name, *beta[-2:])
    loss = np.logaddexp(0, logits)-y[:, None]*logits
    for name, g in [*data.groupby("pair"), ("all", data)]:
        w = level.weights(g).to_numpy()
        i = g.index
        print("score", name, len(g), g.y.sum(), (a[i] > 0).sum(), g.y[a[i] > 0].sum(),
              (b[i] > 0).sum(), g.y[b[i] > 0].sum(), *(w @ loss[i]))
        if name != "all":
            h = data[data.pair != name]
            print("omit", name, level.weights(h).to_numpy() @
                  (loss[h.index, 1]-loss[h.index, 3]))
    base = logits[:, 1]
    w = level.weights(data).to_numpy()
    # Any monotone boost anchored at zero is a sum of positive steps.
    for omit in ["none", *sorted(data.pair.unique())]:
        g = data[data.pair != omit]
        seconds = a[g.index]
        residual = level.logistic(base[g.index])-y[g.index]
        grad = level.weights(g).to_numpy()*residual
        thresholds = np.unique(seconds[seconds > 0])
        slopes = np.array([grad[seconds >= t].sum() for t in thresholds])
        print("steps", omit, len(slopes), int((slopes < 0).sum()), slopes.min())


    def slope(k):
        return w @ ((level.logistic(base+k*a)-y)*a)

    lo, hi = 0., 1.
    if not np.any((a > 0) & (y == 0)):
        raise ValueError("No exposed negative case")
    while slope(hi) < 0:
        hi *= 2
    for _ in range(64):
        mid = (lo+hi)/2
        if slope(mid) < 0:
            lo = mid
        else:
            hi = mid
    best = base+lo*a
    print("bound", slope(0), lo, w @ (np.logaddexp(0, best)-y*best))
    for i, r in enumerate(data.itertuples()):
        print("row", r.pair, r.B, r.b_row, r.cue_row, r.y, *context[i, -7:],
              a[i], b[i], earlier[i], *logits[i])


def main(path, pdf, osf):
    events = intervals(osf)
    tracks, usable, data = inputs(path, pdf, events)
    for label, shift, drop, common in [("primary", 0, False, False), ("earlier", 0, False, True),
                                       ("minus", -3, False, False), ("plus", 3, False, False),
                                       ("new", 0, True, False)]:
        score(*design(tracks, usable, data, events, shift, drop, common), label, common)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("path", "pdf", "osf"):
        parser.add_argument(item, type=Path)
    main(**vars(parser.parse_args()))
