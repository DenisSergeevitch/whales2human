"""Post hoc checks of attachment, clock sensitivity and decision-time information."""
import sys
from collections import Counter
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import depth_order as model


def until(calls, end):
    """Per-decision censored versions of the two annotation tables."""
    if calls is None:
        return None
    visible = []
    for c in calls:
        if c.start > end:
            continue
        if c.start+sum(c.gaps) <= end:
            visible.append(c)
            continue
        k = sum(t <= end for t in accumulate(c.gaps, initial=c.start))-1
        visible.append(model.Call(c.row, c.start, c.gaps[:k], c.role))
    return visible


def scan(root, events):
    primary = model.annotations(model.checked(root, model.S19), {k[:3] for k in model.DATES})
    old = model.annotations(model.checked(root, model.S01), {k[:3] for k in model.DATES if k != model.TEST})
    lookup = {e.call.row: e for e in events}
    covered, deep, prior = [], [], []
    shifted = {-5: [], 0: [], 5: []}
    lost, changed, tested = Counter(), [], 0
    for tag, (date, stop) in model.DATES.items():
        raw = loadmat(model.checked(root, f"S06/sw{date[2:4]}_{tag}prh10.mat"),
                      variable_names=["p", "pitch"], squeeze_me=True)
        z = np.column_stack([raw["p"], np.degrees(raw["pitch"])])[:-600]
        if stop:
            z = z[:(stop-30)*10]
        calls, check = primary[tag], old.get(tag)
        marks, original = model.marks(calls), model.marks(check or [])
        last = -60
        for c in sorted(calls, key=lambda r: (r.issue, r.row)):
            if c.role == 1:
                continue
            t = c.issue
            end = t*model.TICK
            now, then = until(calls, end), until(check, end)
            short = next(r for r in now if r.row == c.row)
            full = model.problem(c, calls, marks, check, original)
            cut = model.problem(short, now, model.marks(now), then, model.marks(then or []))
            tested += 1
            if full != cut or (not cut and c.gaps[:4] != short.gaps[:4]):
                changed.append(c.row)
            if cut:
                continue
            cue = "contract" if sum(c.gaps[:2]) > sum(c.gaps[2:4]) else "other"
            if t < 300 or t >= len(z) or not np.isfinite(z[t-300:t+1]).all():
                lost["past", cue] += 1
                continue
            if t+50 >= len(z) or not np.isfinite(z[t+1:t+51]).all():
                lost["future", cue] += 1
                continue
            if t-last < 60:
                continue
            last = t
            covered.append(c.row)
            deep.append(z[t-300:t+51, 0].min() > 5)
            prior.append(model.observation(z, now, short, t-16)[0][2])
            if model.observation(z, now, short, t)[0] != lookup[c.row].now[0]:
                changed.append(c.row)
            for shift in shifted:
                j = t+shift
                if j < 300 or j+50 >= len(z) or not np.isfinite(z[j-300:j+51]).all():
                    raise ValueError(f"Shifted coverage differs at {c.row}")
                # Move sensors only. Call counts remain on the annotation clock.
                x, y = model.observation(z, calls, c, j)
                shifted[shift].append((x[:6]+lookup[c.row].now[0][6:], y))
    print("Censored incoming rows", tested, "changes", changed, "coverage exclusions", dict(lost))
    if changed or covered != list(lookup):
        raise ValueError("Decision or feature changed after removing future marks")
    return np.array(deep), np.array(prior), shifted


def main(root):
    events = model.select(root, True)
    tags = np.array([e.tag for e in events])
    ids = np.array([e.call.row for e in events])
    gaps = np.array([e.call.gaps[:4] for e in events])
    deep, prior, shifted = scan(root, events)
    for shift in (0, -5, 5):
        inputs, y = zip(*shifted[shift])
        x = np.column_stack([inputs, np.sort(gaps, axis=1)/1e9])
        y = np.array(y)
        h, _ = model.forecast(x, y, tags)
        a, _ = model.forecast(np.column_stack([x, model.contrast(gaps)]), y, tags)
        if shift == 0:
            y0, a0 = y, a
        for label, rows in (("dev", tags != model.TEST), ("103a", tags == model.TEST)):
            model.summary(label+str(shift), tags[rows], y[rows], x[rows, 2], h[rows], a[rows])
            if not shift:
                keep = rows & deep
                model.summary(label+" deep", tags[keep], y[keep], x[keep, 2], h[keep], a[keep])
                print(label, "deep by tag", dict(Counter(tags[keep].tolist())))
                print(label, "same sign before onset, at issue, both",
                      sum((prior*y > 0) & rows), sum((x[:, 2]*y > 0) & rows),
                      sum((prior*y > 0) & (x[:, 2]*y > 0) & rows))
            else:
                print(label, "outcome reversals", *ids[rows & (y*y0 < 0)])
                print(label, "order forecast reversals", *ids[rows & (a*a0 < 0)])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
