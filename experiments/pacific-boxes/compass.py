"""Do the whales drift because the frame turns? By the frame's own field sensor at the Barkley node, minute by minute.

    ONC_TOKEN=... python3 compass.py TABLE.csv.gz KEEP.npz      # table of together.py write. KEEP: the headings are fetched once and kept there

If the frame turns clockwise, every bearing falls by as much. So the drift of a whale against the drift of the heading at the same minutes would have a slope of -1, less what the noise of
the sensor takes away: that share is told by its own scatter. Only dates with two whales or more at once."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np

import together as T

UTC = dt.timezone.utc


def headings(days):
    import archive as A
    t, h = [], []
    for d in days:
        a = dt.datetime.strptime(d, "%Y%m%d")
        r = A.ask("scalardata/location", locationCode="BACNH", deviceCategoryCode="ORIENTATION", dateFrom=f"{a:%Y-%m-%d}T00:00:00.000Z", dateTo=f"{a + dt.timedelta(1):%Y-%m-%d}T00:00:00.000Z",
                  resamplePeriod=60, resampleType="avg", rowLimit=100000, metadata="minimum", sensorCategoryCodes="magnetic_x,magnetic_y")
        q = {s["sensorCategoryCode"][-1]: s["data"] for s in r["sensorData"] or []}
        if len(q) == 2:
            n = min(len(q[c]["values"]) for c in "xy")
            t += [dt.datetime.fromisoformat(x.replace("Z", "+00:00")).timestamp() for x in q["x"]["sampleTimes"][:n]]
            h += list(np.degrees(np.arctan2(-np.array(q["y"]["values"][:n], float), np.array(q["x"]["values"][:n], float))))
    return np.array(t), np.array(h)


def slope(t, y):
    x = (t - t.mean()) / 60
    b = x @ y / (x @ x)
    return b, np.sqrt(((y - y.mean() - b * x) ** 2).sum() / max(len(x) - 2, 1) / (x @ x))


def main(table, keep):
    files = {k: v for k, v in T.read(table).items() if k[0].startswith("BACNH")}
    days = sorted({k[0].split(".")[1][:8] for k, v in files.items() if len(v) > 1})
    if not Path(keep).exists():
        np.savez(keep, **dict(zip("th", headings(days))))
    with np.load(keep) as z:
        t, h = z["t"], z["h"]
    P = []
    for (rec, _), whales in files.items():
        s = dt.datetime.strptime(rec.split(".")[1][:15], "%Y%m%dT%H%M%S").replace(tzinfo=UTC).timestamp()
        for w in whales:
            m = (t >= s + w[0, 0] - 30) & (t <= s + w[-1, 0] + 30)
            if m.sum() >= 4 and w[-1, 0] - w[0, 0] >= 180:
                P.append((*slope(t[m], h[m]), T.far.drift(w)[1]))
    a, e, d = np.clip(np.array(P), -0.5, 0.5).T
    b, error = a @ d / (a @ a), d.std() / np.sqrt(a @ a)
    shared = 0.4 * np.median(abs(d)) / 0.6745                                # a turn that gives whales a likeness of 0.16 = 0.4 squared
    seen = shared ** 2 / (shared ** 2 + np.mean(e ** 2))
    print(f"{len(np.unique((t // 86400).astype(int)))} of {len(days)} dates have the sensor, {len(P)} tracks. The heading drifts by {np.median(abs(a)):.3f} degrees a minute in the middle, of which noise {np.median(e):.3f}. The whales drift by {np.median(abs(d)):.3f}")
    print(f"slope of the whales against the heading {b:+.2f} (error {error:.2f}). A turn that alone gives a likeness of 0.16 would show as {-seen:+.2f}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
