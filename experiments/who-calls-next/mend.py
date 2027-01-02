#!/usr/bin/env python3
"""A fault of our call finder, and what it changes here. @GusevV1987 saw it in one pair of T-2975.

    python3 mend.py read PROCESSES mended-stretches.csv mended-calls.csv      every stretch of four minutes that holds a call once more, with the sum in 32 and in 64 bits (about 800 stretches, half an hour)
    python3 mend.py count calls.csv voices.csv alone.csv looks.csv mended-stretches.csv mended-calls.csv      without sound

The finder (../deep-callers/whale.py) adds up the energy of the sound in a running sum of 32 bits. After a very loud moment an error of rounding can stay in that sum until the stretch ends. Then the noise is read too low, and faint clicks pass for loud ones, or too high, and faint calls are missed.
mended-stretches.csv: quarter seconds of a stretch, those with the noise read more than 1 dB too low or too high, and the calls that each of the two sums gives.
mended-calls.csv: the calls that only one of them gives. out: only the faulty sum has it. in: only the right one has it, and here is its voice.
"""
import csv, sys
import numpy as np
from collections import Counter, defaultdict
from multiprocessing import Pool
from numba import njit
import next as nx, rests, voice, whale as w

FAULTY = w._energy


@njit
def right(y, w):
    n = len(y); e = np.empty(n, np.float32); s = 0.; f = 1. / w
    for i in range(n + w // 2):
        if i < n: s += float(y[i]) * float(y[i])
        if i >= w: s -= float(y[i - w]) * float(y[i - w])
        if i >= w // 2: e[i - w // 2] = max(s * f, 1e-20)
    return e


def noise(x, energy):
    """The noise as whale.clicks reads it, every quarter second."""
    n = len(x) // (w.Q * w.BIN) * w.BIN; y = w._thin(np.concatenate([np.zeros(28, "f4"), x, np.zeros(28, "f4")]), w.THIN, w.Q); w._high(y, w.HIGH); b = energy(y, 10)[:n].reshape(-1, w.BIN).max(1); hop = 1028; return np.array([np.median(b[max(0, k * hop - 4 * hop):k * hop + 4 * hop:7]) for k in range(len(b) // hop + 1)])


def calls(x, t0, energy, a, b):
    w._energy = energy; z = w.clicks(x); w._energy = FAULTY; return z, [(r, w.kind(r)) for r in w.groups(z) if a <= r["T"][0] + t0 < b and w.kind(r)]


def one(job):
    d, name, size, k = job; a, b = 240. * k, min(240. * k + 240, w.length(name)); x, t0 = w.sound(name, size, max(0., a - 2), min(w.length(name), b + 7)); p, q = noise(x, FAULTY), noise(x, right); off = 10 * np.log10(np.maximum(q, 1e-20) / np.maximum(p, 1e-20))[q > 1e-19]
    (_, A), (z, B) = calls(x, t0, FAULTY, a, b), calls(x, t0, right, a, b); same = lambda r, s: abs(r["T"][0] - s["T"][0]) < .002 and len(r["T"]) == len(s["T"]); o = []; P = rests.pieces(name) if len(A) + len(B) else None
    for word, X, Y in (("out", A, B), ("in", B, A)):
        for r, kind in X:
            if any(same(r, s) for s, _ in Y): continue
            t = float(r["T"][0]) + t0; v = tuple(map(voice.write, voice.rows(z["w"][r["i"]], w.F4))) if word == "in" else ("", ""); o.append((word, d, w.stamp(name), f"{t:.4f}", f"{rests.when(P, t):.3f}", kind, len(r["T"]), " ".join(f"{g:.1f}" for g in r["g"]), f"{r['s']:.1f}", f"{r['colour']:.1f}", *v))
    return (d, w.stamp(name), k, len(off), int((off > 1).sum()), int((off < -1).sum()), len(A), len(B)), o


def read(procs, stretches, out):
    C = nx.tables("calls.csv"); mute = nx.no_vote(nx.tables("looks.csv,samoa-looks.csv")); T = sorted({(r["deployment"], r["file"], int(float(r["start"]) // 240)) for r in C if r["deployment"] not in mute}); name = {(d, w.stamp(n)): (n, s) for d in sorted({t[0] for t in T}) for n, s, _ in w.recordings(d)}; w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); right(np.ones(100, "f4"), 10); S, O = [], []
    with Pool(int(procs)) as pool:
        for k, (s, o) in enumerate(pool.imap_unordered(one, [(d, *name[d, f], k) for d, f, k in T])): S.append(s); O += o; k % 50 or print(k, "of", len(T), flush=True)
    for path, head, R in ((stretches, "deployment file stretch quarter_seconds noise_too_low noise_too_high calls_before calls_after", S), (out, "what deployment file start clock kind clicks gaps level colour odd even", O)):
        with open(path, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(head.split()); W.writerows(sorted(R))


def count(calls, voices, alone, looks, stretches, changed):
    S, M = nx.tables(stretches), nx.tables(changed); n = lambda k: sum(int(r[k]) for r in S); print(f"{len(S)} stretches of four minutes: the noise is read more than 1 dB too low in {n('noise_too_low') / n('quarter_seconds'):.1%} of the time and too high in {n('noise_too_high') / n('quarter_seconds'):.1%}, in {sum(int(r['noise_too_low']) + int(r['noise_too_high']) > 0 for r in S)} of the stretches\nof {n('calls_before')} calls {sum(r['what'] == 'out' for r in M)} fall out with the right sum and {sum(r['what'] == 'in' for r in M)} come in")
    L = nx.tables(looks); quiet = nx.no_vote(L); gone = defaultdict(list); [gone[r["deployment"], r["file"]].append(float(r["start"])) for r in M if r["what"] == "out"]; keep = [r for r in nx.tables(calls) if not any(abs(float(r["start"]) - t) < .003 for t in gone[r["deployment"], r["file"]])]; new = [r for r in M if r["what"] == "in"]
    for path, R, F in (("mended-table.tmp", keep + new, "deployment file start clock kind clicks gaps level colour".split()), ("mended-voices.tmp", new, "deployment file start odd even".split())):
        with open(path, "w", newline="") as f: W = csv.DictWriter(f, F, extrasaction="ignore", lineterminator="\n"); W.writeheader(); W.writerows(R)
    r = nx.step(nx.Calls("mended-table.tmp", voices + ",mended-voices.tmp", None, quiet), nx.Alone(alone, nx.voters(L))); print(f"\nThe count of the page with these calls out and in:\n{nx.say(r)}\n   {nx.verdict(r)}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["read"]: read(*sys.argv[2:5])
    elif sys.argv[1:2] == ["count"]: count(*sys.argv[2:8])
    else: sys.exit(__doc__)
