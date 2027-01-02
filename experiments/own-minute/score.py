"""Would the listener map (T-1667) have shown a whale that answers? The answer is put into the depth record itself, and the map's own code does the rest.

score.py ROOT --plan     made-up tracks only, never an answer in a real track. ROOT holds S06/, clall.txt and retag.csv
score.py ROOT            the score, with the same shares on slid records at its end

Rules: plan.md
"""
import os
import sys
from itertools import permutations
from multiprocessing import get_context
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np                                                     # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "listener-map"), str(HERE.parents[1] / "tools")]
os.environ["S06_REPAIR"] = "faults,end"
import s06                                                             # noqa: E402  records mended and ended where the tag came off

s06.patch()
import data as d                                                       # noqa: E402
import gap                                                             # noqa: E402,F401  the map as corrected by its owner
import listener_map as m                                               # noqa: E402

KIND = ["deeper", "moves more", "towards the caller"]                  # the map's moves 2, 3 and 4
SPEED, CAP, AFTER, TICK, BACK = 10 / 60, 100., 60, 10, 300
TAGS, N, FEW, JOB = sorted(d.ADD), 999, 299, {}


def built(Z, back=0):
    """tag -> the map's rows, own forecast and surprise for these depth tracks. back: the whale's own movement is read that many seconds earlier"""
    W = {t: m.Whale(m.G["W"][t].t0, z) for t, z in Z.items()}
    L = {}
    for t in TAGS:
        r = m.rows(W[t], 2)
        if not r:
            continue
        k, y, x, n = r
        if back:
            x = earlier(W[t], k, n, back)
            ok = ~np.isnan(x).any(1)
            k, y, x, n = k[ok], y[ok], x[ok], n[ok]
        o = np.c_[m.G["cue"][t][k][:, :6], np.zeros(len(k))] if t in m.G["cue"] else np.c_[np.zeros((len(k), 6)), np.ones(len(k))]
        L[t] = {"t": k, "y": y, "x": x, "own": o}
    return fitted(L)


def fitted(L):
    """the map's own forecast of each date, fitted on the other dates"""
    f, g = m.forecast(L, 2), m.forecast(L, 3)
    for t in L:
        L[t].update(r=(f[t][0], g[t][0], f[t][0]), w=(f[t][1], g[t][1], f[t][1]))
    return L


def earlier(w, t, n, back):
    """the map's 16 numbers on the whale's own movement as they stood `back` seconds before t. Time since the dive began stays as it is at t"""
    z, X, s = w.z, [], t - back
    for i in np.unique(n):
        a, b = w.dive[i]
        u, q = s[n == i], t[n == i]
        old = w.z[slice(*w.dive[i - 1])].max() if i else np.nan
        top = np.maximum.accumulate(z[a:b])[u - a]
        v = np.stack([(z[u] - m.lag(z, u, k)) / k for k in (10, 30, 60, 180)], 1)
        one = np.ones(len(u))
        X.append(np.c_[one, v, np.abs(v), z[u] / 500, (z[u] / 500) ** 2, (top - z[u]) / 100, np.log(q - a), np.log(q - a) ** 2,
                       one * np.isnan(old), (0 if np.isnan(old) else 1) * (np.nan_to_num(old) - z[u]) / 500])
    return np.concatenate(X)


def pairs(L, Z, kind, by, late=0, days=None):
    """as gather() of the map, with the listener's track given: surprise, weight, caller's cues, caller's own movement, listener and its seconds"""
    R = []
    for x, c in permutations(TAGS, 2):
        if x[:8] != c[:8] or c not in m.G["cue"] or x not in L or (days and x[:8] not in days):
            continue
        q, W = L[x], m.G["W"]
        k = q["t"] + W[x].t0 - W[c].t0 + (by[c] if by else 0) + late
        ok = (k >= 330) & (k < len(W[c].z))
        k = np.where(ok, k, 0)
        ok &= m.G["fine"][c][k] & ~np.isnan(W[c].doing[k]).any(1)
        r = q["r"][kind]
        sign = np.ones(len(k))
        if kind == 2:
            ok &= W[c].z[k] >= 200
            sign = np.sign(W[c].z[k] - Z[x][q["t"]])
        R.append((r[ok] * sign[ok], q["w"][kind][ok], m.G["cue"][c][k[ok]], W[c].doing[k[ok]], sign[ok], np.full(ok.sum(), TAGS.index(x)), q["t"][ok]))
    return [np.concatenate(v) for v in zip(*R)]


