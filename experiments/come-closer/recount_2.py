"""Second calculation of the evening. recount_2.py DIR clall.txt. Builds on recount.py, shares no code with later.py or
checks_2.py. Own parsing of the click table. The clock zeros of the tags and the 8 or 9 s limits are typed in."""
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()):
    import recount as q  # noqa: E402

ZERO = {"sw02_254a": 11 * 3600 + 9 * 60 + 24, "sw02_254b": 10 * 3600 + 28 * 60 + 51, "sw02_254c": 10 * 3600 + 34 * 60 + 15}
LIMIT = (8, 9, 8)
MINUTES = range(931, 1358)
times = {k: set() for k in ZERO}
with open(sys.argv[2]) as f:
    for row in f:
        p = row.split()
        k = p[2].strip('"') if len(p) == 4 else ""
        if k in ZERO:
            times[k].add(float(p[1]))
begin, seconds = [], []
for k, zero in ZERO.items():
    t = [v + zero for v in sorted(times[k])]
    s, b = dict.fromkeys(MINUTES, 0.0), dict.fromkeys(MINUTES, 0)
    for u, v in zip(t, t[1:]):
        if 3 < v - u < 60:
            for m in {int(u // 60), int(v // 60)}:
                if m in s:
                    s[m] += max(0, min(v, m * 60 + 60) - max(u, m * 60))
            if int(u // 60) in b:
                b[int(u // 60)] = 1
    begin.append({m: b[m] * (1 - b.get(m - 1, 0)) for m in MINUTES})
    seconds.append(s)
rows = []
for p, pair in q.WHO.items():
    for s, l in (pair, pair[::-1]):
        for t in MINUTES:
            h = [q.apart(p, t + v) for v in (-4, 0, 1, 6)]
            if None not in h and q.depth[s].get(q.n_at(t), 0) >= 300:
                rows.append(((h[2] - h[3]) / 300, [p == 0, p == 1, p == 2, (h[0] - h[1]) / 240, h[1] / 1000,
                                                  q.depth[l][q.n_at(t)] >= 300], s, t))
for name, cue in (("first pause, planned", begin), ("8 or 9 s of pause", [{m: float(v >= n) for m, v in s.items()} for s, n in zip(seconds, LIMIT)])):
    q.rows = rows
    print(f"evening, {name}: {len(rows)} rows, {int(sum(cue[r[2]][r[3]] for r in rows))} after the cue, extra closing {q.last(cue):+.3f} m/s")
