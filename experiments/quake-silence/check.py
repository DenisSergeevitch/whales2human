"""Checks chosen after the score.

    python3 -I check.py pieces WORK     reads the sound again and counts each 10 s in four ways -> pieces.csv
    python3 -I check.py show   WORK     the checks

Four counts per piece: short sounds of 9 dB as planned; of 15 dB; the sounds inside the longest steady row; and a second
finder that shares no code with the first: absolute sound at 3 to 4.8 kHz, highest of each 5 ms, over 6 times the middle value."""
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.signal import cheby1, find_peaks, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quake as Q  # noqa: E402
import reader as R  # noqa: E402
import score as S  # noqa: E402

OTHER = cheby1(6, 1, [3000, 4800], "bandpass", fs=R.SR, output="sos")


def second(x):
    v = np.abs(sosfiltfilt(OTHER, x))[:len(x) // 50 * 50].reshape(-1, 50).max(1)
    return len(find_peaks(v, height=6 * np.median(v), distance=24)[0])


def pieces(work):
    rec, z = R.recorders(work / "files.json"), Q.zero(work)
    use = S.usable(work)

    def one(b):
        t, out = z[b["key"]], []
        for s, x in R.stretch(rec[b["deployment"]], t - Q.sec(300), t + Q.sec(300)):
            for i in range(len(x) // 100000):
                y = x[i * 100000:(i + 1) * 100000]
                e, a, noise = R.events(y)
                out.append((b["kind"], b["site"], b["utc"], b["id"], round((s - t).total_seconds() + 10 * i + 5, 1), len(e), int((a >= 15).sum()), len(R.row(e)[0]), second(y), round(noise, 1)))
        return out
    with ThreadPoolExecutor(3) as ex, open(work / "pieces.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("kind site utc id second planned loud15 inrow other noise".split())
        for o in ex.map(one, use):
            w.writerows(o)
    print(round(R.used[0] / 1e6), "MB")


def show(work):
    d, strong = {}, {b["key"] for b in S.usable(work) if b["peak50"] >= S.STRONG}
    for r in csv.DictReader(open(work / "pieces.csv")):
        d.setdefault((r["kind"], r["site"], r["utc"], r["id"]), []).append([float(r[k]) for k in ("second", "planned", "loud15", "inrow", "other", "noise")])
    d = {k: np.array(v) for k, v in d.items()}

    def rows(col=1, a=0., z=300., keep=lambda k: True, before=300.):
        out = []
        for k, v in d.items():
            if k[0] == "quake" and not keep(k):
                continue
            p, q = v[(v[:, 0] < 0) & (v[:, 0] > -before)], v[(v[:, 0] >= a) & (v[:, 0] < z)]
            if len(p) * 10 >= 100 and len(q) * 10 >= min(100, (z - a) / 2):
                out.append(("hawaii" if k[1] == "hawaii" else "marianas", k[0] == "quake", k[2][:10], float(np.log((q[:, col].mean() / 10 + .05) / (p[:, col].mean() / 10 + .05)))))
        return out
    loud = lambda k: k[3] + k[1] in strong
    print("pieces cut anew across the 10 minutes, so counts differ a little from the score")
    for name, col in (("as planned", 1), ("15 dB and more", 2), ("sounds inside the steady row", 3), ("second finder", 4)):
        for w, a, z in (("0 to 300 s", 0, 300), ("0 to 60 s", 0, 60), ("60 to 300 s", 60, 300)):
            S.show(f"{name}, {w}", S.result(rows(col, a, z)))
            S.show(f"   strong only", S.result(rows(col, a, z, loud)))
    print("\nnoise at 2 to 4.7 kHz, first minute less before, dB: earthquakes", *(round(float(x), 1) for x in sorted(v[(v[:, 0] >= 0) & (v[:, 0] < 60), 5].mean() - v[v[:, 0] < 0, 5].mean() for k, v in d.items() if k[0] == "quake" and ((v[:, 0] >= 0) & (v[:, 0] < 60)).any())))
    use, a = S.usable(work), S.table(work / "after.csv")
    base = S.rows_of(use, a)
    print("\nleaving out one earthquake day at a time, planned count:")
    u = [S.result([r for r in base if not (r[1] and r[2] == day)], draws=1500) for day in sorted({r[2] for r in base if r[1]})]
    print(f"rate x {np.exp(min(r['d'] for r in u)):.2f} to {np.exp(max(r['d'] for r in u)):.2f}, lowest lower end {np.exp(min(r['lo'] for r in u)):.2f}, verdicts", {S.verdict(r) for r in u})
    made = [r for r in base if not r[1]]
    rng, inside, under = np.random.default_rng(5), 0, 0
    for k in range(600):
        t = [list(r) for r in made]
        for g, n in (("hawaii", 13), ("marianas", 5)):
            i = [j for j, r in enumerate(t) if r[0] == g]
            for j in rng.choice(i, n, replace=False):
                t[j][1] = True
        r = S.result(t, k, 300)
        inside += r["lo"] <= 0 <= r["hi"]
        under += r["lo"] > 0
    print(f"the 95% interval holds the true value in {inside / 6:.0f}% of made-up trials, lies wholly above it in {under / 6:.0f}%")
    q = [(b["peak50"], S.change(b, a[b["key"]])) for b in use if b["kind"] == "quake"]
    p, c = (np.array(x) for x in zip(*q))
    rank = lambda v: np.argsort(np.argsort(v))
    print(f"louder earthquake, more change? rank correlation {np.corrcoef(rank(p), rank(c))[0, 1]:+.2f} over {len(q)}")
    low, km = S.table(work / "low.csv"), {r["id"] + r["site"]: float(r["km"]) for r in csv.DictReader(open(work / "times.csv"))}
    print("\nspeed at which the first rumble came, km/s (5 to 9: through rock, 1.4 to 5: slower waves; else another sound or a wrong time)")
    print(*(f"{b['site']} {b['utc'][:10]} {km[b['key']] / max(float(low[b['key']]['onset']), .5):.1f}" for b in use if b["kind"] == "quake"), sep="; ")
    stop = lambda b: S.change(b, a[b["key"]])
    for k in ("quake", "made-up"):
        v = [stop(b) for b in use if b["kind"] == k and stop(b) is not None]
        print(k, "clicks fell to less than half in", sum(x < np.log(.5) for x in v), "of", len(v))


if __name__ == "__main__":
    dict(pieces=pieces, show=show)[sys.argv[1]](Path(sys.argv[2]))