def score(P, extra=None):
    """cells() of the map: U and V of each cue beyond the own forecast and the caller's own movement. extra: metres added after the fit"""
    r, w, X, D = P[:4]
    if extra is not None:
        r = w * extra
    N_ = np.c_[np.ones(len(r)), D]
    H = (N_ * w[:, None]).T @ N_ + np.eye(N_.shape[1]) * 1e-6
    e = X - N_ @ np.linalg.solve(H, (N_ * w[:, None]).T @ X)
    r = r - w * (N_ @ np.linalg.solve(H, N_.T @ r))
    return np.array([e.T @ r, (e * e * w[:, None]).sum(0)])


def whole(L, Z, kinds=(0, 1, 2), late=0, n=N):
    """estimate in metres and its error for each kind and cue, and p of the largest |z|, from the map's own slid records"""
    null = np.array([[score(pairs(L, Z, k, m.slide(np.random.default_rng([1, s])), late)) for k in kinds] for s in range(n)])
    return m.summary(np.array([score(pairs(L, Z, k, None, late)) for k in kinds]), null)


def answered(Z, kind, cue, sign, by=None, speed=SPEED, cap=CAP, after=AFTER):
    """The tracks of whales that answer: how many metres each is moved, second by second."""
    out = {}
    for x in TAGS:
        z, w = Z[x], m.Whale(m.G["W"][x].t0, Z[x])
        low = np.minimum(0., 200. - z)                                 # the answer never lifts it above 200 m, second by second
        D, n = np.zeros(len(z)), np.arange(len(z))
        heard = []
        for c in TAGS:
            if c != x and c[:8] == x[:8] and c in m.G["cue"]:
                on = np.r_[0, np.cumsum(m.G["cue"][c][:, cue] > 0)]
                k = n + m.G["W"][x].t0 - m.G["W"][c].t0 + (by[c] if by else 0)
                end = len(on) - 1
                heard.append((np.where((k >= 0) & (k < end), on[np.clip(k + 1, 0, end)] - on[np.clip(k - after, 0, end)], 0) > 0, k, m.G["W"][c].z))
        for (a, b), last in zip(w.dive, w.turn):
            first = a + int(np.argmax(z[a:b] >= 200))
            ticks, now, path = np.arange(first, last + 1, TICK), 0., []
            for t in ticks:
                now = max(now, low[t])
                path.append(now)
                vote = 0
                for on, k, zc in heard:
                    if on[t]:
                        if kind == 2:
                            gap_ = zc[k[t]] - z[t] - now
                            vote += np.sign(gap_) if zc[k[t]] >= 200 and abs(gap_) > 1 else 0
                        else:
                            vote += 1
                if vote:
                    step = speed * TICK * np.sign(vote) * sign
                    if kind == 1:
                        v = (z[t] - z[max(t - 60, 0)]) / 60
                        step *= 1 if v >= 0 else -1
                        if sign < 0:                                   # it slows down and does not turn round
                            step = np.sign(step) * min(abs(step), abs(v) * TICK)
                    now = float(np.clip(now + step, -cap, cap))
            s = np.arange(first, last + 1)
            D[s] = np.maximum(np.interp(s, ticks, path), low[s])
            s = np.arange(last + 1, b)
            D[s] = np.maximum(D[last] * np.minimum(z[s] / z[last], 1), low[s])     # given back on the way up
        out[x] = D
    return out


