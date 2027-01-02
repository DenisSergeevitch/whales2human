#!/usr/bin/env python3
"""When do the whales leave the surface, and how long has the group been up? Two hints of the review of 25 December 2026 on #2886, followed after the counts. Nothing here has a vote.

    python3 when.py                                                    everything below, from the committed tables
    KEEP=folder python3 when.py sound calls.csv around.csv             from the kept sound: every whale that leaves (departures.csv) and every rising piece of an echo line near the surface (arrivals.csv)

KEEP: the folder that `leaving.py around` filled.
"""
import csv, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gulf-fast-start"))
STEP, FIVE = 180, 5                              # s between two moments; steps in the quarter hour that is counted at each
NEAR = 120.                                      # ms: a rising piece no later than this will soon be at the surface


def rows(path): return list(csv.DictReader(open(path)))


def good(path):
    """The moments of every encounter whose call can be counted."""
    E = {}
    for r in rows(path):
        if r["turned"] == "": E.setdefault(r["call"], {})[int(r["moment"])] = r
    return {c: q for c, q in E.items() if q[0]["whole"] == "1"}


def by_three(E):
    """Whales that leave in every 3 minutes. Each moment counts five steps, so neighbours give the difference of two steps five apart; none is negative, and that fixes them all here."""
    S = sorted(next(iter(E.values()))); T = np.arange(S[0], S[-1] + FIVE * STEP, STEP); N = {}
    for c, q in E.items():
        L = np.array([int(q[s]["leave"]) for s in S]); d = np.diff(L); n = np.zeros(len(T))
        for k in range(FIVE): i = np.arange(k, len(T), FIVE); x = np.r_[0, np.cumsum(d[i[:-1]])]; n[i] = x - x.min()
        assert all(n[i:i + FIVE].sum() == L[i] for i in range(len(S))), "the table does not fix every step"
        N[c] = n
    return T, N


