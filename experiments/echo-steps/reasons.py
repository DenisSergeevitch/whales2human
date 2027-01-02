#!/usr/bin/env python3
"""Why did it fail where it failed? Looked at after the count, so exploratory, and without a vote.

    python3 reasons.py new new/counted.csv > reasons.txt

From the tables beside this program, without sound. known/ holds the tables of the rehearsal.
A  Take out: is a line gone, by how many loud clicks the remover could work with? It cuts only behind clicks 22 dB or more over the noise, and only where eight of them in the minute have the echo. The finder reads clicks from 18 dB on.
B  Find: every recording with too many false lines, and what its lines look like. A sound that repeats itself every so many ms makes lines at each multiple, in both senses of time.
C  Distance: every whale that its echo puts more than 5 km away, with the loudness of its clicks.
D  Waves: wind and height of the sea, each with its chance, and with the noise taken out of both.
"""
import csv, gzip, sys
from collections import Counter, defaultdict
import numpy as np
import count_steps as c
import places, region

LOTS = 4000


def read(folder, name): return list(csv.DictReader(gzip.open(places.HERE / folder / f"{name}.csv.gz", "rt")))


def by_clicks(folder):
    """For each line of the cleaned pieces: loud clicks behind which the remover cut in its minute, 0 where it made no cut; gone or not in each way."""
    K = c.group(read(folder, "cuts"), "recording"); o = []
    for r in read(folder, "cleaned"):
        here = [int(k["clicks"]) for k in K.get(r["recording"], []) if abs(float(k["mid_s"]) - float(r["mid_s"])) < .1 and abs(float(k["ms"]) - float(r["ms"])) <= 4]
        o.append((max(here, default=0), int(r["new"]), int(r["three"]), int(r["old"])))
    return np.array(o)


def take_out():
    print("A  TAKE OUT: lines gone, by the number of loud clicks behind which the remover cut in the minute of the line\n\n   loud clicks    new sound: lines, gone (13 ms three times, once)      rehearsal: lines, gone"); A, B = by_clicks("new"), by_clicks("known"); w = []
    for a, b, name in ((0, 1, "no cut"), (1, 12, "up to 11"), (12, 20, "12 to 19"), (20, 35, "20 to 34"), (35, 60, "35 to 59"), (60, 9999, "60 or more")):
        p, q = (X[(X[:, 0] >= a) & (X[:, 0] < b)] for X in (A, B)); f = lambda X, i: f"{X[:, i].sum():4d} = {100 * X[:, i].mean():3.0f}"; w.append((len(q), p[:, 1].mean()))
        print(f"   {name:12s} {len(p):5d} {f(p, 1)} ({f(p, 2)}, {f(p, 3)}) {len(q):10d} {f(q, 1)}")
    print(f"   all          {len(A):5d} {A[:, 1].sum():4d} = {100 * A[:, 1].mean():.1f}{'':36s}{len(B):5d} {B[:, 1].sum():4d} = {100 * B[:, 1].mean():.1f}\n   the shares of the new sound, but as many loud clicks as in the rehearsal: {100 * sum(n * s for n, s in w) / sum(n for n, _ in w):.0f} of 100 gone")


def comb(ms):
    """Step in ms whose multiples hit the most delays (within 1.5 ms), and how many of 100 it hits. A chance step hits 3 / step of them."""
    if len(ms) < 8: return None
    S = np.arange(15, 60, .05); near = np.array([np.mean(np.abs(ms - s * np.round(ms / s)) <= 1.5) - 3 / s for s in S]); s = S[near.argmax()]; return s, 100 * np.mean(np.abs(ms - s * np.round(ms / s)) <= 1.5)


def find():
    R = {r["recording"]: r for r in c.table("recordings") if not r["error"]}; L = c.group(c.table("lines"), "recording"); P = c.group(c.table("pieces"), "recording"); print("\nB  FIND: every recording with too many false lines\n\n   recording                       lines, turned round (of these with a line in the right sense at the same minute and delay) | clicks a minute | delays in the right sense, turned round: a tenth, half, nine tenths | step of the delays, if they are multiples")
    for k in sorted(L):
        a, b = ([(float(r["mid_s"]), float(r["ms"])) for r in L[k] if (r["sense"] == "1") == s] for s in (True, False))
        if len(b) <= c.TURNED * len(a): continue
        both = sum(any(abs(x - u) <= 15 and abs(y - v) <= 3 for u, v in a) for x, y in b); f = lambda q: "/".join(f"{v:.0f}" for v in np.percentile([y for _, y in q], (10, 50, 90))) if q else "-"; s = comb(np.array([y for _, y in a + b])); n = sum(int(p["clicks"]) for p in P[k]) / sum(float(p["sound_s"]) for p in P[k]) * 60
        print(f"   {k[2:]:32s} {len(a):4d} {len(b):4d} ({both}) | {n:5.0f} | {f(a)}, {f(b)} | " + (f"{s[0]:.1f} ms hits {s[1]:.0f} of 100, by chance {300 / s[0]:.0f}" if s else "-"))
    print("\n   where the false lines of step 1 come from, by place: the two recordings with the most, and the place without them"); by = defaultdict(list)
    for k, v in L.items():
        H = c.halves(v)
        if k in R and H: by[R[k]["place"]].append((int(sum(h[1] for h in H)), int(sum(h[0] for h in H)), k[2:]))
    for p in [p for p in c.ORDER if p in by]:
        v = sorted(by[p], reverse=True); f, n = (sum(x[i] for x in v) for i in (0, 1)); g, m = (sum(x[i] for x in v[2:]) for i in (0, 1)); print(f"   {p:12s} {f:3d} of {n:4d} = {100 * f / n:4.1f} | " + ", ".join(f"{x[2]} {x[0]} of {x[1]}" for x in v[:2]) + (f" | without them {g} of {m} = {100 * g / m:.1f}" if m else ""))