def moved(L, P, D, kind):
    """metres that the answer adds to the map's measure at each row of P"""
    out = np.zeros(len(P[0]))
    for i, x in enumerate(TAGS):
        k = P[5] == i
        if k.any():
            t, y = P[6][k], dict(zip(L[x]["t"], L[x]["y"]))
            add, y = D[x][t + 60] - D[x][t], np.array([y[v] for v in t])
            out[k] = np.abs(y + add) - np.abs(y) if kind == 1 else add * P[4][k]
    return out


def one_cell(a):
    """one cell, both directions: amount, what the map reports, forecast moments taken away and brought by the answer"""
    kind, cue = a
    Z, L, back, n, by, days, past, how, base = (JOB[k] for k in ("Z", "L", "back", "n", "by", "days", "past", "how", "base"))
    P, got = pairs(L, Z, kind, by, days=days), []
    old = score(P)
    for sign in (1, -1):
        D = answered(Z, kind, cue, sign, by, **how)
        U, V = score(P, moved(L, P, D, kind))
        put = U[cue] / V[cue]
        Z2 = {t: Z[t] + D[t] for t in Z}
        if past:
            L2 = built(Z2, back)
        else:
            L2, Z2 = fitted({t: dict(q, y=q["y"] + D[t][q["t"] + 60] - D[t][q["t"]]) for t, q in L.items()}), Z
        if n:
            seen = whole(L2, Z2, (kind,), n=n)[0][0, cue] - base[kind, cue]
        else:
            U, V = score(pairs(L2, Z2, kind, by, days=days))
            seen = U[cue] / V[cue] - old[0, cue] / old[1, cue]
        got.append((put, seen, sum(len(np.setdiff1d(L[t]["t"], L2[t]["t"])) for t in L), sum(len(np.setdiff1d(L2[t]["t"], L[t]["t"])) for t in L2)))
    return np.array(got).T


def shares(Z, L, back=0, n=FEW, by=None, days=None, past=True, only=None, **how):
    """For both directions of an answer, kind by cue, in metres: what it amounts to in the map's measure, and what the map then reports.
    n: slid records on which both maps are centred, 0 for plain slopes. past False: the answer moves the next minute and the own past stays as recorded"""
    out = np.full((4, 2, 3, 9), np.nan)
    JOB.update(Z=Z, L=L, back=back, n=n, by=by, days=days, past=past, how=how, base=whole(L, Z, n=n)[0] if n else None)
    todo = [(k, c) for k in range(3) for c in range(9) if only is None or only[k, c]]
    with get_context("fork").Pool(os.cpu_count()) as pool:
        for (k, c), v in zip(todo, pool.map(one_cell, todo, chunksize=1)):
            out[:, :, k, c] = v
    return out


def ruled(Z, L, **how):
    """shares() under the plan's rule: where an answer amounts to less than 1 m in either direction, the version without an end takes its place.
    Still under 1 m: not tried. Returns amount, share, tried, number of cells from the version without an end, and moments taken away and brought"""
    put, seen, gone, new = shares(Z, L, **how)
    few = (np.abs(put) < 1).any(0)
    if few.any() and how.get("cap", CAP) < 1e9:
        for a, b in zip((put, seen, gone, new), shares(Z, L, only=few, **{**how, "cap": 1e9})):
            a[:, few] = b[:, few]
    tried = (np.abs(put) >= 1).all(0)
    return put, np.where(tried, seen / put, np.nan), tried, few, int(gone.sum()), int(new.sum())


def made_up(sort, seed=0):
    """Invented tracks as long as the real ones: 10 minutes up, then 25 minutes near 750 m. At depth the whale keeps its vertical speed for about three
    minutes (steady), changes it at random every second (restless) or swims up and down every four minutes (wavy)"""
    out = {}
    for i, t in enumerate(TAGS):
        rng, T, z = np.random.default_rng([7, seed, i]), len(m.G["W"][t].z), []
        while sum(map(len, z)) < T:
            z.append(np.abs(rng.normal(1, .3, 600)))
            at = deep = np.clip(rng.normal(750, 100), 500, 950)
            keep = np.exp(-1 / 180) if sort == "steady" else 0.
            size = {"steady": .3 * np.sqrt(1 - keep ** 2), "restless": 2.6, "wavy": 1.}[sort]
            noise, v, path, begin = rng.normal(0, size, 1500), 0., [], rng.uniform(0, 240)
            for j, e in enumerate(noise):
                v = keep * v + e
                at += v + (.8 * np.sin(2 * np.pi * (j + begin) / 240) if sort == "wavy" else 0)
                if not 300 < at < 1100:
                    at, v = np.clip(at, 300, 1100), -v
                path.append(at)
            z += [np.linspace(1, deep, int(deep / 1.2)), np.array(path), np.linspace(at, 1, int(at / 1.3))]
        out[t] = np.concatenate(z)[:T]
    return out


