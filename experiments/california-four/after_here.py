#!/usr/bin/env python3
"""Looks made after the count, none of them in plan.md, none with a vote: python3 after_here.py LIST FOLDER > after_here.txt

1. The comparison at the same reliability with 10,000 draws, as the plan says (count_here.py drew it 4,000 times), and with 10,000 draws from other starts.
2. Which lines the judge could not be asked for, and why the others were not confirmed.
3. Recordings flagged for a steady tick: as in ../mended-finder/ticks.py, but for any clock of 5 to 130 a second. The flag is for a whole recording. Not each line in it is a tick.
   Then the TWO recordings with the most lines that were not confirmed. Their delays stand on steps of 20 ms by eye, but the flag misses them. We looked at them because they weigh most.
4. The find step without the flagged recordings, without the TWO, without each place, without each recorder, without each recording.
5. The waves once more, with the days of each recorder kept in their order: the row of days is turned against the row of weather, each recorder by its own number of days.
6. The same judge on the known lines at the Pacific islands (T-4607), without the six recordings flagged there. The version that is mended there has the first three mends only.
"""
import collections, pathlib, sys
import numpy as np
import count_here as c

LEAST, HIGH, VARIED = 10, .9, 4
TWO = {"p_socal26_a2_20080617_173232", "p_socal26_a2_20080617_193347"}
SIX = {"p_" + x for x in "phr_a_06_20130511_150730 phr_b_09_20160105_040344 phr_b_12_20181214_030000 saipan_a_03_20120710_141315 saipan_a_03_20130304_160715 wake_s_05_20140629_200000".split()}


def equal(L, K, runs, seed=0):
    """equal() of count_here.py with the number of draws and their start given. The first two results of a run with 4,000 draws and start 0 are those of count.txt."""
    old, new = ([r for r in L if r["finder"] == f] for f in ("old", "new")); i = {k: n for n, k in enumerate(K)}; o = sorted(new, key=lambda r: -float(r["score"])); S = np.array([float(r["score"]) for r in o]); y = np.array([c.sure(r) for r in o], float); u = np.array([i[c.week(r)] for r in o]); ends = np.append(S[1:] != S[:-1], True); first, seen = np.zeros(len(o)), set()
    for n, r in enumerate(o):
        k = r["recording"], r["mid"]
        if y[n] and k not in seen: seen.add(k); first[n] = 1
    A = c.Units(K, (old, c.sure), (old, c.one), (c.halves(old), c.one)).a
    def more(n):
        a = n @ A; w = n[u]; C, m, f = np.cumsum(w * y), np.cumsum(w), np.cumsum(w * first); k = np.flatnonzero(ends & (m >= 20) & (C >= a[0] / max(a[1], 1e-9) * m - 1e-9)); return 100 * ((f[k[-1]] if len(k) else 0.) / max(a[2], 1e-9) - 1)
    v = more(np.ones(len(K))); return (v, *map(float, np.quantile([more(n) for n in np.random.default_rng(seed).multinomial(len(K), np.full(len(K), 1 / len(K)), runs)], (.025, .975)))) if runs else (v, v, v)


