"""After the score of learn.py: whales heard 20 to 90 minutes earlier help to forecast the pace, companions do not. Is it the same whale, heard before?

    python3 learn_after.py [FOLDER with 2022-peaks.csv, 2023-peaks.csv, 2024-peaks.csv and who.py of #2310]

The earlier whale is taken from one bearing or from another one. At the Northeast Channel it can also be known by the spacing of its pulses."""
import sys

import numpy as np

import forecast as F
import learn as L

NEW = F.FILES["test"][1]
ALL = F.FILES["development"][1] + NEW


def pairs(name, pick):
    """rows of the pace: what comes, the own past, the mean pace of the earlier whales that pick lets through"""
    v, b, _, rec, site = F.table("pace", name)
    hour = F.stamp(rec)
    with np.errstate(all="ignore"):
        import warnings
        warnings.simplefilter("ignore")
        v = np.clip(v - F.usual(v, hour, rec, site)[:, None], -F.CUT, F.CUT)
        nxt, last, whole, mid = F.window(v, 1, 2), F.window(v, -2, -1), np.nanmean(v, 1), np.nanmedian(b, 1)
        P = {m: L.past(v, m) for m in range(1, 28)}
    out = []
    for i in np.flatnonzero(np.isfinite(whole)):
        S = np.flatnonzero((site == site[i]) & np.isfinite(whole) & (hour < hour[i]))
        S = S[(hour[i] - hour[S] >= F.HOUR[0]) & (hour[i] - hour[S] <= F.HOUR[1])]
        S = S[pick(name, rec, mid, i, S)] if len(S) else S
        if not len(S):
            continue
        for m in range(1, 28):
            if np.isfinite(nxt[i, m]) and np.isfinite(last[i, m]):
                out.append((name, rec[i], site[i] + rec[i].split(".")[1][:8], nxt[i, m], np.r_[np.nan_to_num(P[m][i]), last[i, m]], whole[S].mean()))
    return out


def score(lab, pick, names=ALL, show=NEW):
    c = {a: np.array(x) for a, x in zip("name rec day y own earlier".split(), zip(*(r for n in names for r in pairs(n, pick))))}
    c["share"] = np.ones(len(c["y"]))
    g = {w: np.full(len(c["y"]), np.nan) for w in ("own", "both")}
    for n in show:                                                            # as in learn.py, every set from all others. Straight lines, which do as well as the trees here
        k = c["name"] == n
        for w, X in (("own", c["own"]), ("both", np.c_[c["own"], c["earlier"]])):
            t = {a: x[~k] for a, x in c.items()}
            q = F.weights(t)[:, None]
            g[w][k] = X[k] @ np.linalg.solve((X[~k] * q).T @ X[~k] + 1e-6 * np.eye(X.shape[1]), (X[~k] * q).T @ t["y"])
    k = np.isin(c["name"], show)
    print(f"  {lab:52s}", L.more({a: x[k] for a, x in c.items()}, g["both"][k], g["own"][k]))


def away(lo, hi):
    return lambda name, rec, mid, i, S: (abs(F.turn(mid[S] - mid[i])) >= lo) & (abs(F.turn(mid[S] - mid[i])) < hi)


if __name__ == "__main__":
    print("what the mean pace of whales heard 20 to 90 minutes earlier adds to the own past, all places")
    for lo, hi in ((0, 181), (0, 15), (15, 45), (45, 90), (90, 181)):
        score(f"earlier whale {lo} to {min(hi, 180)} degrees away", away(lo, hi))
    if len(sys.argv) > 1:
        sys.path.insert(0, sys.argv[1])
        import who as W
        D = {f"northeast-{n}": W.load(n) for n in ("2022", "2023", "2024")}
        at = {}
        for n, d in D.items():
            for x, (r, w) in enumerate(zip(d["rec"], d["bearing"])):
                at[n, r, round(float(w), 1)] = x

        def voice(want):
            def pick(name, rec, mid, i, S):
                d = D[name]
                a = at.get((name, rec[i], round(float(mid[i]), 1)))
                out = np.zeros(len(S), bool)
                if a is None or not np.isfinite(d["best"][a, 0]):
                    return out
                for n, j in enumerate(S):
                    b = at.get((name, rec[j], round(float(mid[j]), 1)))
                    if b is None or not np.isfinite(d["best"][b, 0]):
                        continue
                    gap = abs(d["best"][a, 0] - d["best"][b, 0])
                    two = gap > W.OTHER and not W.shows(d["peaks"][a], d["best"][a, 1], d["best"][b, 0]) and not W.shows(d["peaks"][b], d["best"][b, 1], d["best"][a, 0])
                    out[n] = gap < W.SAME if want == "same" else two
                return out
            return pick
        names = tuple(D)
        print("entrance of the Gulf of Maine, three seasons, whales with a clear pulse spacing")
        score("the same whale by its pulses", voice("same"), names, names)
        score("surely another whale", voice("other"), names, names)