def kept(share, lo, hi):
    """Which 10 m limits hold for an answer in the track: 10 m times the share shown must lie outside the published interval, both ways"""
    return (10 * share[0] > hi) & (-10 * share[1] < lo)


def word(hold, out, tried):
    """the rule of the plan, for the limits of the published map"""
    lost, blank = int((out & tried & ~hold).sum()), int((out & ~tried).sum())
    return "undecided" if blank > 3 else "the limits stand" if lost <= 2 else "too tight" if lost >= 6 else "partly too tight"


def verdict(hold, out, tried):
    return f"{int((out & tried & hold).sum())} of {out.sum()} hold, {int((out & tried & ~hold).sum())} fall, {int((out & ~tried).sum())} not tried -> " + word(hold, out, tried)


def table(a, form="{:6.2f}"):
    for k in range(3):
        print(f"   {KIND[k]:19s} " + " ".join(form.format(v) for v in a[k]))


def report(Z, L, lo, hi, out, **how):
    put, share, tried, few, gone, new = ruled(Z, L, **how)
    hold = kept(share, lo, hi)
    print("   the answer amounts to, m, and its opposite"), table(put[0]), table(put[1])
    print("   share of it that the map shows, and of its opposite"), table(share[0]), table(share[1])
    print(f"   cells whose amount came to less than 1 m, taken from the version without an end: {few.sum()}, still not tried: {(~tried).sum()}")
    print(f"   forecast moments taken away by the 54 answers: {gone}, brought: {new}")
    print(f"   median share {np.median(share[:, tried]):.2f}; {verdict(hold, out, tried)}", flush=True)
    return share, tried, hold


def plain(Z, L, **how):
    _, share, tried, *_ = ruled(Z, L, n=0, **how)
    return share, tried, f"median share {np.median(share[:, tried]):.2f}, {(~tried).sum()} cells not tried"


