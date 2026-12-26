"""Post hoc after the second independent review (2026-12-26). Not a gate.

Usage: python3 -I experiments/hear-who-copies/second_review.py RETAG_CSV CLALL_TXT

The frozen rule, clock and block code are loaded unchanged from score.py. New here:
A  19 March 2015 around the known 078c clock break (T-429), and the 078c/d shared train
B  the least number of wrong credits that the double listings prove
C  119a/b coda offsets in order of time, and the frozen rule under other coda clocks
D  how many whole copied trains the frozen rule finds when they are planted
E  a screen that lets the lag drift inside a block, with its own planted check and decoys
Prints 30 s block starts, counts, depth gaps and lags only, no click times.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("score", os.path.join(HERE, "score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

K = 6                      # chosen by the frozen scorer
SKIP = 16346.25            # s on 078c, from T-429
BANDS = [(0, 10), (10, 50), (50, 150), (150, 1e9)]
RANGES = [0, 100, 300, 600]            # assumed horizontal distance, m
COPIED = [1.0, 0.5]                    # share of the maker's clicks copied, chosen at random
SEED = 20261226
DECOYS = [97.3, -61.7, 211.3, -173.9]  # s; the first two are the frozen ones
WIDE = 25.0                # s, wide lag scan
STEP_T, STEP_L = 2.5, 0.002            # chain: next click within 2.5 s, lag change at most 2 ms
KCHAIN = [6, 8, 10, 12, 15, 20]


def band(dz):
    return next(i for i, (lo, hi) in enumerate(BANDS) if lo <= dz < hi)


def bname(i):
    lo, hi = BANDS[i]
    return f"{lo}-{hi} m" if hi < 1e8 else f">={lo} m"


def coda_pairs(ra, rb):
    """Same matching as the plan, C1; returns offset and time on A for each matched coda."""
    c = []
    for ta, na, ia, da in ra:
        for tb, nb, ib, db in rb:
            if na == nb and da == db:
                m = max(abs(x - y) for x, y in zip(ia, ib))
                if m <= 0.002:
                    c.append((m, ta - tb, ta, tb))
    v, n = np.unique(np.round([x[1] for x in c], 1), return_counts=True)
    mode, ua, ub, keep = v[np.argmax(n)], set(), set(), []
    for m, o, ta, tb in sorted((x for x in c if abs(x[1] - mode) <= 5), key=lambda x: x[0]):
        if ta not in ua and tb not in ub:
            ua.add(ta); ub.add(tb); keep.append((ta, o, tb))
    return np.array(sorted(keep))


def wide(tA, tB, shift=0.0):
    """Frozen share rule, lag range +-25 s. Returns the block starts that pass."""
    tB = tB + shift
    out = []
    for k in range(int(max(tA[0], tB[0]) // 30), int(min(tA[-1], tB[-1]) // 30) + 1):
        s = 30.0 * k
        a = tA[(tA >= s) & (tA < s + 30)]
        core = ((tB >= s) & (tB < s + 30)).sum()
        if len(a) < 10 or core < 10:
            continue
        b = tB[(tB >= s - WIDE) & (tB < s + 30 + WIDE)]
        L = a[:, None] - b[None, :]
        ii, jj = np.nonzero(np.abs(L) <= WIDE)
        l = L[ii, jj]; o = np.argsort(l); l, ii = l[o], ii[o]
        r = np.searchsorted(l, l + S.WIN, "right")
        need = max(K, 0.3 * min(len(a), core))
        for i in np.nonzero(r - np.arange(len(l)) >= need)[0]:
            if len(np.unique(ii[i:r[i]])) >= need:
                out.append(s)
                break
    return out


def chain(tA, tB, s):
    """Most clicks on one lag track in a block: each step <= 2.5 s and <= 2 ms change of lag."""
    a = tA[(tA >= s) & (tA < s + 30)]
    b = tB[(tB >= s - S.LMAX) & (tB < s + 30 + S.LMAX)]
    L = a[:, None] - b[None, :]
    ii, jj = np.nonzero(np.abs(L) <= S.LMAX)
    if not len(ii):
        return 0
    l, t = L[ii, jj], a[ii]
    n = np.ones(len(ii), int)
    for p in range(1, len(ii)):
        q0 = np.searchsorted(t[:p], t[p] - STEP_T)
        ok = (ii[q0:p] < ii[p]) & (jj[q0:p] < jj[p]) & (np.abs(l[q0:p] - l[p]) <= STEP_L)
        if ok.any():
            n[p] = 1 + n[q0:p][ok].max()
    return int(n.max())


def plant(tM, zM, tL, zL, h, share, rng):
    """Copy the maker's clicks onto the other list, late by the direct path at 1500 m/s."""
    if share < 1:
        pick = rng.random(len(tM)) < share
        tM, zM = tM[pick], zM[pick]
    zl = np.interp(tM, tL, zL)
    t = np.r_[tL, tM + np.sqrt(h * h + (np.interp(tM, tM, zM) - zl) ** 2) / S.C]
    z = np.r_[zL, zl]
    o = np.argsort(t, kind="stable")
    return t[o], z[o]


