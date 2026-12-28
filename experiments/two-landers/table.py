"""Whales heard by both landers at Blake Escarpment, 28 October to 16 November 2019: where each lander puts them, and when each click arrives at either. No fit, no score.

    python3 table.py TRACKS_384.pkl CLICKS_384 TRACKS_705.pkl CLICKS_705 table.csv.gz

TRACKS and CLICKS are the outputs of ../adeon/scan.py. The matching is that of ../lander-moved/both.py (#2968): the pattern of clicks of one whale on either lander, within 6 ms.
Prints counts only, so that the plan can be written before anybody has looked."""
import csv
import datetime as dt
import gzip
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "adeon"))
import lander                                                                                    # noqa: E402

H = 868.0
SAME = 0.006                                                                                     # s
# upright axis of AMAR384 in its own frame, from 28 October and from 5 November (verticals.json of #2968)
UP = {"20191028": (0.89198, -0.05700, -0.44847), "20191105": (0.93998, -0.09598, -0.32745)}


def when(stem):
    return dt.datetime.strptime(stem.split(".")[1], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc).timestamp()


def middle(v):
    m = np.median(v, 0)
    return m / np.linalg.norm(m)


def whales(tracks, clicks):
    x = pickle.loads(Path(tracks).read_bytes())
    out = {}
    for name in x["files"]:
        stem = name.split("/")[-1].replace(".flac", "")
        if not "20191028" <= stem.split(".")[1][:8] <= "20191116" or not x["files"][name][0]:
            continue
        with np.load(Path(clicks) / f"{stem}.npz") as q:
            new, more = lander.whales(q["d"], x["cal"], H)
        az, el = lander.azel(more["direct"], x["cal"]["up"])
        place = {(float(a), float(b)): i for i, (a, b) in enumerate(zip(az, el))}
        for w in new:
            m = np.flatnonzero(w["paired"])
            i = np.array([place[float(a), float(b)] for a, b in zip(w["raw_az"][m], w["raw_el"][m])], int)
            out.setdefault(stem, []).append(dict(t=w["t"], paired=w["paired"], d=more["direct"][i], e=more["echo"][i], g=more["delay"][i]))
    return np.array(x["cal"]["up"]), out


def shift(a, b, most=90.0):
    d = (a[:, None] - b[None]).ravel()
    d = np.sort(d[abs(d) < most])
    if len(d) < 8:
        return 0, 0, 0
    n = np.searchsorted(d, d + 2 * SAME) - np.arange(len(d))
    i = n.argmax()
    far = abs(d - d[i]) > 0.05
    return np.median(d[i:i + n[i]]), n[i], n[far].max() if far.any() else 0


def place(d, e, g, up):
    """bearing round the upright axis, distance along the floor, depth, and whether the echo comes from where it should"""
    az, low = lander.azel(d, up)
    high = lander.azel(e, up)[1]
    r, z = lander.locate(low, g, H)
    return az, r, z, abs(high - np.degrees(np.arctan2(H + z, r))) < 5


def main(t1, c1, t2, c2, out):
    _, A = whales(t1, c1)
    up2, B = whales(t2, c2)
    rows, number = [], 0
    for a in sorted(A):
        up1 = np.array(UP[max(k for k in UP if k <= a.split(".")[1][:8])])
        up1 /= np.linalg.norm(up1)
        for b in sorted(B):
            gap = when(a) - when(b)
            if not 0 < gap < 540:
                continue
            found = []
            for i, w in enumerate(A[a]):
                for j, v in enumerate(B[b]):
                    x, y = w["t"] + gap, v["t"][v["t"] > gap - 100]
                    x = x[x < 640]
                    if len(x) >= 15 and len(y) >= 15:
                        s, n, m = shift(x, y)
                        if n >= 12 and n >= 2 * m and 49 < s < 53:
                            found.append((n, s, i, j))
            one, two = set(), set()
            for n, s, i, j in sorted(found, reverse=True):
                if i in one or j in two:
                    continue
                one.add(i), two.add(j)
                w, v = A[a][i], B[b][j]
                x, y = (w["t"] + gap)[w["paired"]], v["t"][v["paired"]]
                if not len(x) or not len(y):
                    continue
                p = abs(x[:, None] - s - y[None]).argmin(1)
                ok = np.flatnonzero(abs(x - s - y[p]) < 2 * SAME)                                # wider than the match, a whale moves within the overlap
                for q in np.unique(x[ok] // 30):
                    k = ok[x[ok] // 30 == q]
                    if len(k) < 5:
                        continue
                    az1, r1, z1, ok1 = place(middle(w["d"][k])[None], middle(w["e"][k])[None], np.array([np.median(w["g"][k])]), up1)
                    az2, r2, z2, ok2 = place(middle(v["d"][p[k]])[None], middle(v["e"][p[k]])[None], np.array([np.median(v["g"][p[k]])]), up2)
                    if ok1[0] and ok2[0]:
                        rows.append([number, a, b, f"{when(b) + np.median(y[p[k]]):.1f}", len(k)] + [f"{f[0]:.2f}" for f in (az1, r1, z1, az2, r2, z2)] + [f"{np.median(x[k] - y[p[k]]):.5f}"])
                number += 1
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("whale recording_384 recording_705 time clicks bearing_384 distance_384 depth_384 bearing_705 distance_705 depth_705 later_at_384".split())
        w.writerows(rows)
    print(f"{len(rows)} windows of 30 s, {len({r[0] for r in rows})} whales, {len({(r[1], r[2]) for r in rows})} pairs of recordings, {len({r[1].split('.')[1][:8] for r in rows})} days")


if __name__ == "__main__":
    main(*sys.argv[1:6])
