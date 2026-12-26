"""T-300. Check turn forecasts against event timestamps and durations."""
import argparse
import gzip
import hashlib
import importlib.util
from pathlib import Path
import struct

import numpy as np
import rdata

from .buzz_turn_recency import compare, ffi, level, plots, variants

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
        result[tag] = start[take], np.where(ok, duration[take], np.nan)
    return result


def versions(path, pdf, folder, tracks, events):
    spec = importlib.util.spec_from_file_location(
        "overview", Path(__file__).parent/"slow-click-hunt-over"/"plots.py")
    svg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(svg)
    m = rdata.read_rda(path)["mtab"]
    result = {"detail": variants(path, pdf, tracks)["filled"]}
    for method in ("overview", "svg", "events"):
        result[method] = tracks.copy()
    for tag, page in (("244a", 218), ("255b", 298)):
        t, d, f, z, rows, ready = tracks[tag]
        zero = (m.iloc[rows-1].BUZZ_pres == 0).fillna(False).to_numpy(bool)
        day = t[0]//86400000*86400
        sources = {"overview": day+plots.page((pdf, page))[1][:, 0],
                   "svg": day+svg.read(str(folder/f"{page}.svg"))["marks"]["buzz"][:, 0],
                   "events": events[tag][0]}
        for method, seconds in sources.items():
            starts = np.sort(seconds*1000)
            if method == "events":
                starts = np.rint(starts)
            add = zero & (np.searchsorted(starts, t) < np.searchsorted(starts, t+60000))
            fixed = np.where(add, 1., z)
            result[method][tag] = t, d, f, fixed, rows, ready
            changed = np.flatnonzero(fixed != result["detail"][tag][3])
            print("changes", method, tag, int(add.sum()), rows[changed])
            for j in changed:
                for key, times in sources.items():
                    lag = times-t[j]/1000
                    print("edge", rows[j], key, lag[np.abs(lag).argmin()])
    return result


def attribute(out, scores, tracks, events):
    hit = np.zeros((len(out), 63), bool)
    for r in out[out.y == 1].itertuples():
        t, _, _, _, rows, _ = tracks[r.B]
        extreme = t[r.b_row-rows[0]]/1000+r.peak
        start, length = events[r.B]
        end = start+length
        grid = extreme+np.arange(-30, 31)
        hit[r.Index, :61] = ((start[:, None] <= grid) & (grid < end[:, None])).any(axis=0)
        hit[r.Index, 61] = ((start <= extreme-3) & (extreme+3 < end)).any()
        hit[r.Index, 62] = ((start <= extreme+3) & (extreme-3 < end)).any()
        print("peak", r.B, r.b_row, int(r.z), r.peak, *hit[r.Index, [30, 61, 62]].astype(int))
    savings = scores[:, [0]]-scores[:, [1, 3]]
    for name, g in [*out.groupby("pair"), ("all", out)]:
        h = hit[g.index]
        weight = level.weights(g).to_numpy()[:, None]
        remain = (~h).T @ (weight*savings[g.index])
        for k, label in [(30, "at"), (61, "through"), (62, "possible")]:
            print(label, name, g.y.sum(), h[:, k].sum(), int(g.z[h[:, k]].sum()), *remain[k])
        counts = h[:, :61].sum(axis=0)
        print("shifts", name, counts.mean(), (counts >= counts[30]).sum(),
              *remain[:61].mean(axis=0))


def run(path, pdf, folder, osf):
    original = level.load(path, True, level.TEST+[("255d",)])
    events = intervals(osf)
    curves = ffi.load(pdf, original)
    for key, tracks in versions(path, pdf, folder, original, events).items():
        frames = level.cases(tracks, level.TEST)
        data = ffi.analyze(tracks, frames, curves, 6.1, True, 0, False)
        out, scores = compare(data, tracks, key, True)
        if key == "detail":
            ref = data
            reference = tracks
        else:
            cols = ["b_row", "cue_row", "y"]
            np.testing.assert_array_equal(ref[cols], data[cols])
            changed = {i for name, (_, _, _, z, rows, _) in tracks.items()
                       for i in rows[z != reference[name][3]]}
            histories = sum(any(i-k in changed for k in range(5)) for i in data.cue_row)
            print("affected", key, "own", sum(a != b for a, b in zip(ref.own, data.own)),
                  "latest", sum(ref.z != data.z), "five", histories)
        if key == "events":
            attribute(out, scores, tracks, events)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("path", "pdf", "folder", "osf"):
        parser.add_argument(item, type=Path)
    run(**vars(parser.parse_args()))