def away():
    R = {r["recording"]: r["place"] for r in c.table("recordings") if not r["error"]}; L = c.group(c.table("lines"), "recording"); n = lambda v, s: sum(q["sense"] == s for q in v); clean = {k for k, v in L.items() if n(v, "1") >= c.LINES and n(v, "-1") <= c.TURNED * n(v, "1")}; W = defaultdict(list); o = []
    for r in c.table("minutes"): r["recording"] in clean and W[r["recording"], r["whale"]].append(r)
    for (rec, w), M in W.items():
        p = R[rec]; f = lambda q: np.array([float(m[q]) for m in M]); o.append(dict(rec=rec, w=w, p=p, km=float(np.mean(c.away(f("ms"), region.depth(rec + ".npz"), region.mic(p)))), tones=float(np.mean(f("band4") - f("band2"))), loud=float(np.median(f("loud"))), ms=float(np.median(f("ms")))))
    print("\nC  DISTANCE: every whale that its echo puts more than 5 km away, the brightest first\n\n   place         recording                       km   tones, dB   loudness, dB over the noise (middle of the whales up to 2 km at this place)")
    for x in sorted((x for x in o if x["km"] > 5), key=lambda x: -x["tones"]):
        q = [y["loud"] for y in o if y["p"] == x["p"] and y["km"] <= 2]; print(f"   {x['p']:12s}  {x['rec'][2:]:30s} {x['km']:4.1f} {x['tones']:8.1f} {x['loud']:9.1f} ({np.median(q):.1f})" if q else f"   {x['p']:12s}  {x['rec'][2:]:30s} {x['km']:4.1f} {x['tones']:8.1f} {x['loud']:9.1f} (-)")
    far = [x for x in o if x["km"] > 8]; b, d = ([x["loud"] - np.median([y["loud"] for y in o if y["p"] == x["p"] and y["km"] <= 2]) for x in far if (x["tones"] > -15) == s] for s in (True, False)); print(f"\n   more than 8 km away: {len(b)} whales brighter than -15 dB, their clicks {np.median(b):+.1f} dB beside those of the whales up to 2 km, {len(d)} duller ones {np.median(d):+.1f} dB")


def waves():
    R = {r["recording"]: r["place"] for r in c.table("recordings") if not r["error"]}; L = c.group(c.table("lines"), "recording"); n = lambda v, s: sum(q["sense"] == s for q in v); clean = {k for k, v in L.items() if n(v, "1") >= c.LINES and n(v, "-1") <= c.TURNED * n(v, "1")}
    o = c.tails_and_wind(clean, R); a = lambda k, q=o: np.array([x[k] for x in q]); g = np.unique(a("dep"), return_inverse=True)[1]; rng = np.random.default_rng(7); I = [np.flatnonzero(g == k) for k in range(g.max() + 1)]
    def chance(f, y):
        r = f(y); k = 0
        for _ in range(LOTS):
            p = np.arange(len(y))
            for i in I: p[i] = rng.permutation(i)
            k += f(y[p]) >= r
        return f"{r:+.2f} (chance {(1 + k) / (1 + LOTS):.4f})"
    print(f"\nD  WAVES: the tail of the echo against wind and height of the sea, within a recorder, {len(o)} recordings\n")
    for v, name in (("wind", "wind"), ("height", "height of the waves")): print(f"   {name:20s} {chance(lambda y: c.tie(a('tail'), y, g), a(v))}, noise taken out {chance(lambda y: c.left(a('tail'), y, a('noise'), g), a(v))}, the noise itself {c.tie(a('noise'), a(v), g):+.2f}")
    n, r, k = 16, 2 * np.sin(np.pi * .33 / 6), 0                  # draws from two bell curves with a rank correlation of .33
    for _ in range(20000): x = rng.normal(size=n); k += c.tie(x, r * x + np.sqrt(1 - r * r) * rng.normal(size=n), np.zeros(n, int)) < .25
    print(f"\n   A tie of +.33 seen in {n} recordings only stays below the mark of +.25 in {k / 200:.0f} of 100 draws")
    print("\n   place         recordings   wind, height | wind in m/s, height in m")
    for p in c.ORDER:
        q = [x for x in o if x["place"] == p]
        if len(q) > 3: h = np.unique(a("dep", q), return_inverse=True)[1]; print(f"   {p:12s} {len(q):6d} {c.tie(a('tail', q), a('wind', q), h):+11.2f} {c.tie(a('tail', q), a('height', q), h):+.2f} | {a('wind', q).min():.1f} to {a('wind', q).max():.1f}, {a('height', q).min():.1f} to {a('height', q).max():.1f}")


if __name__ == "__main__": take_out(); find(); away(); waves()
