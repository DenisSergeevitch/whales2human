"""T-199. Does a whale between two companions move toward faster clicking?"""
from collections import Counter
from decimal import Decimal
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np

from . import closing_range, trio_choice

ORIGINS = {"sw02_254": (40164, 37731, 38055), "sw05_199": (47147, 52995, 61032)}
BIAS = {"sw02_254": (-13.07, -14.46, -14.76), "sw05_199": (0, 0, 0)}


def detections(path):
    tags = {f'"{key}{i}"'.encode(): origin for key, starts in ORIGINS.items()
            for i, origin in zip("abc", starts)}
    data = {k: {} for k in tags}
    counts = Counter()
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != (
                "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"):
            raise ValueError("Expected S429C")
        f.seek(0)
        next(f)
        for line in f:
            if b"sw02_254" not in line and b"sw05_199" not in line:
                continue
            _, sec, tag, depth = line.split()
            if tag in tags:
                t = Decimal(sec.decode()) + tags[tag]
                d = float(depth)
                if not np.isfinite(d) or data[tag].setdefault(t, d) != d:
                    raise ValueError("Missing depth or conflicting entry")
                counts[tag] += 1
    for k, v in data.items():
        print("list", k.decode(), counts[k], len(v))
    return {day: [np.array(sorted(data[f'"{day}{i}"'.encode()].items()), float).T
                  for i in "abc"] for day in ORIGINS}


def clock(day, plots, lists):
    good = True
    for b, (t, depth) in enumerate(plots):
        errors = []
        for (x, y), bias in zip(lists, BIAS[day]):
            j = np.searchsorted(x, t).clip(1, len(x)-1)
            j -= t-x[j-1] <= x[j]-t
            errors.append(np.where(abs(x[j]-t) <= 1.5, abs(y[j]+bias-depth), np.nan))
        for a in range(3):
            valid = np.isfinite(errors[a]+errors[b])
            own, rival = [np.median(errors[k][valid]) if valid.any() else np.nan for k in (b, a)]
            print("clock", day, b, a, valid.sum(), own, rival)
            good &= valid.sum() >= 20 and (own <= 15 if a == b else own < rival)
    return bool(good)


def pace(x, t, minimum):
    i, j = np.searchsorted(x, [t-90, t-30])
    gaps = np.diff(x[i:j]).round(8)
    usual = gaps[(gaps >= minimum) & (gaps <= 2)]
    return np.median(usual) if len(usual) >= 10 else np.nan


def decisions(plots, lists, step, shift, minimum=.2):
    counts, missing = Counter(), Counter()
    out = []
    # Keep B on the fixed decision grid. Companions can use older valid dots.
    available = [(x[np.isfinite(y)], y[np.isfinite(y)]) for x, y in plots]
    for b, (times, depths) in enumerate(plots):
        past = dict(zip(times, depths))
        for t in times[::step]:
            counts["total"] += 1
            pre, last, now, after = [past.get(t+k, np.nan) for k in (-120, -60, 0, 60)]
            if not np.isfinite(pre+last+now):
                counts["history"] += 1
                continue
            if not np.isfinite(after):
                counts["followup"] += 1
                continue
            sides = []
            for a, (x, y) in enumerate(available):
                j = np.searchsorted(x, t, "right")-1
                if a != b and j >= 0 and t-x[j] < 60:
                    sides.append((y[j], a))
            if len(sides) < 2:
                counts["other"] += 1
                continue
            (top, u), (bottom, d) = sorted(sides)
            if min(top, now) < 50:
                counts["shallow"] += 1
                continue
            if min(now-top, bottom-now) < 20:
                counts["geometry"] += 1
                continue

            def contrast(end):
                up, down = [pace(lists[k][0], end-shift, minimum) for k in (u, d)]
                if not np.isfinite(up+down):
                    if end == t:
                        missing[tuple(k for k, gap in ((u, up), (d, down))
                                      if not np.isfinite(gap))] += 1
                    return np.nan
                return np.sign(up-down) if max(up, down)/min(up, down) >= 1.1 else 0

            sign = contrast(t)
            if not np.isfinite(sign):
                counts["few gaps"] += 1
                continue
            if not sign:
                counts["similar"] += 1
                continue
            earlier = contrast(t-60)
            near = np.sign((now-top)-(bottom-now))
            residual = (after-now)-(now-pre)/2
            out.append((b, t, sign, near, earlier if earlier else np.nan, residual))
    print("missing lists (upper first)", missing)
    print("screen", shift, minimum, counts, "kept", len(out))
    assert 2*counts["total"] == sum(counts.values())+len(out)
    return np.array(out).reshape(-1, 6)


def score(label, rows):
    if not len(rows):
        print(label, 0)
        return
    b, t, s, n, old, residual = rows.T
    losses = abs(residual-np.array([np.zeros_like(s), s, -s, n, old])*10)
    runs = 1+np.sum((np.diff(b) != 0) | (np.diff(t) != 60))
    if label.startswith("all"):
        best = max(0, np.median(s*residual))
        print("oracle", best, abs(residual-s*best).mean(),
              "wins/losses", (losses[1] < losses[0]).sum(), (losses[1] > losses[0]).sum())
    print(label, len(rows), runs, (s > 0).sum(), len(set(b)), *losses.mean(axis=1))


def main(clall, pdf, csv):
    lists = detections(clall)
    z, _ = closing_range.data(pdf)
    norway = trio_choice.norway(csv)
    gulf = [(40182+3*np.arange(len(y)), y) for y in z]
    north = [np.array([(t, v[0]) for t, v in sorted(g.items())]).T for g in norway.values()]
    for key, plots, step in (("sw02_254", gulf, 20), ("sw05_199", north, 1)):
        print(key, "clock passed", clock(key, plots, lists[key]))
        for shift, offset, minimum in [(0, 0, .2), (-15, -15, .2), (15, 15, .2), ("strict", 0, .4)]:
            rows = decisions(plots, lists[key], step, offset, minimum)
            score(f"all {key} {shift}", rows)
            for b, t, *values in rows:
                print("row", key, shift, int(b), int(t), *values)
            if shift:
                continue
            score("common", rows[np.isfinite(rows[:, 4])])
            for k in range(3):
                score(f"without {k}", rows[rows[:, 0] != k])
            hours = rows[:, 1]//3600
            for h in np.unique(hours):
                score(f"omit hour {h}", rows[hours != h])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
