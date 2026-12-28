"""For @lwroo on #3512: of the pairs of whales in depth-by-distance, in how many do both tracks have one-to-one matches at AMAR705 for more than half of the clicks behind their distances?

    python3 both_heard.py TRACKS_384.pkl TRACKS_705.pkl    # both-heard.txt. No depth is compared

TRACKS are the outputs of ../adeon/scan.py. "Behind the distance": clicks of the track with a surface echo, whose median distance stands in ../depth-by-distance/whales.csv.
The pattern match of two tracks is that of table.py. A click of one lander counts for one click of the other, nearest first, within 12 ms."""
import csv
import datetime as dt
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "depth-by-distance")]
from table import SAME, shift  # noqa: E402

DAYS = "20191028", "20191116"
when = lambda s: dt.datetime.strptime(s, "%Y%m%dT%H%M%S").replace(tzinfo=dt.timezone.utc).timestamp()


def tracks(path):
    files = pickle.loads(Path(path).read_bytes())["files"]
    out = {k.split("/")[-1].split(".")[1].rstrip("Z"): v[0] for k, v in files.items()}
    return {k: v for k, v in out.items() if DAYS[0] <= k[:8] <= DAYS[1]}


def one_to_one(x, y):
    """which clicks x have a click y of their own within 12 ms, nearest pairs first"""
    hit, used = np.zeros(len(x), bool), np.zeros(len(y), bool)
    gap = abs(x[:, None] - y[None])
    for q in np.argsort(gap, axis=None):
        i, j = divmod(q, len(y))
        if gap[i, j] >= 2 * SAME:
            break
        if not hit[i] and not used[j]:
            hit[i] = used[j] = True
    return hit


def main(first, second):
    from distance import Pairs
    A, B = tracks(first), tracks(second)
    R = [q for q in csv.DictReader(open(HERE.parent / "depth-by-distance" / "whales.csv")) if q["deployment"] in ("ble384", "ble705")]
    P = Pairs("development")
    ours = {k for k, q in enumerate(R) if q["deployment"] == "ble384" and DAYS[0] <= q["file"][:8] <= DAYS[1]}
    share, could, lost = {}, {}, 0
    for f in sorted({R[k]["file"] for k in ours}):
        near = [g for g in B if -540 < when(f) - when(g) < 540]
        mine, found = {}, []
        for k in (k for k in ours if R[k]["file"] == f):
            q = R[k]
            fit = [w for w in A.get(f, []) if abs(w["t"].min() - float(q["first"])) < 2 and abs(w["t"].max() - float(q["last"])) < 2 and w["paired"].sum() >= 15]
            if len(fit) != 1:
                lost += 1
                continue
            mine[k] = fit[0]
            for g in near:
                gap = when(f) - when(g)
                for j, v in enumerate(B[g]):
                    x, y = fit[0]["t"] + gap, v["t"]
                    x, y = x[(x > -60) & (x < 640)], y[y > gap - 100]
                    if len(x) >= 15 and len(y) >= 15:
                        s, n, m = shift(x, y)
                        if n >= 12 and n >= 2 * m and 49 < s < 53:
                            found.append((n, s, k, (g, j)))
        got, used = {}, set()
        for n, s, k, v in sorted(found, reverse=True, key=lambda q: q[:3]):
            if v in used or v[0] in {u[0] for u in got.get(k, [])}:
                continue
            used.add(v)
            got.setdefault(k, []).append((v[0], v[1], s))
        for k, w in mine.items():
            t = w["t"][w["paired"]]
            hit, inside = np.zeros(len(t), bool), np.zeros(len(t), bool)
            for g in near:
                x = t + when(f) - when(g) - 51
                inside |= (x > 0) & (x < 540)
            for g, j, s in got.get(k, []):
                hit |= one_to_one(t + when(f) - when(g) - s, B[g][j]["t"])
            share[k], could[k] = hit.mean(), inside.mean()
    print(f"{len(ours)} whales of AMAR384 from 28 October to 16 November 2019, {lost} without a track that fits the table")
    x, y = np.array(list(share.values())), np.array(list(could.values()))
    print(f"whales with any click matched {np.sum(x > 0)}, with more than half {np.sum(x > 0.5)}; AMAR705 was recording for more than half of the clicks of {np.sum(y > 0.5)}")
    row = [(a, b, d) for a, b, d in zip(P.i, P.j, P.apart) if a in ours and b in ours]
    print(f"pairs of the test on these days: {len(row)}, both tracks found again {sum(a in share and b in share for a, b, _ in row)}")
    for name, lo, hi in (("all", 0, 99), ("under 2 km", 0, 2), ("2 to 3 km", 2, 3), ("over 3 km", 3, 99)):
        r = [(a, b) for a, b, d in row if lo <= d < hi and a in share and b in share]
        on = [p for p in r if min(could[p[0]], could[p[1]]) > 0.5]
        both = [p for p in r if min(share[p[0]], share[p[1]]) > 0.5]
        some = [p for p in r if min(share[p[0]], share[p[1]]) > 0]
        print(f"  {name}: {len(r)} pairs, AMAR705 recording for more than half of the clicks of both {len(on)}; both matched for more than half {len(both)}, on {len({R[a]['file'][:8] for a, _ in both})} days; both matched at all {len(some)}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
