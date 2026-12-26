#!/usr/bin/env python3
"""Asked after the count, without a verdict: does anything carry the result alone?

    python3 around.py calls.csv others.csv lengths.csv
"""
import collections, csv, sys
import numpy as np
import count, words as W
from jump import JUMP, jump

SEAS = "gulf", "pacific"


def share(Q):
    """right among the sure forecasts, with 95% limits when whole encounters are drawn again"""
    if not Q: return "none"
    h, u = [r["place"] == "right" for r in Q], [str(r["encounter"]) for r in Q]; a, b = count.limits(h, u) if len(set(u)) > 1 else (np.nan, np.nan); return f"{sum(h)} of {len(h)} = {np.mean(h):.2f} ({a:.2f} to {b:.2f}), {len(set(u))} encounters"


def gain(T):
    if len({t[0] for t in T}) < 2: return "too few"
    d = [t[2] - t[3] for t in T]; a, b = count.limits(d, [str(t[0]) for t in T]); return f"right {sum(t[2] for t in T)} of {len(T)}, expected {sum(t[3] for t in T):.1f}, more by {np.mean(d):+.3f} ({a:+.3f} to {b:+.3f}), {len({t[0] for t in T})} encounters"


def beside(A):
    """as count.counting: encounter, click of the forecast, right or not, share of the calls beside it that end within two clicks"""
    B = collections.defaultdict(list); o = []
    for r in A: B[r["encounter"]].append((r["g"], r["pace"]))
    for u, G in B.items():
        for g, p in G:
            k = W.forecast(np.r_[0, np.cumsum(g)])[1]
            if k is None: continue
            t = g[:k].sum(); P = [(abs(q[:k].sum() - t) + 4 * abs(s - p), len(q) - k <= 2) for q, s in G if k <= len(q) < count.LONGEST and q[7:k].max() < W.LONG and abs(q[:k].sum() - t) <= .1 and abs(s - p) <= .01]
            if P: P.sort(key=lambda x: x[0]); o.append((u, k + 1, len(g) - k <= 2, float(np.mean([h for _, h in P[:3]]))))
    return o


