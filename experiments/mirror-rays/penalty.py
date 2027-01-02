"""T-3305 regularizer ablation. 'pair' means two synthetic direct sources.

Adapted from @eugeneasib's fit and models in experiments/ble-track-forecast/run.py.
Copyright (c) 2026 Denis Shiryaev and whales2human contributors, MIT.
"""
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
from original import chord, forecast, loss, physical, unit
from scenes import GRID, PANELS, T, observations


def unpenalized(t, d, lag, image):
    def errors(x):
        pred, delay, _ = forecast(x, t, 280, image)
        return np.concatenate([((pred - d) / chord).ravel(),
                               ((delay - lag) / 5).ravel(),
                               np.zeros(6), np.zeros(6)])

    def start(phi):
        p = unit(d[:, :, 0].mean(axis=0)) * 1000
        x = np.r_[p.ravel(), np.zeros(3 if image else 6), phi, 0.0, 0.0]
        a, b, _ = forecast(x, t, 280, image)
        az = lambda v: np.arctan2(v[:, :, 1, 1], v[:, :, 1, 0])
        x[-2] = np.angle(np.exp(1j * (az(a) - az(d))).mean())
        x[-1] = np.median(lag - b)
        return least_squares(errors, x, method="trf", x_scale="jac", max_nfev=100)

    fits = [start(angle) for angle in np.arange(4) * np.pi / 2]
    best = min(fits, key=lambda a: a.cost)
    if any(f.status < 0 or not np.isfinite(f.cost) for f in fits):
        raise RuntimeError("least_squares failed")
    return best.x, int(best.status == 0), sum(f.status == 0 for f in fits)


def evaluate(panel, v):
    d, lag = observations(panel, v)
    a = unit(d[:3].mean(axis=0))
    b = np.median(lag[:3], axis=0)
    row = dict(panel=panel, x=v[0], y=v[1], z=v[2], length=280,
               constant=loss(d[3:], lag[3:], a, b))
    for image, name in [(True, "image"), (False, "two")]:
        x, capped, total = unpenalized(T[:3], d[:3], lag[:3], image)
        pred, delay, _ = forecast(x, T, 280, image)
        row[name] = loss(d[3:], lag[3:], pred[3:], delay[3:])
        row[name+"_physical"] = int(physical(x, 280, image))
        row[name+"_cap"] = capped
        row[name+"_caps"] = total
    return row


if __name__ == "__main__":
    writer = None
    for panel in PANELS:
        for velocity in GRID:
            row = evaluate(panel, velocity)
            if writer is None:
                writer = csv.DictWriter(sys.stdout, list(row), lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
            sys.stdout.flush()
        print(panel, "complete", len(GRID), file=sys.stderr, flush=True)
