"""After scoring. Clock coherence, sign changes, compass and hunting controls."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import runpy

import numpy as np

base = runpy.run_path(str(Path(__file__).with_name("turn.py")))
data = base["inputs"]()
minutes, starts, rc = data
cases = base["cases"]
forecast = base["forecast"]
angle = base["angle"]
original = cases(data)
print("Post hoc. Signed change of B compared with relative motion")
for status in [0, 1]:
    stat = Counter()
    for c in original:
        if c.features[8] != status:
            continue
        t = c.t
        u = t-round(1000*c.features[-2])
        aa, bb = minutes[c.a], minutes[c.b]
        bturn = angle(bb[t+60000], bb[t])
        stat["cases"] += 1
        if bturn in (0, -180):
            stat["ambiguous"] += 1
            continue
        stat["same_sign_as_D" if c.d*bturn > 0 else "opposite_D"] += 1
        if abs(angle(aa[u], bb[t+60000])) < abs(c.h):
            stat["closer_to_old_A_heading"] += 1
        if u+60000 in aa:
            stat["next_A"] += 1
            aturn = angle(aa[u+60000], aa[u])
            relative = ((round((bturn-aturn)*10)+1800) % 3600)-1800
            if relative in (0, -1800):
                stat["relative_ambiguous"] += 1
            elif relative*bturn < 0:
                stat["relative_sign_reversed"] += 1
    print("cue", status, dict(stat))

print("Actual UTC issue dates")
for k in range(6):
    print(k, sorted({datetime.fromtimestamp(c.t/1000, timezone.utc).date().isoformat()
                     for c in original if c.group == k}))

print("182 compass corrections")
new = {tag: {e: (v[0]-{"182a": 5.4, "182b": 5.7}.get(tag, 0), *v[1:])
             for e, v in series.items()} for tag, series in minutes.items()}
forecast(cases((new, starts, rc)))

print("Time preceding first listed sonar on either tag, with no marked minutes yet")
first = {k: min([t for t, v in record.items() if v[3]] or [float("inf")]) for k, record in minutes.items()}
forecast([c for c in original if c.t < first[c.b] and c.t-round(c.features[-2]*1000) < first[c.a]])

print("No listed BUZZ start on B in any of the five preceding minutes")
forecast([c for c in original if not c.features[18]])

for delta in (-150000, 150000):
    print("Shift 259a only, seconds", delta//1000)
    new = dict(minutes)
    new["259a"] = {e+delta: row for e, row in minutes["259a"].items()}
    marks = dict(starts)
    marks["259a"] = [v+delta for v in starts["259a"]]
    trains = dict(rc)
    trains["259a"] = [(a+delta, b+delta, old) for a, b, old in rc["259a"]]
    forecast(cases((new, marks, trains)))

# Optimistic gain from choosing the best common size on the evaluation rows.
g = np.array([c.group for c in original])
x = np.array([c.features for c in original])
y = np.array([c.y for c in original])
d = np.sign([c.d for c in original])*x[:, 8]
p = np.zeros(len(y))
for group in np.unique(g):
    training = g != group
    z = x-x[training].mean(0)
    z /= np.where(z[training].std(0)>1e-12, z[training].std(0), 1)
    avg = y[training].mean()
    coeff = np.linalg.solve(z[training].T @ z[training]+np.eye(z.shape[1])*10,
                            z[training].T @ (y[training]-avg))
    p[~training] = avg + z[~training] @ coeff
assert max(abs(p))+.15 < 1
w = 1 / (np.bincount(g)[g]*len(np.unique(g)))
best = np.clip((w*d) @ (y-p) / ((w*d) @ d), 0, .15)
error = lambda a: w @ ((y-p-a*d)**2)
print("Best step on [0, .15]", round(best, 8), "optimistic gain %", round(100*(1-error(best)/error(0)), 4))
