"""Local sensitivity at the truth. 'pair' means two synthetic direct sources."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import original
from scenes import GRID, PANELS, T, points


def one(panel, v, image, step):
    xyz = points(panel, v)
    vel = (xyz[2]-xyz[1])/10
    fields = vel[0] if image else vel.ravel()
    truth = np.r_[xyz[1].ravel(), fields, 0., 0., 100.]
    scale = np.r_[np.full(6, 10.), np.ones(len(fields)), np.radians([1, 1]), 1.]

    def predictions(dx):
        rays, delays, _ = original.forecast(truth+scale*dx, T, 280, image)
        # Rows at each epoch are grouped here. The permutation leaves
        # Euclidean norms and right singular vectors unchanged.
        return np.hstack([rays.reshape(6, -1)/original.chord,
                          delays/5]).reshape(2, 42)

    def diff(dx):
        return predictions(dx)-predictions(-dx)

    early, late = np.stack([diff(row)/(2*step)
                            for row in step*np.eye(len(scale))], axis=2)
    _, s, right = np.linalg.svd(early, full_matrices=False)
    cond = s[0]/s[-1] if s[-1] > 0 else np.inf
    if s[-1] <= 1e-8*s[0]:
        return s[-1], cond, np.nan, np.nan
    direction = right[-1]
    ratio = np.linalg.norm(late@direction)/np.linalg.norm(early@direction)
    before, after = np.linalg.norm(diff(.01*direction), axis=1)
    return s[-1], cond, ratio, abs((after/before)/ratio-1)


def describe(data):
    return " ".join(f"{z:.7g}" for z in (data.min(), np.median(data), data.max()))


if __name__ == "__main__":
    print("All scenes synthetic. pair = two simulated direct sources.")
    for step in (1e-4, 1e-5):
        print("finite-difference step", step, "(min median max)")
        for panel in PANELS:
            for image in ((True, False) if panel != "pair" else (False,)):
                a, b, c, d = np.array([one(panel, v, image, step) for v in GRID]).T
                ok = np.isfinite(c)
                print(panel, "image" if image else "two", "resolved", ok.sum(),
                      "/", len(GRID), "sigma_min", describe(a), "condition", describe(b))
                if ok.any():
                    print("late/early", describe(c[ok]),
                          "max relative deviation", f"{d[ok].max():.7g}")
