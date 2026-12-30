"""Post-result audit. At which stage does the projected interval become empty?"""
from itertools import groupby
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
from links import FS, CONE, band, calibration, energy, lander, pick
from run import save

STAGES = ("power", "maximum", "spacing", "usable", "calibration", "centroid", "cone")


def trace(x, cal, origin, rows):
    # Record candidates before the spacing rule and at each later stage.
    peaks = []

    def candidates(e, nf, thr, mind):
        m = 1 + np.where((e[:-2] <= e[1:-1]) & (e[1:-1] > e[2:]))[0]
        peaks.append(m[e[m] > nf[m // FS]*thr] + origin)
        return pick(e, nf, thr, mind)

    old = lander._band, lander._energy, lander._pick
    try:
        lander._band, lander._energy, lander._pick = band, energy, candidates
        raw, _ = lander.detect(x)
    finally:
        lander._band, lander._energy, lander._pick = old
    usable = lander.usable(raw).astype("f4")
    fitted, u = lander.directions(usable, cal, 11.8)
    keep = fitted[:, 8] < 4.6

    def times(d):
        return np.rint(d[:, 0].astype(float)*FS).astype(int) + origin

    normal = times(fitted[keep])
    stages = [peaks[0], times(raw), times(usable), times(fitted), normal]
    for r in rows:
        q = int(r["at_q"])
        anchor = u[keep][np.flatnonzero(normal == int(r["a"])).item()]
        dots = u @ anchor
        within = abs(stages[-2] - q) <= 64
        pre = int(np.any(dots[within] >= CONE))
        here = dots[within & keep]
        assert not np.any(here >= CONE)
        angle = np.rad2deg(np.arccos(np.clip(max(here), -1, 1))) if len(here) else None
        clear = all(min(abs(normal - int(r["at_"+k]))) > 64
                    for k in ("q", "half", "linear", "mirror"))
        passes = [not int(r["below"])] + [np.any(abs(s-q) <= 64) for s in stages]
        assert all(a or not b for a, b in zip(passes, passes[1:]))
        stage = STAGES[sum(passes)]
        failed = ""
        if stage == "usable":
            z = raw[abs(stages[1]-q) <= 64]
            norm = np.linalg.norm(z[:, 2:5], axis=1)
            if np.all(z[:, 6] >= .5):
                failed += "R"
            if np.all((norm <= .4) | (norm >= 1.6)):
                failed += "N"
            if np.all(z[:, 7] <= .35):
                failed += "C"
            failed = failed or "mixed"
        yield dict(pair=r["pair"], target=r["target"], wM=r["wM"],
                   stage=stage, failed=failed, pre=pre, clear=int(clear),
                   angle="" if angle is None else round(angle, 3))


def audit(cache, rows):
    panel = audio.panel()
    devices = {r["recorder"]: r for r in audio.rows(audio.INDEX / "recorders.csv")}
    cals = [calibration(devices[u]) for u in audio.UNITS]
    out = []
    for (i, side), group in groupby(rows, lambda r: (int(r["pair"]), r["target"])):
        x, y, d, _ = panel[i-1]
        j = int(side == "705")
        wave = audio.read((x, y)[j], cache).T.astype("f4") / 2**31
        out.extend(trace(wave, cals[j], (0, (325-d)*FS)[j], group))
    save(cache / "gates.csv", sorted(out, key=lambda r: tuple(int(r[k]) for k in ("pair", "target", "wM"))))


if __name__ == "__main__":
    cache = Path(sys.argv[1])
    audit(cache, audio.rows(cache / "gaps.csv"))
