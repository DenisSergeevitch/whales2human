"""Written after the second reader's review: his points checked by the first agent's own program.

    python3 -I later.py power               a halving planted again by the planned rule, when sounds that are no whale stay
    python3 -I later.py compare             inside the same deployment; clicks against noise, by earthquake
    python3 -I later.py plant CAT WORK      plant.py run unchanged, then the ratio of every single earthquake
    python3 -I later.py loudest WORK        Saipan, 28 August 2018: the sound around the loudest rumble, by second"""
import contextlib
import csv
import datetime as dt
import io
import runpy
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reader as R  # noqa: E402
import score as S  # noqa: E402


def power():
    """as score.trial, 400 trials, but only the part of the rate above a floor is halved"""
    use, a = S.usable(HERE), S.table(HERE / "after.csv")
    made = [b for b in use if b["kind"] == "made-up" and S.change(b, a[b["key"]]) is not None]
    per = lambda b, c: int(c["sounds"]) / int(c["seconds"])
    for name, keep in (("all 18", lambda b: True), ("strong 10", lambda b: b["peak50"] >= S.STRONG)):
        want = {g: len({b["utc"][:10] for b in use if b["kind"] == "quake" and keep(b) and S.region(b) == g}) for g in ("hawaii", "marianas")}
        for floor in (0, .1, .2):
            rng, v, size = np.random.default_rng(21), [], []
            for k in range(400):
                rows = [[S.region(b), False, b["utc"][:10], S.change(b, a[b["key"]])] for b in made]
                for g, n in want.items():
                    for j in rng.choice([j for j, r in enumerate(rows) if r[0] == g], n, replace=False):
                        r = per(made[j], a[made[j]["key"]])
                        left = min(r, floor) + .5 * max(r - floor, 0)
                        rows[j][1], rows[j][3] = True, float(np.log((left + .05) / (per(made[j], made[j]) + .05)))
                z = S.result(rows, k, 400)
                v.append(S.verdict(z))
                size.append(z["d"])
            print(f"{name}: whale clicks halved, {floor:.1f} other sounds a second stay: measured x {np.exp(np.mean(size)):.2f}", {w: f"{v.count(w) / 4:.0f}%" for w in ("fall", "halving excluded", "undecided")}, flush=True)


def compare():
    use, a = S.usable(HERE), S.table(HERE / "after.csv")
    q = [b for b in use if b["kind"] == "quake"]
    m = [b for b in use if b["kind"] == "made-up"]
    own = {b["deployment"] for b in q}
    print("made-up times cut from one of the 18 earthquakes:", sum(any(b["site"] == e["site"] and b["id"][:-1].rstrip("0123456789")[:-1] == e["id"] for e in q) for b in m), "of", len(m), "; from a deployment without a scored earthquake:", sum(b["deployment"] not in own for b in m))
    rows = [(b["deployment"], b["kind"] == "quake", b["utc"][:10], S.change(b, a[b["key"]])) for b in use if S.change(b, a[b["key"]]) is not None]
    both = {r[0] for r in rows if r[1]} & {r[0] for r in rows if not r[1]}
    S.show("same deployment only", S.result([r for r in rows if r[0] in both]))
    d = {}
    for r in csv.DictReader(open(HERE / "pieces.csv")):
        d.setdefault(r["id"] + r["site"], []).append((float(r["second"]), float(r["noise"])))
    n = {k: np.mean([y for s, y in v if s >= 0]) - np.mean([y for s, y in v if s < 0]) for k, v in d.items()}
    for name, g in (("earthquakes", q), ("made-up", m)):
        print(f"{name}: correlation of the change of clicks with the change of noise {np.corrcoef([S.change(b, a[b['key']]) for b in g], [n[b['key']] for b in g])[0, 1]:+.2f}")
    print("earthquake, change of noise at 2 to 4.7 kHz in dB over the five minutes, change of clicks (log)")
    for b in sorted(q, key=lambda b: n[b["key"]]):
        print(f"  {b['site']} {b['utc'][:10]} {n[b['key']]:+.1f} {S.change(b, a[b['key']]):+.2f}")


def plant(cat, work):
    sys.argv, out = ["plant.py", cat, work], io.StringIO()
    with contextlib.redirect_stdout(out):
        rows = runpy.run_path(str(HERE / "plant.py"))["rows"]
    print("plant.py again, same output as plant.txt:", out.getvalue() == (HERE / "plant.txt").read_text())
    print("level at 50 to 500 Hz, sounds a second with clicks planted before and in the rumble, ratio")
    for r in sorted(rows.tolist(), reverse=True):
        print(f"  {r[0]:.0f}  {r[3]:.2f}  {r[4]:.2f}  {r[4] / r[3]:.2f}")
    q = rows[:, 4] / rows[:, 3]
    print("ratio under one half:", int((q < .5).sum()), "of", len(q), "; strong", int((q[rows[:, 0] >= 36] < .5).sum()), "; middle ratio", round(float(np.median(q)), 2))


def loudest(work):
    from scipy.signal import butter, sosfilt
    low = {r["id"]: r for r in S.table(HERE / "low.csv").values()}["us1000gj78"]
    t = dt.datetime.fromisoformat(low["utc"]) + dt.timedelta(seconds=float(low["onset"]))
    rec = R.recorders(Path(work) / "files.json")[low["deployment"]]
    f = [butter(4, b, "bandpass", fs=R.SR, output="sos") for b in ([10, 100], [500, 1000], [2000, 4700])]
    print("second after moment 0; middle level of 10 to 100 Hz, 500 to 1,000 Hz, 2 to 4.7 kHz in raw dB; highest and lowest sample; samples within 1% of the highest or lowest of the second; planned sounds in the 10 s that begin here")
    for s, x in R.stretch(rec, t - dt.timedelta(seconds=60), t + dt.timedelta(seconds=300)):
        y, o = [sosfilt(k, x - x.mean()) for k in f], (s - t).total_seconds()
        for i in range(1, len(x) // R.SR, 5):
            c = slice(i * R.SR, (i + 1) * R.SR)
            hi, lo = x[c].max(), x[c].min()
            z = x[i * R.SR:(i + 10) * R.SR]
            print(f"{o + i:6.0f} ", *(f"{10 * np.log10(np.median(v[c] ** 2) + 1e-9):6.1f}" for v in y), f"{hi:7.0f} {lo:7.0f} {int((x[c] > hi - .01 * abs(hi)).sum() + (x[c] < lo + .01 * abs(lo)).sum()):5d}", len(R.events(z)[0]) if i % 10 == 1 and len(z) == 10 * R.SR else "")


if __name__ == "__main__":
    dict(power=power, compare=compare, plant=plant, loudest=loudest)[sys.argv[1]](*sys.argv[2:])