def flagged(L, f, high=HIGH):
    """Recordings whose delays, taken together, lie on the steps of one clock: how many lines, how well (0 to 1), times a second."""
    o = {}; V = np.arange(5, 130, .02)
    for rec, v in c.group([r for r in L if r["finder"] == f], lambda r: r["recording"]).items():
        m = np.array([float(r["ms"]) - 1 for r in v])
        if len(m) < LEAST or len(set(m // 4)) < VARIED: continue
        a = np.abs(np.exp(2j * np.pi * m[:, None] / 1e3 * V[None]).mean(0)); k = int(a.argmax())
        if a[k] >= high and np.ptp(m) * V[k] / 1e3 >= VARIED: o[rec] = len(m), float(a[k]), float(V[k])
    return o


def step(L, keep, runs=0):
    """The find step for some recordings: half-minutes old and new, more of 100 (less those 73 ms later), lines confirmed, more at the same reliability."""
    q = [r for r in L if r["recording"] in keep]; K = sorted({c.week(dict(recording=k)) for k in keep}); old, new = ([r for r in q if r["finder"] == f] for f in ("old", "new")); U = c.Units(K, *((c.halves(z, k), c.one) for z in (old, new) for k in ("follow", "wrong"))); net = U.get(lambda x: 100 * ((x[2] - x[3]) / np.maximum(x[0] - x[1], 1e-9) - 1)); V = c.Units(K, *(w for z in (old, new) for w in ((z, c.sure), (z, c.one)))); return U.all[0], U.all[2], net, V.all, V.get(c.of(2, 3)), equal(q, K, runs)


def text(s): return f"half-minutes {s[0]:.0f} and {s[1]:.0f}, more {c.say(s[2], True)} of 100; lines confirmed {s[3][0]:.0f} of {s[3][1]:.0f} and {s[3][2]:.0f} of {s[3][3]:.0f} = {c.say(s[4])}; as reliable {s[5][0]:+.1f}"


def order(x, y, g, lots=100000):
    a, b = c.centred(x, g), c.centred(y, g); G = np.random.default_rng(1); s = np.zeros(lots)
    for k in np.unique(g): i = np.flatnonzero(g == k); n = len(i); t = np.array([a[i] @ np.roll(b[i], j) for j in range(n)]); s += t[G.integers(0, n, lots)]
    return (1 + int((s >= a @ b - 1e-12).sum())) / (1 + lots)


def waves(F, keep):
    W = {r["call"]: r for r in c.table(F / "weather.csv")}; T = [r for r in c.table(F / "islands-tails.csv.gz") if r["recording"] in keep and float(r["out"]) >= 8 and .35 < float(r["tail_ms"]) < 25]
    for f in ("old", "new"):
        o = collections.defaultdict(list)
        for k, v in c.group([r for r in T if r["finder"] == f], lambda r: r["recording"]).items():
            if len(v) >= c.TAILS and k in W: h, p = (float(W[k][q]) for q in ("height", "period")); o[c.parts(v[0])].append((c.middle([np.log(float(r["tail_ms"])) - .51 * np.log(float(r["ms"]) / 200) for r in v]), h / p ** 2, h))
        n = collections.Counter(k[0] for k in o); D = {k: np.mean(v, 0) for k, v in sorted(o.items()) if n[k[0]] > 1}; a, g = np.array(list(D.values())), np.array([k[0] for k in D]); print(f"  {f}: {len(D)} days of {len(set(g))} recorders; " + "; ".join(f"{t} {c.tie(a[:, 0], a[:, j], g):+.2f}, chance {c.lot(a[:, 0], a[:, j], g):.4f} by lot, {order(a[:, 0], a[:, j], g):.4f} in order" for j, t in ((1, "steepness"), (2, "height"))))


def main(lst, folder):
    F = pathlib.Path(folder) / "mended"; T = c.table(lst); name = lambda r: "p_" + r["deployment"] + "_20" + "_".join(r["file"].split("/")[-1].split(".")[0].split("_")[-2:]); place = {name(r): r["place"] for r in T if r["kind"] == "whales"}; site = {name(r): r["deployment"] for r in T}; W = set(place); L = [r for r in c.table(F / "islands-said.csv.gz") if r["recording"] in W]; K = sorted({c.week(dict(recording=k)) for k in W})
    print("1 AS RELIABLE AS THE OLD ONE, more half-minutes of 100"); print("  4,000 draws, as in count.txt:", c.say(equal(L, K, 4000), True)); [print(f"  10,000 draws, start {s}:", c.say(equal(L, K, 10000, s), True)) for s in (0, 1, 2)]
    print("2 WHAT THE JUDGE SAYS")
    for f, t in (("old", "version 3"), ("new", "mended")):
        q = [r for r in L if r["finder"] == f]; y = np.array([c.number(r["follow"]) for r in q]); b = np.array([c.number(r["twice"]) for r in q]) > c.BEAT; print(f"  {t}: {len(q)} lines in {len({(r['recording'], r['mid']) for r in q})} half-minutes; too few sounds to be asked {np.isnan(y).sum()}; confirmed {((y >= c.SURE) & ~b).sum()}; follows, but as much at twice the delay {((y >= c.SURE) & b).sum()}; does not follow {(y < c.SURE).sum()}")
    print("3 FLAGGED FOR A STEADY TICK, all lines in the recording"); bad = {}
    for f, t in (("old", "version 3"), ("new", "mended")):
        o = flagged(L, f); print(f"  {t}: {len(o)} recordings, {sum(v[0] for v in o.values())} lines")
        for k, v in sorted(o.items()): print(f"    {k}: {v[0]} lines, together on the steps {v[1]:.2f}, {v[2]:.2f} a second; confirmed {sum(c.sure(r) for r in L if r['recording'] == k and r['finder'] == f)}")
        if f == "new": bad = set(o)
    for k in sorted(TWO): n, a, v = flagged([r for r in L if r["recording"] == k], "new", 0)[k]; print(f"  not flagged, looked at: {k}: {n} lines of the mended one, together on the steps {a:.2f}, {v:.2f} a second; confirmed {sum(c.sure(r) for r in L if r['recording'] == k and r['finder'] == 'new')}; version 3: {sum(r['recording'] == k and r['finder'] == 'old' for r in L)} lines")
    print("4 THE FIND STEP, old and mended"); print("  all:", text(step(L, W))); s = step(L, W - bad, 10000); print("  without the flagged ones:", text(s), f"({s[5][1]:+.1f} to {s[5][2]:+.1f})")
    s = step(L, W - TWO, 10000); print("  without the two looked at:", text(s), f"({s[5][1]:+.1f} to {s[5][2]:+.1f})")
    for p in sorted(set(place.values())): print(f"  without {p}:", text(step(L, {k for k in W if place[k] != p})))
    for what, G in (("recorder", sorted({site[k] for k in W})), ("recording", sorted(W))):
        o = {g: step(L, {k for k in W if (site[k] if what == "recorder" else k) != g}) for g in G}; h = lambda i: (min(o.items(), key=lambda v: i(v[1])), max(o.items(), key=lambda v: i(v[1])))
        for t, i in (("more half-minutes", lambda v: v[2][0]), ("lower end of that", lambda v: v[2][1]), ("lines confirmed", lambda v: v[4][0]), ("more, as reliable", lambda v: v[5][0])): a, b = h(i); print(f"  without one {what}, {t}: from {i(a[1]):+.1f} (without {a[0]}) to {i(b[1]):+.1f} (without {b[0]})")
    print("5 WAVES, days in their order"); waves(F, W)
    print("6 THE KNOWN LINES AT THE PACIFIC ISLANDS, version 3 and the version with three mends"); H = pathlib.Path(__file__).resolve().parent; L = c.table(H / "known_islands.csv.gz"); R = {r["recording"] for r in c.table(H.parent / "mended-finder" / "mended" / "islands-recordings.csv.gz") if not r["error"]}
    for t, keep in (("all", R), ("without the six flagged ones", R - SIX)):
        s = step([r for r in L if r["recording"] in keep], keep, 10000); print(f"  {t}, {len(keep)} recordings:", text(s), f"({s[5][1]:+.1f} to {s[5][2]:+.1f})")
        q = [r for r in L if r["recording"] in keep and r["finder"] == "old"]; print(f"    version 3: {s[3][0]:.0f} of {s[3][1]:.0f} lines confirmed = {100 * s[3][0] / s[3][1]:.1f}; follows, but as much at twice the delay {sum(c.number(r['follow']) >= c.SURE and c.number(r['twice']) > c.BEAT for r in q)}")


if __name__ == "__main__": main(*sys.argv[1:3])
