"""Checks made AFTER the score was known, by the separate check of the result. None has a vote.

    python3 after.py tables            from the packed tables, without sound
    python3 after.py clicks WORK       from the click lists of hours.py (400 sets of planted rows, 4 processes)"""
import csv
import gzip
import random
import sys
from pathlib import Path

import numpy as np

import table as T

slow, turn = T.slow, T.turn
TAB, OLD = T.HERE / "tables" / "test", T.HERE.parent / "slow-listeners"
day = lambda n: slow.minute(n) // 1440
week = lambda n: (day(n) + 3) // 7
key = lambda n: (n.split(".")[0], day(n))


def packed():
    rd = lambda f: csv.DictReader(gzip.open(TAB / f, "rt"))
    R = {r["recording"]: (int(r["seconds"]), int(r["whales"])) for r in rd("recordings.csv.gz")}
    B, L = {}, {}
    for r in rd("rows.csv.gz"):
        if r["start"] == "0":
            B.setdefault(r["recording"], []).append({k: float(r[k]) for k in ("begin", "end", "bearing")})
    for r in rd("listeners-00.csv.gz"):
        x = np.array([int(c, 36) for c in r["clicks_in_5s"]])
        L.setdefault(r["recording"], []).append((r["who"], float(r["bearing"]), np.pad(x, (0, 130 - len(x)))))
    return R, B, L


def beginnings(rows, sec):
    last, out = -1e9, []
    for v in sorted(rows, key=lambda v: v["begin"]):
        if v["begin"] - last > 90 and 60 <= v["begin"] <= sec - 60:
            out.append(v)
        last = v["begin"]
    return out


def cases(R, B, L):
    out = []
    for n in sorted(L):
        for v in beginnings(B.get(n, []), R[n][0]):
            at = int(np.round(v["begin"] / 5))
            for w, c, x in L[n]:
                if w == "listener":
                    on = x >= 2
                    out.append(dict(rec=n, row=v, bearing=c, on=on, at=at, d=(on[at:at + 12].sum() - on[at - 12:at].sum()) / 12))
    return out


def interval(g, d):
    g = np.unique(g, return_inverse=True)[1]
    M, N = np.bincount(g).astype(float), np.bincount(g, d)
    k = np.random.default_rng(0).integers(0, len(M), (4000, len(M)))
    W = np.array([np.bincount(r, minlength=len(M)) for r in k], float)
    return np.percentile((W @ N) / (W @ M), [2.5, 97.5])


def say(name, d, g):
    c = interval(g, d)
    print(f"{name:62s} {d.mean():+.4f}  95% [{c[0]:+.4f}, {c[1]:+.4f}]  {len(d)} cases")


def tables():
    R, B, L = packed()
    X = cases(R, B, L)
    rec, d = [x["rec"] for x in X], np.array([x["d"] for x in X])
    w, dy = np.array([week(n) for n in rec]), np.array([day(n) for n in rec])
    say("all", d, w)
    print(f"cases down {np.sum(d < 0)}, up {np.sum(d > 0)}, the same {np.sum(d == 0)}")

    print("\nHow long does it last? Each against the minute before the beginning")
    o = []
    for x in X:
        on, at, e, n = x["on"], x["at"], int(np.ceil(x["row"]["end"] / 5)), R[x["rec"]][0] // 5
        b = on[at - 12:at].mean()
        o.append((on[at:max(e, at + 1)].mean() - b, on[e:e + 6].mean() - b if e + 6 <= n else np.nan, on[e:e + 12].mean() - b if e + 12 <= n else np.nan))
    for name, v in zip(("while the row lasts", "30 s after its last slow click", "60 s after its last slow click"), np.array(o).T):
        k = ~np.isnan(v)
        say(name, v[k], w[k])

    print("\nA few weeks or days")
    for name, u, k in (("weeks", w, 3), ("days", dy, 5)):
        low = sorted(np.unique(u), key=lambda q: d[u == q].sum())[:k]
        keep = ~np.isin(u, low)
        say(f"without the {k} {name} that pull down most, of {len(np.unique(u))}", d[keep], w[keep])

    print("\nHow separate are these hours?")
    read, rows = set(), set()
    for s in ("2022", "2024"):
        read |= {key(r["recording"]) for r in csv.DictReader(open(OLD / f"{s}-recordings.csv"))}
        rows |= {day(r["recording"]) for r in csv.DictReader(open(OLD / f"{s}-bouts.csv"))}
    same = np.array([key(n) in read for n in rec])
    say("on a day when T-2038 read this recorder", d[same], w[same])
    say("on other days", d[~same], w[~same])
    print(f"directions with usual clicks in a recording: {np.mean([R[n][1] for n in set(rec)]):.2f} with a case, {np.mean([v[1] for v in R.values()]):.2f} in all {len(R)} read here")
    fresh = np.array([v not in rows for v in dy])
    say(f"dates without a row of T-2038 ({len(set(dy[fresh]))} days)", d[fresh], w[fresh])
    say(f"dates with one ({len(set(dy[~fresh]))} days)", d[~fresh], w[~fresh])
    D = np.unique(dy)
    S, N = np.array([d[dy == q].sum() for q in D]), np.array([(dy == q).sum() for q in D])
    rng, gap, z = np.random.default_rng(1), d[fresh].mean() - d[~fresh].mean(), []
    for _ in range(20000):
        m = np.zeros(len(D), bool)
        m[rng.permutation(len(D))[:len(set(dy[fresh]))]] = True
        z.append(S[m].sum() / N[m].sum() - S[~m].sum() / N[~m].sum())
    print(f"whole days dealt at random 20,000 times: a difference as large as {gap:+.4f}, either way, in {np.mean(np.abs(z) >= abs(gap)):.1%}")