def leaving(path=HERE / "after.csv"):
    E = good(path); T, N = by_three(E); A = np.array(list(N.values())).astype(int); z = int(np.flatnonzero(T == 0)[0]); s = A.sum(0)
    print(len(E), "encounters. Whales that leave, by minutes after the call:", ", ".join(f"{T[i] // 60} to {T[i] // 60 + 3}: {s[i]}" for i in range(z, z + FIVE)))
    six = np.array([s[i:i + 2].sum() for i in range(len(T) - 1) if T[i] + 2 * STEP <= -900 or T[i] >= 1800]); print(f"6 to 12 minutes after the call: {A[:, z + 2:z + 4].sum()} whales in {(A[:, z + 2:z + 4].sum(1) > 0).sum()} encounters; the first 6 minutes: {s[z:z + 2].sum()}; stretches of 6 minutes a quarter hour before the call and earlier or half an hour after it and later: {six.mean():.1f} on average, {six.max()} at most")
    print("every 3 minutes from", T[0] // 60, "on:", " ".join(map(str, s)))


def lean():
    """The lines two minutes before a call, at it and at quiet moments, with and without the encounters that weigh most."""
    import listeners as li
    out = {r["call"] for r in li.read("looks.csv") if r["eye"] == "not"}; R = [r for r in li.read("listeners.csv") if r["call"] not in out]
    say = lambda n, D: print(f"   {n}: {np.mean([d for _, d in D]):+.2f} ({li.limits(D)[0]:+.2f} to {li.limits(D)[1]:+.2f}) in {len(D)} bouts of {len({e for e, _ in D})} encounters, p = {li.lots(D):.2g}")
    for title, Q in (("test encounters", [r for r in R if r["training"] == "0"]), ("training encounters", [r for r in R if r["training"] == "1"]), ("all encounters", R)):
        M = li.by_moment(Q); on = [m for m in M if m[0]["what"] == "bout" and float(m[0]["quiet"]) >= li.QUIET]; early = {m[0]["call"]: m for m in M if m[0]["what"] == f"{li.QUIET:.0f} s before"}; free = [m for m in M if m[0]["what"] == "quiet"]
        D = [(r["encounter"], x[0] - early[r["call"]][1][0]) for r, x in on if r["call"] in early and np.isfinite(x[0] - early[r["call"]][1][0])]; print(title + ", strength of the lines in 30 s"); say("after the call less two minutes before it", D)
        s = li.sums(D)[:, 0]; e = sorted({e for e, _ in D}); drop = {e[i] for i in np.argsort(-np.abs(s))[:3]}; say("the same without the three encounters with the largest sums", [d for d in D if d[0] not in drop]); say("two minutes before the call less quiet moments", li.compare(list(early.values()), free, 0)); say("after the call less quiet moments", li.compare(on, free, 0))


def rising(A, N):
    """Middle in s, delay in ms and way in ms/s of every piece of after.pieces that goes up and lies at NEAR ms or less."""
    import after as a, leaving as l
    B, W = a.best(A, N, a.WAYS); k, d = np.nonzero(B >= a.LEAST); used = np.zeros(B.shape, bool); out = []
    for i in np.argsort(-B[k, d], kind="stable"):
        x, y = k[i], d[i]
        if not used[x, y]: out.append((x * l.COLUMN + 30., y * l.BIN, float(W[x, y]))); used[max(0, x - 5):x + 6, max(0, y - a.NEXT):y + a.NEXT + 1] = True
    return sorted(o for o in out if o[2] <= -a.SLOPE + 1e-6 and o[1] <= NEAR)


def one(q):
    import after as a, leaving as l
    r, clock = q; z = l.span(r["deployment"], clock, a.BEFORE, a.LONG - a.BEFORE); A, N = l.table(z, a.LONG); H = a.DEPTH[r["deployment"]] - 10
    return r["call"], [(x[0] * l.COLUMN - a.BEFORE, x[1], x[6], x[7]) for x in l.whales(A, N, H)], [(t - a.BEFORE, d, w) for t, d, w in rising(A, N)]


def sound(calls, around):
    import leaving as l; from multiprocessing import Pool; from score import key, load
    clock = {key(r): l.middle(r) for r in load(calls)}; J = [(r, clock[r["call"]]) for r in rows(around)]
    with Pool(3) as p, open(HERE / "departures.csv", "w", newline="") as f, open(HERE / "arrivals.csv", "w", newline="") as g:
        F, G = csv.writer(f, lineterminator="\n"), csv.writer(g, lineterminator="\n"); F.writerow(["call", "s_after_call", "score", "away_m", "sinks_m_s"]); G.writerow(["call", "s_after_call", "delay_ms", "way_ms_s"])
        for c, L, P in p.imap(one, J, chunksize=1): F.writerows((c, round(t), round(s, 2), int(x), round(v, 3)) for t, s, x, v in L); G.writerows((c, round(t), round(d, 1), round(w, 1)) for t, d, w in P)
    print(len(J), "encounters")


def up():
    """Is it the usual time at the surface? Whales that leave 6 to 12 minutes after a call, against other moments with the same time since a whale was last heard to come up."""
    E = good(HERE / "after.csv"); L, P = ({c: [] for c in E} for _ in range(2))
    for r in rows(HERE / "departures.csv"):
        if r["call"] in L: L[r["call"]].append(float(r["s_after_call"]))
    for r in rows(HERE / "arrivals.csv"):
        if r["call"] in P: P[r["call"]].append(float(r["s_after_call"]) + float(r["delay_ms"]) / -float(r["way_ms_s"]))      # the line drawn on to the surface
    L = {c: np.array(sorted(x)) for c, x in L.items()}; U = {}
    for c, x in P.items():
        g = []
        for t in sorted(x):
            if g and t - g[-1][-1] <= 60: g[-1].append(t)
            else: g.append([t])
        U[c] = np.array([np.median(v) for v in g])
    M = [m for m in sorted(next(iter(E.values()))) if E]; since = lambda c, m: (lambda x: (m - x.max()) / 60 if len(x) else None)(U[c][U[c] <= m]); box = lambda x: "none heard" if x is None else next(f"{a} to {b}" for a, b in ((0, 3), (3, 6), (6, 10), (10, 20), (20, 120)) if x <= b)
    assert all(int(((L[c] > m) & (L[c] <= m + 900)).sum()) == int(E[c][m]["leave"]) for c in E for m in M), "the departures differ from the table"
    t = np.concatenate([L[c] for c in E]); t = np.sort(t[(t > 0) & (t <= 900)]) / 60; print(f"The {len(t)} whales that leave in the quarter hour after the call, minutes after it:", " ".join(f"{x:.1f}" for x in t)); a = [since(c, 0) for c in E]; b = [x for x in a if x is not None]; print(f"A whale was heard to come up in the 68 minutes before {len(b)} of the {len(a)} calls, {np.median(b):.0f} minutes before them in the middle")
    for lo, hi in ((0, 360), (360, 720), (0, 900)):
        H = {}
        for c in E:
            for m in M:
                n = int(((L[c] > m + lo) & (L[c] <= m + hi)).sum()); h = H.setdefault(box(since(c, m)), [0, 0, 0, 0])
                if m == 0: h[0] += 1; h[1] += n
                elif abs(m) >= 900: h[2] += 1; h[3] += n
        print(f"leave {lo // 60} to {hi // 60} minutes later: {sum(h[1] for h in H.values())} after the calls, {sum(h[0] * h[3] / max(1, h[2]) for h in H.values()):.1f} at other moments with the same time since a whale came up"); print("   minutes since then | calls, whales that leave per call | the same at other moments:", "; ".join(f"{k}: {H[k][0]}, {H[k][1] / max(1, H[k][0]):.2f} | {H[k][3] / max(1, H[k][2]):.2f}" for k in ("0 to 3", "3 to 6", "6 to 10", "10 to 20", "20 to 120", "none heard") if k in H))


if __name__ == "__main__":
    if sys.argv[1:2] == ["sound"]: sound(*sys.argv[2:])
    else: leaving(); print(); up(); print(); lean()
