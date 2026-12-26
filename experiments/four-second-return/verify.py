"""Recount the selection bounds and compare the two intact overlaps.

Uses the independent T-2996 forecast code and verified FLAC header durations.
One interval per eligible origin, no fitting on extra or unknown cases.
"""
from collections import Counter
from math import fsum, log
from pathlib import Path
import sys

sys.path.insert(0, str(Path("experiments/four-second-return").resolve()))
from check import L, M, Case, features, fit, groups, predict, waits
from support import duration, exposure


def panel(root, early):
    if early:
        L.U = L.SEC = 10**22
        data, dates = L.load(root)
    else:
        data, dates = M.load(root), M.DATES
    L.flag_duplicates(data, dates)
    sec, rows, prior = L.SEC, [], []
    for u, batch in sorted(groups(data, lambda r: r.unit).items()):
        if not any(w.focal == 1 for w in batch):
            continue
        batch.sort(key=lambda r: (r.start, r.line))
        ends = Counter(w.end for w in batch if w.focal == 1 and w.complete)
        original = {w: (int(d <= 5*sec) if hit else (0 if d >= 5*sec else -1))
                    for w, d, hit in waits(batch, sec) if d > 4*sec and ends[w.end] == 1}
        stop = None if early else duration(root, u)
        last = None
        for j, w in enumerate(batch):
            if last is None or w.start > last+30*sec:
                begin = w.start
            last = max(w.reach, last if last is not None else w.reach)
            if w.focal != 1 or not w.complete or ends[w.end] != 1:
                continue
            e, t = w.end, w.end+4*sec
            prefix = [r for r in batch if r.start <= t]
            if any(r.focal == 1 for r in prefix[j+1:]):
                continue
            if any(r.flag and r.reach >= e-60*sec for r in prefix):
                continue
            if any(r.block is not None and r.block <= t and r.reach+7*sec >= e for r in prefix):
                continue
            v = features(prefix, w, sec, False)
            case = Case(dates[w.tag], u, original.get(w, -1), v)
            rows.append(case)
            case.listed = None
            if not early and stop >= t+sec:
                window = [r for r in batch if t < r.start <= t+sec]
                blocked = (any(r.flag for r in window) or
                           any(r.block is not None and t < r.block <= t+sec for r in batch))
                case.listed = -1 if blocked else int(any(r.focal == 1 for r in window))
            if w not in original:
                continue
            original.pop(w)
            older = [r for r in prefix[:j] if r.focal == 1 and r.complete
                     and r.start >= begin and r.end < w.start]
            if older:
                a = max(older, key=lambda x: (x.end, x.start, x.line))
                if a.start-sec >= begin:
                    c = int(exposure(prefix, a.start, a.end))
                    prior.append(Case(case.day, u, case.y, v[:13]+[c]))
        assert not original
    assert (len(rows), len(prior)) == ((422, 311) if early else (126, 91))
    return rows, prior, sorted(set(dates.values()))


def summary(label, pairs, listed=False):
    x, c, mins, maxs = [], [], [], []
    for r, p in pairs:
        y = r.listed if listed else r.y
        gain = [log((1-p[2])/(1-p[1])), log(p[2]/p[1])]
        if y < 0:
            mins.append(min(gain))
            maxs.append(max(gain))
        else:
            x.append(gain[y])
            c.append(log(p[3]/p[1]) if y else log((1-p[3])/(1-p[1])))
    n = len(pairs)
    if not n:
        print(label, 0)
        return
    print(label, n, len(mins), *(f'{score:+.8f}' for score in
          (fsum(x)/len(x), fsum(c)/len(c), fsum(x+mins)/n, fsum(x+maxs)/n)))


def run(root):
    a, ax, days = panel(root, True)
    b, bx, maydays = panel(root, False)
    for label, train, transfer in [('expanded', a, b), ('prior', ax, bx)]:
        print(label, 'N unknown HX-H HC-H lower upper (C is shifted Z for expanded)')
        held = []
        for day in days:
            test = [r for r in train if r.day == day]
            fold = fit([r for r in train if r.day != day])
            pairs = predict(test, fold) if test else []
            summary(day, pairs)
            held.extend(pairs)
        summary('early', held)
        pred = predict(transfer, fit(train))
        for day in maydays+['both']:
            pairs = [(r, p) for r, p in pred if day in ('both', r.day)]
            summary(day, pairs)
            if label == 'expanded':
                sub = [(r, p) for r, p in pairs if r.listed is not None]
                summary(day+'-audio', sub)
                summary(day+'-listed', sub, True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
