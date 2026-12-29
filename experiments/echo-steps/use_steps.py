#!/usr/bin/env python3
"""Steps 1 to 3 for your own sound of one microphone near the sea floor.

    python3 use_steps.py hunt  IN OUT.flac LINES.csv [DEPTH [ABOVE]]      whales that hunt: finds their echoes, takes them out, says how far away the whales are
    python3 use_steps.py calls IN OUT.flac CALLS.csv [DEPTH [ABOVE]]      calls: names those that are the echo of another one, and takes the echoes out

IN: one channel, 100,000 samples a second or more (FLAC, WAV). OUT.flac: the same sound without the echoes. What lies outside of the echoes is the same to the bit.
DEPTH: of the water in m. ABOVE: height of the microphone over the ground in m (10 if not given). Without DEPTH there are no distances, and for calls echoes are looked for up to 400 ms.
It was made for recordings with 200,000 samples a second, others are brought to that first.
The settings are those of the test in this folder, with two changes for hunt: the remover works behind faint clicks, too (95 of 100 lines gone instead of 71; what is better and what is worse: fainter.txt), and the finder looks twice, so that a whale's own loud echoes do not count as false lines (look_twice.txt).
hunt1 in place of hunt takes both as they were tested.

hunt first says whether the recording is clean: 5 lines of echoes or more, and with time turned round at most a fifth as many. If it is not, a machine, dolphins or a crowd may be clicking there. Then nothing is taken out.
LINES.csv: a row for each minute of a line: its middle in s, the delay of the echo in ms, its drift in ms a second, its score, the distance in km with the whale taken to be 430 m deep (rough, tested up to 3 km), and whether the line is gone from OUT.
CALLS.csv: a row for each call: start in s, the gaps between its clicks in ms, loudness in dB over the noise, 1 if it is the echo of a call before it, the delay of its own echo in ms if one was heard.
"""
import csv, sys
from fractions import Fraction
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HOW, IN, OUT, TABLE = sys.argv[1:5]; TESTED = HOW == "hunt1"; HOW = HOW.rstrip("1"); DEPTH = float(sys.argv[5]) if sys.argv[5:] else None; ABOVE = float(sys.argv[6]) if sys.argv[6:] else 10.; sys.argv = sys.argv[:1]
import fainter
from look_twice import look
import read_steps as rs
import remover as rm
import whale as w
from keep_clicks import PIECE
from whales import echo_of, lines

ROUNDS = rm.ROUNDS
if not TESTED: rm.SELF, rm.PULL, ROUNDS = fainter.LOUD, fainter.RISE, fainter.ROUNDS                  # version 2


def distance(ms): u = DEPTH - ABOVE; z = min(430., .8 * u); t = 1.5 * ms; return max((4 * u * z - t * t) / (2 * t), abs(u - z)) / 1e3


def without_calls(x, last):
    """The way of the test: around each call with a sure echo the sound from 3 s before to 5 s after is cleaned, calls less than 8 s apart together."""
    z = w.clicks(x); G = [g for g in w.groups(z) if w.kind(g)]; echo = rm.copies(G); y, C, parts = x.astype("f8"), [], []
    for i, g in enumerate(G):
        n = len(g["T"]); e = rm.measure(w, z, g, last); C.append([g["T"][0], rs.text(g), g["s"], int(i in echo), (e["loud_ms"] if rm.strong(e, n) else e["ms"]) if rm.heard(e, n) and i not in echo else ""])
        if i not in echo and rm.heard(e, n, rs.SURE): parts[-1].append(g["T"][0]) if parts and g["T"][0] - parts[-1][-1] < rs.TOGETHER else parts.append([g["T"][0]])
    for q in parts: i, j = int(max(0, q[0] - rs.BEFORE) * w.FS), int((q[-1] + 1.5 + rs.AFTER) * w.FS); y[i:j] = rm.out_of_calls(x[i:j], w, last)[0]
    return y, C


def main():
    f = sf.SoundFile(IN); fs = f.samplerate; k = Fraction(w.FS, fs).limit_denominator(1000); n = f.frames; step = int(PIECE * fs); P = [(a, min(a + step, n)) for a in range(0, max(n - 20 * fs, 1), step)]; last = w.window(DEPTH - ABOVE) if DEPTH else 400.
    assert f.channels == 1 and fs >= 100000, "one channel with 100,000 samples a second or more, please"
    def raw(a, b): f.seek(a); return f.read(b - a, dtype="float64")
    there = lambda v: (v if k == 1 else resample_poly(v, k.numerator, k.denominator)).astype("f4"); back = lambda v, m: v if k == 1 else np.pad(resample_poly(v, k.denominator, k.numerator), (0, 9))[:m]; rows, seen = [], {}
    if HOW == "hunt":
        for a, b in P: z = w.clicks(there(raw(a, b))); seen[a] = (rs.find(z), rs.find(z, -1)) if TESTED else look(z)
        A, B = (sum(len(v[i]) for v in seen.values()) for i in (0, 1)); clean = A >= rs.LINES and B <= rs.TURNED * A; print(f"{n / fs / 60:.1f} minutes, {A} lines of echoes, {B} with time turned round: {'clean' if clean else 'not clean, nothing is taken out'}")
    with sf.SoundFile(OUT, "w", fs, 1, subtype=f.subtype if f.subtype in ("PCM_16", "PCM_24") else "PCM_24") as o:
        end = 0
        for a, b in P:
            r = raw(a, b); x = there(r); y = x
            if HOW == "calls": y, C = without_calls(x, last); rows += [[f"{t + a / fs:.4f}", gaps, f"{s:.1f}", e, ms if ms == "" else f"{ms:.1f}"] for t, gaps, s, e, ms in C]
            elif clean and seen[a][0]:
                y, _, G, _ = rm.out_of_hunting(x, w, lines, echo_of, rs.find, rounds=ROUNDS); rows += [[f"{t + a / fs:.1f}", f"{ms:.2f}", f"{way:.1f}", f"{s:.2f}", f"{distance(ms):.2f}" if DEPTH else "", int(not rs.near((t, ms, way, s), G))] for t, ms, way, s in seen[a][0]]
            o.write(r if y is x else r - back(x.astype("f8") - y, len(r))); end = b
        o.write(raw(end, n))
    with open(TABLE, "w", newline="") as q: v = csv.writer(q, lineterminator="\n"); v.writerow("middle_s delay_ms drift score km gone".split() if HOW == "hunt" else "start_s gaps_ms level_db echo delay_ms".split()); v.writerows(rows)
    print(f"{sum(q[-1] for q in rows)} of {len(rows)} lines are gone in {OUT}" if HOW == "hunt" else f"{len(rows)} calls, {sum(q[3] for q in rows)} of them the echo of another one, {sum(q[4] != '' for q in rows)} with an echo of their own")


if __name__ == "__main__": main()