def rest(r, seconds):
    """s of sound that was read after the last click: up to 12 s after the stretch of 240 s, or to the end of the recording"""
    a = float(r["start"]); return min(seconds[r["deployment"], r["file"]], 240 * (a // 240 + 1) + 12) - a - r["g"].sum()


def apart(Q, way="place", col="g", tries=2000, seed=1):
    """share of right forecasts after a jump, share without one, difference with 95% limits when whole encounters are drawn again"""
    E = collections.defaultdict(lambda: np.zeros(4))
    for r in Q:
        j = jump(r[col]) if r[way] in ("right", "wrong") else None
        if j is not None: E[r["encounter"]][2 * (j[0] < JUMP) + (r[way] == "wrong")] += 1
    N = np.array(list(E.values())); d = lambda n: n[0] / (n[0] + n[1]) - n[2] / (n[2] + n[3]) if n[:2].sum() and n[2:].sum() else np.nan; g = np.random.default_rng(seed); n = N.sum(0)
    return n, d(n), np.nanpercentile([d(N[g.integers(0, len(N), len(N))].sum(0)) for _ in range(tries)], (2.5, 97.5)), [d(n - x) for x in N if x[2:].sum() or x[:2].sum()]


def echo(Q):
    """Right forecasts with nothing left. If the last click were an echo of the one before, the wide gap would be the same in call after call of the same minutes, and the last click would be fainter"""
    P = [r for r in Q if r["place"] == "right" and r["left"] == "0"]; F = collections.defaultdict(list); d = []; step = lambda r: float(np.subtract(*[float(x) for x in r["levels_db"].split()][:-3:-1]))
    for r in P: F[r["deployment"], r["file"]].append((float(r["start"]), 1e3 * r["g"][-1]))
    for L in F.values(): d += [abs(a[1] - b[1]) for i, a in enumerate(L) for b in L[:i] if abs(a[0] - b[0]) <= 240]
    d = np.array(d); print(f"   {len(P)} right ones with nothing left. {len(d)} pairs of them lie within 4 minutes: in {(d <= 2).sum()} the wide gaps agree within 2 ms, {((d > 5) & (d <= 25)).sum() / 10:.0f} would be expected from pairs that differ by 5 to 25 ms. The last click is {np.median([step(r) for r in P]):+.0f} dB against the one before it, {np.median([step(r) for r in Q if r['place'] == 'no forecast']):+.0f} dB where a call ends without a wide gap")


def main(calls, others, lengths):
    R = count.table(calls, others); sound = {(r["deployment"], r["file"]): float(r["seconds"]) for r in csv.DictReader(open(lengths))}
    for sea in SEAS:
        A = [r for r in R if r["sea"] == sea]; Q = [r for r in A if r["place"] in ("right", "wrong")]; print(f"\n{sea.upper()}, the caller's clicks\n   sure forecasts                      {share(Q)}")
        for name, f in (("at click 9 to 11", lambda r: int(r["forecast_click"]) <= 11), ("at click 12 to 25", lambda r: 12 <= int(r["forecast_click"]) <= 25), ("later", lambda r: int(r["forecast_click"]) > 25), ("22 to 26 dB over the noise", lambda r: float(r["level"]) < 26), ("26 to 32 dB", lambda r: 26 <= float(r["level"]) < 32), ("32 dB and more", lambda r: float(r["level"]) >= 32),
                        ("pace under 45 ms", lambda r: r["pace"] < .045), ("pace of 45 ms and more", lambda r: r["pace"] >= .045), ("the ground's word changes nothing", lambda r: not r["apart"]), ("the ground's word changes the end", lambda r: r["apart"]), ("both readers sure, and of one mind", lambda r: r["second"] == r["place"]), ("the call has no hole", lambda r: not r["holes"])):
            print(f"   {name:35s} {share([r for r in Q if f(r)])}")
        E = collections.Counter(r["encounter"] for r in Q); L = [np.mean([r["place"] == "right" for r in Q if r["encounter"] != e]) for e in E if len(Q) > E[e]]
        if L: print(f"   without each encounter in turn      {min(L):.2f} to {max(L):.2f}")
        Y = collections.defaultdict(list); [Y[r["utc"][:4]].append(r["place"] == "right") for r in Q]; print("   by year                             " + ", ".join(f"{y} {sum(v)} of {len(v)}" for y, v in sorted(Y.items())))
        S = collections.defaultdict(list); [S["_".join(r["deployment"].split("_")[:2]) if sea == "pacific" else r["deployment"].split("_")[1]].append(r["place"] == "right") for r in Q]; print("   by place                            " + ", ".join(f"{y} {sum(v)} of {len(v)}" for y, v in sorted(S.items())))
        T = beside(A); print("   more than counting? Every call as read, also the open ones"); print(f"      all                              {gain(T)}")
        print(f"      forecasts at click 9 to 11       {gain([t for t in T if t[1] <= 11])}\n      forecasts at click 12 and later  {gain([t for t in T if t[1] > 11])}")
        G = [np.mean([t[2] - t[3] for t in T if t[0] != e]) for e in {t[0] for t in T} if any(t[0] != e for t in T)]
        if G: print(f"      without each encounter in turn   {min(G):+.3f} to {max(G):+.3f}")
        cut = [r for r in A if rest(r, sound) <= W.SILENCE]; whole = [r for r in A if rest(r, sound) > W.SILENCE]; print(f"      without the {len(cut)} calls after which the sound stops within {W.SILENCE:g} s   {gain(beside(whole))}")
        print(f"   days: {len({r['utc'][:10] for r in A})} with a call past the opening of W01, {len({r['utc'][:10] for r in Q})} with a sure forecast, {len({(r['utc'][:10], r['deployment'][:5]) for r in Q})} days and places")
        n = collections.Counter(len(r["g"]) + 1 for r in A if r["place"] == "no forecast"); m = [r["g"][-1] / np.median(r["g"][-5:-1]) for r in A if r["place"] == "no forecast"]
        if m: print(f"   the {sum(n.values())} calls without a gap of 100 ms: {sum(v for k, v in n.items() if k <= 12)} have 9 to 12 clicks, {sum(v for k, v in n.items() if 12 < k <= 25)} 13 to 25, {sum(v for k, v in n.items() if k > 25)} more. Their last gap is {np.median(m):.2f} times the pace before it (half of them {np.percentile(m, 25):.2f} to {np.percentile(m, 75):.2f})")

    print("\nCOULD THE LAST CLICK BE AN ECHO?"); [(print(f"   {sea}", end=""), echo([r for r in R if r["sea"] == sea])) for sea in SEAS]
    print("\nIS THE SIGN A JUMP? Rule 4, looked at from more sides")
    for name, way, col in (("the caller's clicks", "place", "g"), ("second reader", "second", "g2")):
        for part, Q in (("both seas", R), ("the Gulf alone", [r for r in R if r["sea"] == "gulf"]), ("the Pacific alone", [r for r in R if r["sea"] == "pacific"]), ("rows of up to 25 clicks", [r for r in R if len(r[col]) < count.LONGEST])):
            n, d, (a, b), L = apart(Q, way, col); print(f"   {name:20s} {part:24s} after a jump {n[0]:.0f} of {n[:2].sum():.0f}, without one {n[2]:.0f} of {n[2:].sum():.0f}, difference {d:+.3f} ({a:+.3f} to {b:+.3f}); without each encounter in turn {min(L):+.3f} to {max(L):+.3f}")
        low = [apart(R, way, col, seed=k)[2][0] for k in range(1, 9)]; print(f"   {name:20s} the lower limit with eight other draws: {min(low):+.3f} to {max(low):+.3f}")

if __name__ == "__main__": main(*sys.argv[1:])
