"""Does the current carry the whales? Rival 2 of plan.md, for the place with a current meter near by: Clayoquot Slope (CQSH), 3.7 km from the profiler at Bullseye (NC89).

    ONC_TOKEN=... python3 water.py get CURRENT 2024-01 [...]    the 75 kHz profiler month by month, quarter-hour means, 610 to 1,241 m. The archive makes each file on demand
    python3 water.py ask TABLE.csv.gz CURRENT HEADING [KM]      table of together.py, written heading of the frame, middle distance of the whales (3 km if not known)
    python3 water.py try CURRENT                                made-up whales: carried by this very current, going one way of their own, or each its own way

Per run of dates: the one way that explains the drifts of all whales in pairs best (each drift by its error, least squares), and the same fit to the drifts this current would give them.
The current is the likelier cause if the two ways are within 45 degrees in most runs, weighted as in the score, and its drift is at least half of the one heard."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np

import together as T

far, NEAR = T.far, 45.0
TOP, BOTTOM = 700.0, 1100.0                                                  # m, where sperm whales hunt on this slope by assumption, 200 to 600 m above its ground


def get(out, months):
    import io
    import time
    import archive as A
    import xarray as xr
    for m in months:
        a = dt.date(int(m[:4]), int(m[5:]), 1)
        b = (a + dt.timedelta(32)).replace(day=1)
        r = A.ask("dataProductDelivery/request", locationCode="NC89", deviceCategoryCode="ADCP75KHZ", dataProductCode="RADCPTS", extension="nc", dateFrom=f"{a}T00:00:00.000Z", dateTo=f"{b}T00:00:00.000Z",
                  dpo_ensemblePeriod=900, dpo_velocityBinmapping=1, dpo_corScreen=64, dpo_errVelScreen=2, dpo_falseTarScreen=255, dpo_3beam="On")
        run, k, got = A.ask("dataProductDelivery/run", dpRequestId=r["dpRequestId"])[0]["dpRunId"], 1, []
        while True:
            try:
                x = A.get("dataProductDelivery/download", dpRunId=run, index=k)
            except RuntimeError as e:
                if "maximum valid index" in str(e):
                    break
                raise
            if x.lstrip()[:1] == b"{":
                time.sleep(10)
                continue
            got.append(x)
            k += 1
        for x in got:
            if x[:3] == b"CDF" or x[1:4] == b"HDF":
                d = xr.open_dataset(io.BytesIO(x), decode_times=True)
                np.savez(Path(out) / f"{m}.npz", time=(d["time"].values - np.datetime64("1970-01-01")) / np.timedelta64(1, "D"), u=d["u"].values, v=d["v"].values, depth=d["depth"].values)


def current(folder):
    """hourly means of the current to the east and to the north between TOP and BOTTOM: {hour since 1970: (u, v)} in m/s"""
    out = {}
    for f in sorted(Path(folder).glob("*.npz")):
        with np.load(f) as z:
            d, t = z["depth"], z["time"].astype(float)
            d = d[0] if d.ndim > 1 else d
            k = (d >= TOP) & (d <= BOTTOM)
            w = [np.where(abs(z[c][k]) < 10, z[c][k], np.nan) for c in "uv"]
        ok = np.isfinite(w[0]).mean(0) > 0.5
        for h in np.unique((t[ok] * 24).astype(int)):
            m = ok & ((t * 24).astype(int) == h)
            if m.sum() >= 2:
                out[int(h)] = tuple(float(np.nanmean(x[:, m])) for x in w)
    return out


def begin(rec):
    return dt.datetime.strptime(rec.split(".")[1][:15], "%Y%m%dT%H%M%S").replace(tzinfo=dt.timezone.utc).timestamp()


def whales(files, water, heading):
    """per run of dates the whales that are in a pair: compass bearing, drift by its error, drift in degrees a minute, current"""
    out, last = [], None
    for (rec, day), w in sorted(files.items(), key=lambda f: f[0][0]):
        paired = sorted({i for i in range(len(w)) for j in range(len(w)) if i != j and len(far.pairs({(rec, day): [w[i], w[j]]})[0])})
        now = water.get(int(begin(rec) // 3600))
        if not paired or now is None:
            continue
        date = int(begin(rec) // 86400)
        if last is None or date > last + 1:
            out.append([])
        last = date
        for i in paired:
            z, b = far.drift(w[i])
            out[-1].append((w[i][:, 1].mean() + heading, z, b, *now))
    return [np.array(r) for r in out]


def way(r, y):
    """the one way (east, north) that explains the drifts y best"""
    a = np.radians(r[:, 0])
    return np.linalg.lstsq(np.column_stack([np.cos(a), -np.sin(a)]), y, rcond=None)[0]


def judge(runs, km):
    rows = []
    for r in runs:
        if len(r) < 2:
            continue
        a = np.radians(r[:, 0])
        by = np.degrees((r[:, 3] * np.cos(a) - r[:, 4] * np.sin(a)) * 60 / (km * 1e3))   # degrees a minute that this current would give at that distance
        p, q = way(r, r[:, 1]), way(r, by)
        off = np.degrees(np.arccos(np.clip(p @ q / (np.linalg.norm(p) * np.linalg.norm(q) + 1e-12), -1, 1)))
        rows.append((off, len(r) * np.linalg.norm(p), np.median(abs(by)), np.median(abs(r[:, 2])), len(r)))
    if not rows:
        return None
    off, w, by, heard, n = np.array(rows).T
    return dict(runs=len(rows), whales=int(n.sum()), near=float(w[off < NEAR].sum() / w.sum()), size=float(np.average(by, weights=n) / np.average(heard, weights=n)), off=float(np.average(off, weights=w)))


def say(j):
    v = "the current is the likelier cause" if j["near"] > 0.5 and j["size"] >= 0.5 else "the current does not explain it by this rule"
    return f"{j['runs']} runs of dates, {j['whales']} whales in pairs. Ways within {NEAR:.0f} degrees in {j['near']:.0%} of the weight (by chance 25%), {j['off']:.0f} degrees off in the middle. The current would give {j['size']:.0%} of the drift heard: {v}"


def made(water, kind, rng, runs=16, speed=0.25, km=3.0):
    """made-up whales, two to six in a run of dates, with the errors of the development half"""
    hours, out = np.array(sorted(water)), []
    for _ in range(runs):
        h0, r, one = rng.choice(hours), [], rng.uniform(0, 2 * np.pi)
        for _ in range(rng.integers(1, 4)):                                  # stretches with two whales
            h = h0 + rng.integers(0, 24)
            if h not in water:
                continue
            u, v = water[h]
            for _ in range(2):
                b, d, own = rng.uniform(0, 360), km * 1e3 * np.exp(rng.normal(0, 0.4)), one if kind == "one way" else rng.uniform(0, 2 * np.pi)
                e, n = (u, v) if kind == "carried" else (0, 0)
                e, n = e + speed * np.sin(own) * (kind != "carried" or 0.5), n + speed * np.cos(own) * (kind != "carried" or 0.5)
                y = np.degrees((e * np.cos(np.radians(b)) - n * np.sin(np.radians(b))) * 60 / d) + rng.normal(0, 0.04)
                r.append((b, np.clip(y / 0.04, -3, 3), y, u, v))
        if r:
            out.append(np.array(r))
    return out


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "get":
        get(a[0], a[1:])
    elif what == "try":
        W, rng = current(a[0]), np.random.default_rng(3)
        s = np.array([np.hypot(*x) for x in W.values()])
        print(f"{len(W)} hours of current between {TOP:.0f} and {BOTTOM:.0f} m, middle speed {np.median(s):.3f} m/s, one in ten above {np.percentile(s, 90):.3f}")
        for kind in ("carried", "one way", "each its own"):
            J = [judge(made(W, kind, rng), 3.0) for _ in range(300)]
            print(f"  {kind:13s}: the current is named in {np.mean([j['near'] > 0.5 and j['size'] >= 0.5 for j in J]):.0%}. Within 45 degrees {np.mean([j['near'] for j in J]):.0%} of the weight, size {np.median([j['size'] for j in J]):.0%}")
    else:
        km = float((a[3:] + ["3"])[0])
        j = judge(whales(T.read(a[0]), current(a[1]), float(a[2])), km)
        print(say(j) if j else "no whales in pairs with a current of the same hour")
