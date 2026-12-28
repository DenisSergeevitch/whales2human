"""Add local background to the linked tracks in noise-plan.md."""
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
offsets = (-640, -512, -384, -256, 256, 384, 512, 640)
views = [(2, d) for d in (0, *offsets)]


def hit(a, b):
    q = []
    for order in score["ORDERS"]:
        v = score["features"](a[:,:,None], b[list(order),:,None],
                              [(0,1), (0,2), (1,2)], (0,1,2))
        if v is None:
            raise ArithmeticError("undefined score")
        q.append(v[0])
    return int(q[0] > max(q[1:]) + score["TOL"])


def mix(w, b, target):
    # w is station x ordinal x samples x views, each with unit norm.
    f = np.zeros_like(b)
    np.divide(target - b, 1-b, out=f, where=b < target)
    np.testing.assert_allclose((1-f)*b + f, np.maximum(b, target), atol=1e-12)
    pulse = w[:,:,:,0] * np.sqrt(1-f)[:,:,None]
    background = w[:,:,:,1:] * np.sqrt(f)[:,:,None,None]
    hits = []
    for i, sa, sb in product(range(8), (-1,1), (-1,1)):
        a = pulse[0] + sa*background[0,:,:,i]
        b_mix = pulse[1] + sb*background[1,:,:,7-i]
        hits.append(hit(a, b_mix))
    return np.mean(hits), (f > 0).sum(), (f == 1).sum()


def row(events, case):
    # Slots: candidate return, linked first track in E, linked second in D.
    clips = np.stack([[events[case,role,s][sl] for s in ("384","705")]
                      for role,sl in [("E",slice(3,6)), ("E",slice(0,3)), ("D",slice(3,6))]])
    power = np.sum(clips**2, axis=-2)
    if not np.isfinite(power).all() or power.min() <= 0:
        raise ArithmeticError("invalid slice")
    ratio = power[:,:,:,0] / np.median(power[:,:,:,1:], axis=-1)
    b = np.minimum(1, 1/ratio)
    unit = clips / np.sqrt(power[:,:,:,None,:])
    shifted = b[0].copy()
    shifted[1] = np.roll(shifted[1], -1)
    original = [hit(*x[:,:,:,0]) for x in clips]
    results = [[mix(unit[i], b[i], c) for i in (1,2)] for c in [b[0], shifted]]
    return 10*np.log10(ratio), original, results


def report(folder):
    events, invalid = score["field_rows"](folder, views)
    panel = {}
    for key in sorted({k[0] for k in events} - invalid):
        try:
            panel[key] = row(events, key)
        except ArithmeticError:
            invalid.add(key)
    print("support", len(panel), "omitted", sorted(invalid))
    days = np.array([k[0] for k in panel])
    db, original, results = (np.array(col) for col in zip(*panel.values()))
    print("median dB E-Y E-X D-Y", score["arrays"](np.median(db,axis=(0,2,3))))
    print("original", score["arrays"](original.sum(axis=0)))
    print("windows per linked track", len(panel)*6)
    for k, name in enumerate(["matched", "shifted"]):
        print(name, "E-X then D-Y, order credits / changed / wholly replaced")
        print(results[:,k].sum(axis=0))
        summary = np.column_stack([original, results[:,k,:,0]])
        by_day = np.array([summary[days == d].mean(axis=0) for d in np.unique(days)])
        rates = by_day.mean(axis=0)
        print("equal dates (%) E-Y E-X D-Y mixed E-X D-Y", score["arrays"](100*rates))
        gap = rates[1:3] - rates[0]
        reduction = rates[1:3] - rates[3:]
        print("fraction closed", score["arrays"](np.divide(
            reduction, gap, out=np.full(2, np.nan), where=gap>0)))
        for i,d in enumerate(np.unique(days)):
            kept = np.delete(by_day, i, axis=0).mean(axis=0)
            print("reduction omitting", d, score["arrays"](100*(kept[1:3] - kept[3:])))


if __name__ == "__main__":
    report(Path(sys.argv[1]))
