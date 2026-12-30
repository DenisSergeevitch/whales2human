"""python3 test_pings.py [pings.py]: a made train with a known period, from the sound to the last ping.

Three pulses .55 s apart, again every 3 s to the sample, for 300 s of a recording of 400 s, in noise.
With first/pings.py, the version of the first count, it fails: that one lost 1 ms in every 30 s.
"""
import importlib.util, sys
import numpy as np

spec = importlib.util.spec_from_file_location('pings_here', sys.argv[1] if len(sys.argv) > 1 else 'pings.py'); p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
bad = 0
for fs in (16000, 32000):
    for start in (.7, 2.95):                                    # the second train has pulses on both sides of the block edges
        n = 400 * fs; x = np.random.default_rng(1).normal(0, 1e-3, n); at = [start + 3 * i + .55 * j for i in range(100) for j in range(3)]
        k = np.arange(int(.002 * fs)); pulse = .1 * np.sin(2 * np.pi * 4000 * k / fs)
        for a in at: i = round(a * fs); x[i:i + len(k)] += pulse
        t, s, length = p.peaks(x, fs); q = t[s >= 20]; at = np.array(at)
        off = np.array([q[np.argmin(abs(q - a))] - a for a in at]) * 1e3   # ms, the same for all pulses if the clock is right
        v = p.beat(t, s, length, 3.0, np.arange(.540, .5561, .002)); P, g, end, *_ = p.last(t, length, v[4], v[5], v[6], v[1])
        late = end - start - 297; late -= .55 * round(late / .55)      # two of three pulses make a group, so the last ping is known to one pulse, .55 s
        ok = np.ptp(off) <= 1.01 and abs(P - 3) <= 1e-5 and abs(g - .55) <= 1e-4 and abs(end - start - 297) <= .56 and abs(late) <= .003; bad += not ok
        print(f"{fs} samples a second, start {start}: period {P:.6f} s, gap {g:.5f} s, last ping {end - start - 297:+.4f} s from the truth, pulses drift by {off[-3:].mean() - off[:3].mean():+.2f} ms over the train: {'right' if ok else 'WRONG'}")
sys.exit(bad > 0)