def main():
    root = Path(sys.argv[1])
    m.load(root / "S06", root / "clall.txt", root / "retag.csv")
    Z = {t: m.G["W"][t].z for t in TAGS}
    L = built(Z)
    b, se, z, p, top, _ = whole(L, Z)
    lo, hi = b - 1.96 * se, b + 1.96 * se
    out = np.maximum(hi, -lo) < 10
    print("cues in order: " + "; ".join(d.CUES))
    print(f"replay of the map on corrected records: 10 m excluded in {out.sum()} of 27")
    if "--plan" in sys.argv:
        print("limits that would hold if every cell showed this share of an answer: "
              + ", ".join(f"{s:.0%}: {int(((10 * s > hi) & (-10 * s < lo) & out).sum())}" for s in (1, .9, .8, .7, .6, .5, .4, .3, .2)))
        L3 = built(Z, BACK)
        s3 = m.summary(np.zeros((3, 2, 9)) + 1, np.array([[score(pairs(L3, Z, k, m.slide(np.random.default_rng([1, s])))) for k in range(3)] for s in range(N)]))
        V = np.array([score(pairs(L3, Z, k, None))[1] for k in range(3)])
        print(f"own movement read {BACK} s earlier: half width of the 95% interval, m, from slid records only")
        table(1.96 * s3[1] * np.sqrt(1 + 1e-9) / np.sqrt(V + 1e-9), "{:6.1f}")
        for sort in ("steady", "restless", "wavy"):
            Z1 = made_up(sort)
            L1 = built(Z1)
            print(f"\nmade-up whales, {sort}")
            report(Z1, L1, lo, hi, out, n=99)
            share, tried, said = plain(Z1, L1, past=False)
            print(f"   the own past left as recorded: {said}; {verdict(kept(share, lo, hi), out, tried)}")
            print(f"   own movement read {BACK} s earlier: {plain(Z1, built(Z1, BACK), back=BACK)[2]}", flush=True)
        return
    print("the map's limits, low and high, m"), table(lo, "{:+6.1f}"), table(hi, "{:+6.1f}")
    words = {}
    for name, how in (("planned", {}), ("no end at 100 m", {"cap": 1e9}), ("5 m a minute", {"speed": SPEED / 2}), ("20 m a minute", {"speed": SPEED * 2}), ("only while the cue lasts", {"after": 0})):
        print("\nanswer: " + name)
        _, tried, hold = report(Z, L, lo, hi, out, **how)
        words[name] = word(hold, out, tried)
        if name == "planned":
            print("   limits that hold"), table(hold & out, "{:6.0f}")
    print("\nthe planned answer on slid records, plain slopes")
    R = []
    for s in range(20):
        share, tried, said = plain(Z, L, by=m.slide(np.random.default_rng([8, s])))
        R.append(share)
        print(f"   slid {s}: {said}", flush=True)
    R = np.array(R)
    tried = (~np.isnan(R[:, 0])).sum(0) >= 10
    print("   records in which each cell was tried"), table((~np.isnan(R[:, 0])).sum(0), "{:6.0f}")
    R = np.ma.median(np.ma.masked_invalid(R), 0).filled(np.nan)
    print("   median share of each cell over the records in which it was tried"), table(R[0]), table(R[1])
    print("   " + verdict(kept(R, lo, hi), out, tried))
    first = words.pop("planned")
    other, slid = sum(w != first for w in words.values()), word(kept(R, lo, hi), out, tried)
    print(f"\nDECIDES: {first}; {other} of 4 other answers lead to another row; slid records: {slid} -> "
          + (first if out.sum() == 21 and other < 2 and slid == first else "undecided") + ". The second program has to agree.")
    print(f"\nthe own past left as recorded: {plain(Z, L, past=False)[2]}")
    days = sorted({t[:8] for t in TAGS})
    for day in days:
        print(f"plain slopes without {day}: {plain(Z, L, days=[x for x in days if x != day])[2]}", flush=True)
    print(f"\nown movement read {BACK} s earlier")
    L3 = built(Z, BACK)
    b3, se3, z3, p3, top3, crit3 = whole(L3, Z)
    l3, h3 = b3 - 1.96 * se3, b3 + 1.96 * se3
    print("   estimate, low, high, z"), table(b3, "{:+6.1f}"), table(l3, "{:+6.1f}"), table(h3, "{:+6.1f}"), table(z3, "{:+6.2f}")
    print(f"   largest |z| of 27 {np.abs(z3).max():.2f}, needed {crit3:.2f}, p {top3:.3f}")
    late = whole(L3, Z, late=420)
    print("   the same with the caller's cues of seven minutes later, not yet made: estimate, z"), table(late[0], "{:+6.1f}"), table(late[2], "{:+6.2f}")
    k = np.unravel_index(np.abs(z3).argmax(), z3.shape)
    gap_, need = b3[k] - late[0][k], 1.96 * np.hypot(se3[k], late[1][k])
    print(f"   largest cell {KIND[k[0]]}, {d.CUES[k[1]]}: {b3[k]:+.1f} m against {late[0][k]:+.1f} m for the cue not yet made -> "
          + ("nothing shown" if top3 > .05 else "a lead" if abs(gap_) > need and gap_ * b3[k] > 0 else "shared timing or undecided"))
    _, tried, hold = report(Z, L3, l3, h3, np.maximum(h3, -l3) < 10, back=BACK)
    print(f"10 m excluded in {int((hold & tried).sum())} of 27 for an answer in the track"), table(hold & tried, "{:6.0f}")


if __name__ == "__main__":
    main()
