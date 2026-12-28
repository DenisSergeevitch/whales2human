"""Reconstruct tracks and retain the unsmoothed echo measurements of each click."""
import hashlib
from pathlib import Path
import sys

import numpy as np


SOURCE = Path(__file__).resolve().parents[1] / "adeon" / "lander.py"
SHA256 = "0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643"
if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA256:
    raise ValueError("lander.py differs from the reviewed tracker")
sys.path.insert(0, str(SOURCE.parent))
try:
    import lander
finally:
    sys.path.pop(0)
if Path(lander.__file__).resolve() != SOURCE:
    raise ValueError("another lander module is loaded")


def tracks(d, up, depth, low):
    """Take all T-2986 detections of one file in strictly increasing time order."""
    if not len(d):
        return []
    if d.ndim != 2 or d.shape[1] != 10 or not np.all(np.diff(d[:, 0]) > 0):
        raise ValueError("expected ten columns and unique increasing detection times")
    cal = dict(T=np.eye(3), up=np.asarray(up, float))
    if low:
        cal.update(lander.LOW_TRACK)
    whales, pairs = lander.whales(d, cal, depth)
    if not whales:
        return []

    # lander.whales emits pairs in ascending direct row index (hit), even
    # when whales interleave or rounded directions repeat. Invert that order.
    paired = [np.flatnonzero(w["paired"]) for w in whales]
    t, az, el = (np.concatenate([w[k][p] for w, p in zip(whales, paired)])
                 for k in ("t", "raw_az", "raw_el"))
    order = np.argsort(t)
    if (pairs is None or not len(t) or not np.all(np.diff(t[order]) > 0)
            or any(len(pairs[k]) != len(t) for k in ("delay", "direct", "echo"))):
        raise ValueError("ambiguous or missing direct/echo pair")
    bearing, elevation = lander.azel(pairs["direct"], cal["up"])
    if not (np.all(np.abs(lander.ad(bearing - az[order])) < 1e-8)
            and np.all(np.abs(elevation - el[order]) < 1e-8)):
        raise ValueError("direct ray and track angles disagree")

    # Unsmoothed echo_check.misfit (../adeon/echo_check.py, lines 20–25).
    delay = pairs["delay"]
    _, high = lander.azel(pairs["echo"], cal["up"])
    r, z = lander.locate(elevation, delay, depth)
    off = high - np.degrees(np.arctan2(depth + z, r))
    inverse = np.argsort(order)
    start = 0
    for w, p in zip(whales, paired):
        q = inverse[start:start + len(p)]
        w["delay"] = np.full(len(w["t"]), np.nan)
        w["off"] = np.full(len(w["t"]), np.nan)
        w["delay"][p], w["off"][p] = delay[q], off[q]
        start += len(p)
    return whales