def rows(t, az, snr, low):
    """The rows of slow.bouts with the numbers of their clicks and the times of their slow clicks. Checked against slow.bouts in `clicks`"""
    out = []
    for g in np.arange(-180, 180, 4.0):
        m = abs(turn(az - g)) < 6
        if m.sum() < 5:
            continue
        idx, tt = np.flatnonzero(m), t[m]
        c = np.flatnonzero(np.diff(tt) > 0.7) + 1
        first, last = np.r_[0, c], np.r_[c, len(tt)]
        b, e, s, l, a = slow.events(tt, snr[m], low[m], az[m])
        gap = np.r_[99, b[1:] - e[:-1]]
        ok = (e - b < 0.6) & (gap > 2.5) & (np.r_[gap[1:], 99] > 2.5) & (l > 0.55) & (abs(turn(a - g)) < 4)
        x, ev = b[ok], np.flatnonzero(ok)
        if len(x) < 5:
            continue
        for i in np.split(np.arange(len(x)), np.flatnonzero(np.diff(x) > 20) + 1):
            if len(i) < 5:
                continue
            q = np.diff(x[i])
            u = np.log(q[(q > 3.5) & (q < 9)])
            if len(u) < 4 or len(u) < 0.5 * len(q):
                continue
            r = u - np.array([np.median(u[max(0, k - 2):k + 3]) for k in range(len(u))])
            out.append(dict(begin=x[i[0]], end=x[i[-1]], n=len(i), gap=np.exp(np.median(u)), scatter=np.sqrt(np.mean(np.minimum(abs(r), 0.4) ** 2)),
                            bearing=turn(g + np.median(turn(a[ok][i] - g))), member=np.concatenate([idx[first[ev[j]]:last[ev[j]]] for j in i]), slow=x[i]))
    keep = []
    for v in sorted(out, key=lambda v: (v["scatter"] > 0.12, -v["n"])):
        if not any(abs(turn(v["bearing"] - y["bearing"])) < 10 and v["begin"] < y["end"] + 20 and y["begin"] < v["end"] + 20 for y in keep):
            keep.append(v)
    return [v for v in keep if v["scatter"] < 0.12 and 4.3 < v["gap"] < 8]


G = {}


def change(t, sec, begin):
    on = np.pad(np.histogram(t, np.arange(0, sec + 5, 5))[0] >= 2, (0, 130))
    at = int(np.round(begin / 5))
    return (on[at:at + 12].sum() - on[at - 12:at].sum()) / 12


