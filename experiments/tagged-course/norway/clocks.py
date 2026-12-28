"""Can the clocks of two tags of one day differ by minutes? The same pings on two tags, and sightings from the ship. No headings are kept.

    python3 clocks.py RDATA      RDATA is Pipeline/experiment_clean.RData of S2648R"""
import gzip
import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import table as T  # noqa: E402

MARKS, SENT, SOUND = 527381899, 2666801, 1.48        # sounds marked on the tags, pings of the ship, km/s


def sec(x):
    return np.datetime64(x, "s").astype(float)


def clock(x):
    return str(np.datetime64(round(float(x) * 10) * 100, "ms"))[11:21]


def hits(x, y, s, near):
    """how many of the times x have one of the times y + s within near seconds"""
    k = np.clip(np.searchsorted(y + s, x), 1, len(y) - 1)
    return int((np.minimum(abs(x - y[k - 1] - s), abs(y[k] + s - x)) <= near).sum())


def best(x, y, far, near=1.0, show=4, apart=4):
    """the clock differences (x less y) that bring most pings together"""
    S = np.arange(-far, far + .01, .25)
    n = np.array([hits(x, y, s, near) for s in S])
    top = []
    for k in np.lexsort((abs(S), -n)):             # of equal counts the smallest difference first
        if all(abs(S[k] - s) > apart for s, _ in top):
            top.append((S[k], n[k]))
        if len(top) == show:
            break
    s = S[(n == n.max()) & (abs(S - top[0][0]) < 2)].mean()
    d = x - y[abs(x[:, None] - y[None] - s).argmin(1)]
    d = d[abs(d - s) < 1.5]
    return f"median {np.median(d):+.1f} s. Most pings together: " + ", ".join(f"{int(q)} at {v:+.1f} s" for v, q in top)


def main(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == T.HASH, "another version of the file"
    d = gzip.decompress(raw)
    m, r = T.frame(d, MARKS, ("ind", "GMTtime", "label")), T.frame(d, SENT, ("ind", "GMTtime", "sfromtot", "range"))
    t = T.frame(d, T.AT, ("Deploy", "datetime", "sfromtot", "depth_min", "Vis_time"))
    print("18 July 2005: pings of the unknown sonar (one about every 29.5 s), by the clocks of the tags")
    P = {}
    for g in "abc":
        i, j = t["Deploy"] == "sw05_199" + g, r["ind"] == "sw05_199" + g
        P[g] = np.sort(r["sfromtot"][j] + (t["datetime"][i] - t["sfromtot"][i])[0])
        k = P[g][(P[g] > sec("2005-07-18T15:00")) & (P[g] < sec("2005-07-18T15:30"))]
        print(f"  {g}: {len(P[g])} pings. Between 15:00 and 15:30: {len(k)}, first {clock(k[0])}, last {clock(k[-1])}")
    P["c"] = P["c"][P["c"] < sec("2005-07-18T16:00")]
    for x, y in ("ba", "ca", "cb"):
        print(f"  {x} less {y}, {len(P[x])} pings, clocks up to 5 h apart:", best(P[x], P[y], 5 * 3600))
    print("2019: pings of the ship, less the time the sound needs from the ship")
    H = {}
    for g in sorted(set(m["ind"][m["label"] == "SON"])):
        x, j = np.sort(m["GMTtime"][(m["ind"] == g) & (m["label"] == "SON")]), (r["ind"] == g) & np.isfinite(r["range"])
        if j.any():
            o = np.argsort(r["GMTtime"][j])
            H[g] = x - np.interp(x, r["GMTtime"][j][o], r["range"][j][o]) / SOUND
    for g in "bc":
        x = m["GMTtime"][(m["ind"] == "sw19_255" + g) & (m["label"] == "SON")]
        print(f"  test pings as marked on sw19_255{g}:", *map(clock, np.sort(x[(x > sec("2019-09-12T15:20")) & (x < sec("2019-09-12T15:32"))])))
    for a, b, start, end, far in (("sw19_255b", "sw19_255c", "12T15:20", "12T15:32", 3600), ("sw19_255b", "sw19_255c", "12T16:00", "12T16:20", 20), ("sw19_255b", "sw19_255d", "12T16:00", "12T16:50", 3600),
                                  ("sw19_255b", "sw19_255d", "12T18:10", "12T18:50", 3600), ("sw19_244a", "sw19_245a", "02T23:10", "03T03:00", 3600)):
        x, y = (H[g][(H[g] > sec("2019-09-" + start)) & (H[g] < sec("2019-09-" + end))] for g in (a, b))
        print(f"  {a} less {b[-4:]}, {start[3:]}-{end[3:]}, {len(x)} and {len(y)} pings, clocks up to {far} s apart:", best(x, y, far, .7))
    x = m["GMTtime"][(m["ind"] == "sw19_259b") & (m["label"] == "SON")]
    j = r["GMTtime"][r["ind"] == "sw19_259b"]
    for a, b, report in (("17T02:00", "17T03:30", "02:34-03:14"), ("17T04:00", "17T05:30", "04:40-05:20")):
        u, v = (q[(q > sec("2019-09-" + a)) & (q < sec("2019-09-" + b))] for q in (x, j))
        print(f"  sw19_259b hears {clock(u.min())}-{clock(u.max())}, pings listed {clock(v.min())}-{clock(v.max())}, report {report}")
    print("sightings of the tagged whale from the ship (time to the nearest one is in the table), against the minutes with a depth under 3 m on the tag")
    A, W = np.arange(-240, 241, 60), []
    for g in sorted(set(t["Deploy"][np.isfinite(t["Vis_time"])])):
        i = (t["Deploy"] == g) & np.isfinite(t["Vis_time"])
        s, v, up = t["datetime"][i], 60 * t["Vis_time"][i], t["depth_min"][i] < 3
        c = np.sort(np.r_[s - v, s + v])
        c = c[[bool((abs(s - q) >= v - .6).all()) for q in c]]
        c = c[np.r_[True, np.diff(c) > .7]]
        c = c[(c > s[0] + 60) & (c < s[-1] - 60)]
        if len(c):
            W.append([g, len(c)] + [np.mean(up[np.clip(np.searchsorted(s, c + a, "right") - 1, 0, None)]) for a in A])
        if g == "sw19_259a":
            e = np.flatnonzero(np.diff(np.r_[False, up, False].astype(int)))
            print("  sw19_259a seen at", ", ".join(map(clock, c)), "| at the surface by the tag:", ", ".join(f"{clock(s[a])[:8]}-{clock(s[b - 1] + 60)[:8]}" for a, b in zip(e[::2], e[1::2])))
    print("  share of sightings at the surface with the tag's clock moved by", *A, "s")
    print(f"  all {len(W)} tags, {sum(w[1] for w in W)} sightings:", *(f"{np.average([w[k] for w in W], weights=[w[1] for w in W]):.2f}" for k in range(2, len(A) + 2)))
    for w in W:
        if w[0] in ("sw19_259a", "sw19_259b"):
            print(f"  {w[0]}, {w[1]} sightings:", *(f"{q:.2f}" for q in w[2:]))


if __name__ == "__main__":
    main(sys.argv[1])
