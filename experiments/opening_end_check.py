"""Recount primary opportunities by starting from focal returns."""
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opening_end as source

source.load(Path(sys.argv[1]), Path(sys.argv[2]))
for key, seq in sorted(source.groups.items()):
    for j, y in enumerate(seq):
        if j < 3 or not y.focal:
            continue
        a = seq[j-1]
        if a.focal or not seq[j-2].focal:
            continue
        hist = [c for c in seq[:j-1] if c.focal]
        if len(hist) < 2:
            continue
        u, v = hist[-2:]
        start = a.t[0]
        if start-u.t[0] > 900000000 or max(u.t[-1], v.t[-1]) >= start:
            continue
        if len(u.t) == len(v.t) or min(len(c.t) for c in (u, v, a)) < 2:
            continue
        last = next(t for t, nxt in zip(a.t[1:], a.t[2:]+(10**18,))
                    if nxt-t > 12000000)
        if not 15000000 <= y.t[0]-last <= 162000000:
            continue
        if any(start <= t <= last+12000000 for c in seq[:j-1] for t in c.t):
            continue
        if sum(c.t[0] == y.t[0] for c in seq) != 1:
            continue
        print(key, "forecast", len(min([v, u], key=lambda c: abs(c.gap-a.gap)).t),
              "repeat", len(v.t), "observed", len(y.t))
        for c in (u, v, a, y):
            other = []
            for name, calls in source.groups.items():
                if name[:5] != key[:5] or name[5] == key[5]:
                    continue
                for d in calls:
                    if len(d.t) != len(c.t):
                        continue
                    shifts = [p-q for p, q in zip(d.t, c.t)]
                    if all(abs(p-q) <= 60000 for p, q in zip(shifts, shifts[1:])):
                        other.append((name, d.line, d.focal, shifts[0]/30000))
            print(c.line, c.focal, c.gap/30000, other)
        if key in source.audio:
            wave = source.audio[key]
            k = start//500
            base = median(max(wave[i:i+600]) for i in range(k-60000, k, 600))
            n = last//500
            for wait in (200, 400, 600):
                peak = max(range(n+600, n+60*wait), key=wave.__getitem__)
                print(wait, "peak/base", wave[peak]/base, "ms", (peak-n)/60)
            print("A peak ratios within 1 ms", [
                round(float(max(wave[t//500-60:t//500+61])/base), 1) for t in a.t])