def planted(seed):
    """One set: the clicks of the rows of recording D are put into recording i, as judge.Data.moved pairs them; the row finder and the listeners are run anew"""
    R, C, groups, loss = G["R"], G["C"], G["groups"], G["loss"]
    rng, dice = random.Random(seed), np.random.default_rng(seed)

    def hide(x, slows):
        keep = np.ones(len(x), bool)
        for s in slows:
            for (a, b), p in loss.items():
                m = (x - s >= a) & (x - s < b)
                keep[m] &= dice.random(m.sum()) >= p
        return x[keep]
    out = []
    for i in groups:
        o = rng.randint(1, len(i) - 1)
        for j, n in enumerate(i):
            d, s = C[n], C[i[(j - o) % len(i)]]
            use = beginnings(s["rows"], R[n][0]) if s["rows"] else []
            if not use:
                continue
            own = slow.listeners(d["t"], d["az"], [v["bearing"] for v in d["rows"]])
            mem = np.unique(np.concatenate([v["member"] for v in s["rows"]]))
            t, az, snr, low = (np.r_[d[k], s[k][mem]] for k in ("t", "az", "snr", "low"))
            q = np.argsort(t, kind="stable")
            t, az = t[q], az[q]
            found = slow.bouts(t, az, snr[q], low[q])
            new = slow.listeners(t, az, [f[5] for f in found])
            slows = np.concatenate([v["slow"] for v in s["rows"]])
            for v in use:
                again = any(abs(f[0] - v["begin"]) < 0.05 and abs(turn(f[5] - v["bearing"])) < 10 for f in found)
                for _, x in own:
                    out.append((0, again, change(x, R[n][0], v["begin"]), change(hide(x, slows), R[n][0], v["begin"])))
                for _, x in new if again else []:
                    out.append((1, 1, change(x, R[n][0], v["begin"]), change(hide(x, slows), R[n][0], v["begin"])))
    a = np.array(out, float)
    k = a[:, 0] == 0
    f = k & (a[:, 1] == 1)
    return a[k, 2].mean(), a[f, 2].mean(), a[f, 3].mean(), a[~k, 3].mean(), a[k, 1].mean()


def clicks(work):
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    R, B, L = packed()
    where = {p.stem: p for p in Path(work).glob("test*/clicks/*.npz")}
    C = {}
    for n in sorted(L):
        t, az, snr, low, _ = T.located(where[n])
        C[n] = dict(t=t, az=az, snr=snr, low=low, rows=rows(t, az, snr, low) if n in B else [])
        assert sorted(round(float(v["begin"]), 2) for v in C[n]["rows"]) == sorted(round(v["begin"], 2) for v in B.get(n, []))
    X = cases(R, B, L)
    S = np.mean([x["d"] for x in X])
    edge = np.arange(-3, 3.01, 0.25)
    H, seen, n_slow = np.zeros(len(edge) - 1), {}, 0
    for x in X:
        c = C[x["rec"]]
        v = min(c["rows"], key=lambda v: abs(v["begin"] - x["row"]["begin"]))
        t = c["t"][abs(turn(c["az"] - x["bearing"])) < 6]
        for s in v["slow"]:
            H += np.histogram(t - s, edge)[0]
        n_slow += len(v["slow"])
        m = (abs(turn(c["az"] - v["bearing"])) < 6) & (c["t"] >= v["begin"] - 30) & (c["t"] < v["begin"] - 0.01) & (c["low"] > 0.55)
        seen[x["rec"], v["begin"]] = m.any()
    H /= H[abs(edge[:-1] + 0.125) > 1].mean()
    print(f"Clicks found from the listener's direction around {n_slow} slow clicks (once per listener), against 1 to 3 s away:")
    loss = {(a, a + 0.25): 1 - H[i] for i, a in enumerate(edge[:-1]) if -0.3 < a < 0.7}
    for (a, b), p in loss.items():
        print(f"  {a:+.2f} to {b:+.2f} s: {-p:+.1%}")
    print(f"a low click from the caller's direction in the 30 s before the beginning: {np.mean(list(seen.values())):.1%} of {len(seen)} beginnings")
    groups = {}
    for n in sorted(L):
        if R[n][0] >= 240:
            groups.setdefault((n.split(".")[0], R[n][0] >= 400), []).append(n)
    G.update(R=R, C=C, loss=loss, groups=[v for _, v in sorted(groups.items()) if len(v) > 1])
    with ProcessPoolExecutor(4, mp_context=get_context("fork")) as p:
        z = np.array(list(p.map(planted, range(400), chunksize=5)))
    print(f"400 sets of rows planted in other recordings. Rows found again: {z[:, 4].mean():.1%} of cases. Score {S:+.4f}")
    for name, v in zip(("as in the plan", "only rows found again", "the same, with the loss above", "listeners chosen anew as well"), z.T):
        a = np.sort(np.r_[v, S])
        print(f"  {name:32s} mean {v.mean():+.4f}, limits {a[10]:+.4f} to {a[-11]:+.4f}, sets below the score {np.sum(v < S)}")


if __name__ == "__main__":
    {"tables": tables, "clicks": clicks}[sys.argv[1]](*sys.argv[2:])