def main():
    retag, clall = sys.argv[1:3]
    for p, ref in ((retag, S.RETAG_SHA), (clall, S.CLALL_SHA)):
        if S.sha(p) != ref:
            sys.exit("a different input: " + os.path.basename(p))
    rt = S.load_retag(retag)
    raw = S.load_clall(clall, sorted({S.cltag(t) for p in S.PAIRS for t in p[:2]} | {"sw15_078d"}))
    cl = {}
    for t, (x, z) in raw.items():
        o = np.argsort(x, kind="stable")
        cl[t] = (x[o], z[o])
    D = {}
    for a, b, _ in S.PAIRS:
        ck = S.coda_clock(rt[a], rt[b])
        (tA, zA), (tB, zB) = cl[S.cltag(a)], cl[S.cltag(b)]
        tBp = tB + ck["a"] + ck["b"] * tB
        D[a, b] = dict(ck=ck, tA=tA, zA=zA, tB=tBp, zB=zB, bl=S.blocks(tA, zA, tBp, zB))
        D[a, b]["sh"] = S.shared(D[a, b]["bl"], K)

    print("# A 19 March 2015 and the 078c break")
    after = {}
    for a in ("sw078a", "sw078b"):
        d = D[a, "sw078c"]
        cp = coda_pairs(rt[a], rt["sw078c"])
        brk = SKIP + d["ck"]["a"]
        when = lambda b: "before" if b["s"] + 30 <= brk else ("after" if b["s"] >= brk else "across")
        after[a] = {b["s"] for b in d["bl"] if when(b) != "before"}
        print(f"{a}/sw078c: {len(cp)} matched codas at {cp[:, 2].min():.0f}-{cp[:, 2].max():.0f} s on 078c, break at {SKIP:.0f} s")
        for w in ("before", "across", "after"):
            x = [b for b in d["bl"] if when(b) == w]
            g = [sum(band(b["dz"]) == i for b in x) for i in range(4)]
            print(f"  {w}: covered {len(x)}, shared by the frozen rule {len(S.shared(x, K))}; by depth gap "
                  + ", ".join(f"{bname(i)} {g[i]}" for i in range(4)))
    print("wide lag scan, +-25 s, same share rule: blocks passing (of the frozen shared blocks), and with the second tag moved by +300 and -300 s")
    for (a, b), d in D.items():
        w = wide(d["tA"], d["tB"])
        f = {x["s"] for x in d["sh"]}
        print(f"  {a}/{b}: {len(w)} ({len(f & set(w))} of {len(f)}); moved {len(wide(d['tA'], d['tB'], 300))}, {len(wide(d['tA'], d['tB'], -300))}")
    (tc, zc), (td, zd) = cl["sw15_078c"], cl["sw15_078d"]
    gc, gd = np.diff(tc), np.diff(td)
    hits = []
    for i in range(len(gc) - 4):
        if gc[i:i + 5].max() > 3 or gc[i:i + 5].min() < .2:
            continue
        j = np.nonzero(np.abs(gd[:len(gd) - 4] - gc[i]) <= .002)[0]
        for q in range(1, 5):
            j = j[np.abs(gd[j + q] - gc[i + q]) <= .002]
        hits += [(tc[i] - td[k], i, k) for k in j]
    h = np.array(hits)
    v, n = np.unique(np.round(h[:, 0]), return_counts=True)
    top = h[np.abs(h[:, 0] - v[np.argmax(n)]) <= 1]
    i0, k0 = top[:, 1].astype(int), top[:, 2].astype(int)
    print(f"sw078c/sw078d, five equal gaps in a row (2 ms): {len(top)} matches at offset {np.median(top[:, 0]):.3f} s, next offset {np.sort(n)[-2]}; "
          f"30 s blocks {30 * (tc[i0.min()] // 30):.0f}-{30 * (tc[i0.max() + 5] // 30):.0f} s on 078c, median depths {np.median(zc[i0]):.0f} and {np.median(zd[k0]):.0f} m")

    print("\n# B least number of wrong credits proved by the double listings")
    tw = tn = 0
    for a, b in list(D)[:2]:
        d = D[a, b]
        nA, nB = (sum(x[k] for x in d["bl"]) for k in ("nA", "nB"))
        mA, mB = (sum(len(x[k]) for x in d["sh"]) for k in ("ma", "mb"))
        w = min(mA, mB); tw += w; tn += nA + nB
        print(f"{a}/{b}: double-listed {mA} of {nA} on A ({mA / nA:.2%}), {mB} of {nB} on B ({mB / nB:.2%}); "
              f"at least {w} wrong of {nA + nB} credits = {w / (nA + nB):.2%}; for one list alone the minimum is 0")
    print(f"both pairs: at least {tw} of {tn} = {tw / tn:.2%}")

    print("\n# C 119a/b coda offsets in order of time (ms from the frozen constant clock)")
    d = D["sw119a", "sw119b"]
    cp = coda_pairs(rt["sw119a"], rt["sw119b"])
    ta, off, tb = cp[:, 0], cp[:, 1], cp[:, 2]
    ms = (off - d["ck"]["a"]) * 1e3
    cut = np.r_[0, np.nonzero(np.diff(ta) > 120)[0] + 1, len(ta)]
    print("bout (gap > 120 s)\tcodas\tmin\tmedian\tmax\tSD")
    for i, j in zip(cut[:-1], cut[1:]):
        x = ms[i:j]
        print(f"{ta[i]:.0f}-{ta[j - 1]:.0f} s\t{j - i}\t{x.min():+.2f}\t{np.median(x):+.2f}\t{x.max():+.2f}\t{x.std(ddof=1) if len(x) > 1 else 0:.2f}")
    lo, hi = np.argmin(ms), np.argmax(ms)
    print(f"swing {ms[hi] - ms[lo]:.1f} ms between {ta[lo]:.0f} and {ta[hi]:.0f} s = {(ms[hi] - ms[lo]) * 1e3 / (ta[hi] - ta[lo]):.0f} ppm if it were clock drift; "
          f"fitted drift on 090a/b {D['sw090a', 'sw090b']['ck']['b'] * 1e6:.2f} ppm")
    last = np.arange(len(ta)) >= cut[-2]
    p = np.polyfit(tb, off, 1)
    lagA = np.array([x["L"] + d["ck"]["a"] for x in d["sh"]])   # offset at which each train sits
    tBl = np.array([x["s"] + 15 for x in d["sh"]]) - d["ck"]["a"]
    print("clock\tcodas\tresidual ms\tallowance e ms\ttrain lags ms\tdecided of 12")
    for name, use, line in (("frozen, all codas", last | True, 0), ("without the last bout", ~last, 0), ("last bout only", last, 0), ("line through all (T-1940)", last | True, 1)):
        c = np.polyval(p, tBl) if line else np.full(len(lagA), np.median(off[use]))
        r = off - np.polyval(p, tb) if line else off[use] - np.median(off[use])
        sd = r.std(ddof=2) if line else np.sqrt(np.mean(r ** 2))
        a0, a1 = ta[use].min(), ta[use].max()
        e = np.array([.010 + 3 * sd + 1e-5 * max(0, a0 - (x["s"] + 30), x["s"] - a1) for x in d["sh"]])
        L = lagA - c
        print(f"{name}\t{use.sum()}\t{sd * 1e3:.2f}\t{e.min() * 1e3:.1f}-{e.max() * 1e3:.1f}\t{L.min() * 1e3:+.2f} to {L.max() * 1e3:+.2f}\t{(np.abs(L) > e).sum()}"
              + (f"\tslope {p[0] * 1e6:+.2f} ppm" if line else ""))

    print("\n# E choice of the chain threshold on decoys only (blocks passing in 4 decoys, all four pairs, 078 before the break)")
    use = {}
    for (a, b), d in D.items():
        use[a, b] = [x for x in d["bl"] if x["s"] not in after.get(a, ())]
    dec = {}
    for (a, b), d in D.items():
        for s in DECOYS:
            dec[a, b, s] = [(x["dz"], chain(d["tA"], d["tB"] + s, x["s"]), min(x["nA"], x["nB"]))
                            for x in S.blocks(d["tA"], d["zA"], d["tB"], d["zB"], s) if x["s"] not in after.get(a, ())]
    ok = lambda c, m, k: c >= k and c >= 0.3 * m
    kc = None
    for k in KCHAIN:
        n = sum(ok(c, m, k) for v in dec.values() for _, c, m in v)
        print(f"  at least {k} clicks: {n} of {sum(map(len, dec.values()))}")
        if n == 0 and kc is None:
            kc = k
    kc = kc or KCHAIN[-1]
    print("chain threshold", kc)

    print("\n# D and E planted trains, blocks found / covered blocks (real shared blocks left out)")
    print("the maker's clicks are copied onto the other list; constant horizontal distance; 1500 m/s; the other whale's own clicks stay")
    tot, rng = {}, np.random.default_rng(SEED)
    for share in COPIED:
        print(f"share of clicks copied: {share:.0%}")
        for a, b in list(D)[:2]:
            d = D[a, b]
            base = {x["s"]: x["dz"] for x in d["bl"] if x["s"] not in {y["s"] for y in d["sh"]}}
            for h in RANGES:
                for who in "AB":
                    tA, zA, tB, zB = d["tA"], d["zA"], d["tB"], d["zB"]
                    if who == "A":
                        tB, zB = plant(tA, zA, tB, zB, h, share, rng)
                    else:
                        tA, zA = plant(tB, zB, tA, zA, h, share, rng)
                    f, c, n = [0] * 4, [0] * 4, [0] * 4
                    got = {x["s"]: x for x in S.blocks(tA, zA, tB, zB)}
                    for s, dz in base.items():
                        i = band(dz); n[i] += 1
                        x = got.get(s)
                        if x:
                            f[i] += len(S.shared([x], K))
                            c[i] += ok(chain(tA, tB, s), min(x["nA"], x["nB"]), kc)
                    print(f"  {a}/{b} maker {who}, {h} m apart: " + "; ".join(f"{bname(i)} frozen {f[i]}, chain {c[i]} of {n[i]}" for i in range(1, 4)))
                    t = tot.setdefault((share, h, who), [0, 0, 0])
                    t[0] += f[2] + f[3]; t[1] += c[2] + c[3]; t[2] += n[2] + n[3]
    print("both pairs, depth gap 50 m or more:")
    for (share, h, who), (f, c, n) in tot.items():
        print(f"  {share:.0%} copied, maker {who}, {h} m: frozen rule {f} of {n} ({f / n:.0%}), chain screen {c} of {n} ({c / n:.0%})")

    print("\n# E chain screen on the real lists: blocks passing by depth gap (four decoys)")
    for (a, b), d in D.items():
        r = [(x["dz"], chain(d["tA"], d["tB"], x["s"]), min(x["nA"], x["nB"]), x["s"]) for x in use[a, b]]
        out = []
        for i in range(4):
            y = [q for q in r if band(q[0]) == i]
            dd = [sum(ok(c, m, kc) for z, c, m in dec[a, b, s] if band(z) == i) for s in DECOYS]
            out.append(f"{bname(i)} {sum(ok(q[1], q[2], kc) for q in y)} of {len(y)} ({', '.join(map(str, dd))})")
        print(f"{a}/{b}: " + "; ".join(out))
        for z, c, m, s in r:
            if ok(c, m, kc) and s not in {x["s"] for x in d["sh"]}:
                print(f"    not in the frozen list: block {s:.0f} s, chain {c}, smaller list {m}, depth gap {z:.1f} m")


if __name__ == "__main__":
    main()
