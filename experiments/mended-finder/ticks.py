#!/usr/bin/env python3
"""Some recorders tick 50 times a second, 6 to 8 dB over the noise. Version 4 hears sounds from 6 dB on. Which island recordings are flagged for such a period, how many lines stand in them, and what is left of the count without these recordings? Made after the test.

    python3 ticks.py lines > ticks.txt               from the tables alone
    python3 ticks.py sound > ticks_sound.txt         100 s of each recording found: do its faint sounds stand on a clock of 50 a second? Needs the public sound

A row of ticks every 20 ms gives lines at 40, 60, 80 ... ms. So we ask for each recording with LEAST lines or more: how well do the delays stand on a comb of 20 ms (0 to 1)? A whale's echo stays at one delay or drifts, so HIGH needs lines at VARIED delays, too.
The flag is for a whole recording. Every line in it is counted, also one that does not follow the clock. So these are not counts of ticks, and how many single lines come from the recorder stays open.
"Half-minutes with a line" counts each time and piece once, however many lines a version puts there.
"""
import collections, csv, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(1, str(HERE.parent / "echo-version-4"))
import count4 as c

LEAST, HIGH, VARIED, TICK = 10, .9, 4, 50.
SETS = ("version 4", HERE.parent / "echo-version-4" / "new"), ("mended", HERE / "mended")


def ticking(L):
    o = {}
    for k in ("old", "new"):
        for rec, v in c.group([r for r in L if r["finder"] == k], lambda r: r["recording"]).items():
            m = np.array([float(r["ms"]) - 1 for r in v]); R = max(abs(np.exp(2j * np.pi * m / 1e3 * f).mean()) for f in np.arange(TICK - .1, TICK + .11, .02))
            if len(m) >= LEAST and len(set(m // 4)) >= VARIED and R >= HIGH: o[k, rec] = len(m), R
    return o


def lines():
    for name, F in SETS:
        L, C = c.table(F, "islands-lines.csv.gz"), c.table(F, "islands-cleaned.csv.gz"); A = [r for r in c.table(F, "islands-recordings.csv.gz") if not r["error"]]; T = ticking(L); bad = {rec for _, rec in T}; W = collections.Counter((k[0], k[1]) for k in {(r["finder"], r["recording"], r["piece"], r["mid"]) for r in L}); n = lambda k: lambda r: c.num(r, k)
        print(f"{name.upper()}\n all lines in recordings flagged for a comb of 20 ms (not each one a tick): version 3 {sum(v[0] for k, v in T.items() if k[0] == 'old')}, {name} {sum(v[0] for k, v in T.items() if k[0] == 'new')}"); [print(f"   {rec}: {v[0]} lines of the {'new' if k == 'new' else 'old'} one, together on the comb {v[1]:.2f}") for (k, rec), v in sorted(T.items())]
        for title, keep in (("all recordings", lambda r: True), ("without the flagged ones", lambda r: r["recording"] not in bad)):
            R = [r for r in A if keep(r)]; U = c.Units(R, n("lines_old"), n("shaken_old"), n("lines_new"), n("shaken_new"), lambda r: W["old", r["recording"]], lambda r: W["new", r["recording"]]); a = U.all
            print(f" {title}, {len(R)}\n   lines {a[0]:.0f} and {a[2]:.0f}, left when shaken {a[1]:.0f} and {a[3]:.0f}, more lines less those left: {c.say(U.get(lambda x: 100 * ((x[2] - x[3]) - (x[0] - x[1])) / np.maximum(x[0] - x[1], 1e-9)), True)} of 100")
            print(f"   half-minutes with a line {a[4]:.0f} and {a[5]:.0f}, more: {c.say(U.get(lambda x: 100 * (x[5] / np.maximum(x[4], 1e-9) - 1)), True)} of 100; lines in such a half-minute {a[0] / a[4]:.2f} and {a[2] / a[5]:.2f}")
            Q = [r for r in C if keep(r)]; t = lambda k, v="": lambda r: c.num(r, f"{k}_18{v}"); V = c.Units(Q, *(t(k, v) for k in ("line", "later") for v in ("_old", "_new", "")))
            print(f"   taken out, {len(Q)} recordings: loud clicks at a line gone {V.all[0]:.0f} and {V.all[1]:.0f} of {V.all[2]:.0f}, more gone less what is more gone 40 ms later: {c.say(V.get(lambda q: 100 * ((q[1] - q[0]) / np.maximum(q[2], 1e-9) - (q[4] - q[3]) / np.maximum(q[5], 1e-9))), True)}")


def sound():
    import read4 as r, finder4 as f
    w, rh = r.w, r.rh; T = {f"p_{q['deployment']}_{w.stamp(q['file'])}": q for q in csv.DictReader(open(HERE.parent / "echo-version-4" / "islands.csv"))}; bad = sorted({rec for _, F in SETS for _, rec in ticking(c.table(F, "islands-lines.csv.gz"))})
    print("sounds of 6 to 12 dB in 50 s: how many a second, and how well they stand on 50 a second (0 to 1; by chance about 1 / root of their number)")
    for k in bad:
        o = []
        for a in (100, 900):
            x, _ = rh.cut(T[k]["file"], int(T[k]["bytes"]), a, a + 50); s = f.sounds(w.clicks(x)); t = s["t"][s["s"] < 12]; o.append(f"from {a} s: {len(t) / 50:.1f} a second, {max(abs(np.exp(2j * np.pi * t * v).mean()) for v in np.arange(49.98, 50.021, .005)) if len(t) else 0:.2f} (chance {max(len(t), 1) ** -.5:.2f})")
        print(f"   {k}: " + "; ".join(o))


if __name__ == "__main__": globals()[sys.argv[1]]()
