"""Does the rumble hide clicks, or make false ones? Real clicks are put into real earthquakes that had no whales.

    python3 -I plant.py CAT WORK

Earthquakes: the 60 with the highest estimated level among those without a row and with at most 1 short sound in each of
the four pieces before, of which those heard (jump of 20 dB). Clicks: 12 clips of 30 s before made-up times, with a row in
each piece of 10 s, sound above 1.5 kHz only. Counted in the minute after the rumble begins and in the minute before it."""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quake as Q  # noqa: E402
import reader as R  # noqa: E402

HIGH = butter(4, 1500, fs=R.SR, btype="highpass", output="sos")
work = Path(sys.argv[2])
rec = R.recorders(work / "files.json")
T = {r["id"] + r["site"]: r for r in csv.DictReader(open(work / "times.csv"))}
peeks = list(csv.DictReader(open(work / "peeks.csv")))
clips = []
for r in sorted((r for r in csv.DictReader(open(work / "before.csv")) if r["kind"] == "made-up" and (r["rows"] or "0") > "" and int(r["rows"] or 0) >= 8),
                key=lambda r: -int(r["rows"])):
    t = Q.P(r["utc"])
    for _, x in R.stretch(rec[r["deployment"]], t - Q.sec(300), t):
        ok = next((i for i in range(0, len(x) - 30 * R.SR + 1, 10 * R.SR)
                   if all(R.starts(*R.events(x[i + j * 10 * R.SR:i + (j + 1) * 10 * R.SR])[:2]) for j in range(3))), None)
        if ok is not None:
            clips.append(sosfiltfilt(HIGH, x[ok:ok + 30 * R.SR] - x.mean()))
            break
    if len(clips) == 12:
        break
print(len(clips), "clips; clicks found in the clips alone:", [sum(len(R.events(c[i:i + 100000])[0]) for i in range(0, 300000, 100000)) for c in clips])
calm = [r for r in peeks if r["kind"] == "quake" and all(r[f"row{s}"] in "0-" and (r[f"sounds{s}"] or "-") in "-01" for s in Q.PEEKS)]
calm = sorted(calm, key=lambda r: -float(T[r["id"] + r["site"]]["guess"]))[:60]
n = lambda x: sum(len(R.events(x[i:i + 100000])[0]) for i in range(0, len(x) - 99999, 100000)) / (len(x) // 100000 * 10)
rows, k = [], 0
for r in calm:
    t, d = Q.P(r["utc"]), float(T[r["id"] + r["site"]]["km"])
    try:
        L = R.stretch(rec[r["deployment"]], t - Q.sec(120), t + Q.sec(min(d / 1.4, 300) + 120))
    except Exception:           # noqa: BLE001
        continue
    v = Q.levels(L, t)
    p, q = v[v[:, 0] < 0], v[v[:, 0] >= 0]
    if len(p) < 30 or len(q) < 60 or q[:, 1].max() - np.median(p[:, 1]) < 20:
        continue
    on = q[q[:, 1] > max(np.median(p[:, 1]) + 10, p[:, 1].max() + 3)]
    if not len(on):
        continue
    def cut(a, z):
        for s, x in L:
            o = (s - t).total_seconds()
            i, j = int((max(a, o) - o) * R.SR), int((min(z, o + len(x) / R.SR) - o) * R.SR)
            if j - i >= 30 * R.SR:
                return x[i:i + 30 * R.SR]
        return None
    peak = q[q[:, 1].argmax(), 0]
    a, b = cut(on[0, 0] - 70, on[0, 0] - 2), cut(max(on[0, 0], peak - 15), peak + 60)
    if a is None or b is None:
        continue
    c = clips[k % len(clips)]
    k += 1
    rows.append((q[:, 2].max(), n(a), n(b), n(a + c), n(b + c)))
rows = np.array(rows)
print(len(rows), "earthquakes without whales")
for name, z in (("strong", rows[rows[:, 0] >= 36]), ("weaker", rows[rows[:, 0] < 36])):
    if len(z):
        m = z.mean(0)
        print(f"{name}: {len(z)}. Short sounds a second without clicks: before {m[1]:.2f}, in the rumble {m[2]:.2f}. "
              f"With the same clicks planted: before {m[3]:.2f}, in the rumble {m[4]:.2f}, ratio {m[4] / m[3]:.2f}, lowest single ratio {(z[:, 4] / z[:, 3]).min():.2f}")
