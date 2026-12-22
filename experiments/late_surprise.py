"""Conditional wearer re-entry from annotated coda timing. See late-surprise-plan.md."""
import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from masked import T, data


def collect(records):
    rows, flow = [], Counter()
    for (date, rec), seq in records.items():
        flow.update(files=1, calls=len(seq), clicks=sum(len(c.us) for c in seq))
        block = []
        for a in seq:
            if not a.good or a.role <= 1 or len(a.us) < 4:
                continue
            flow['candidates'] += 1
            start = a.start
            freeze = start + 1_500_000
            if a.us[-1] > freeze - 200_000:
                flow['late'] += 1
                continue
            if any(c is not a and c.start <= freeze and max(c.us) >= start for c in seq):
                flow['overlap'] += 1
                continue
            past = [c for c in seq if start - 10*T <= c.start < start]
            wearer = [c.start for c in past if c.role == 1]
            if any(not c.good for c in past):
                flow['bad_history'] += 1
                continue
            if not wearer:
                flow['no_history'] += 1
                continue
            future = [c for c in seq if freeze < c.start <= freeze + 6*T]
            target = next((c for c in future if c.role == 1), None)
            if any(not c.good and (target is None or c.start <= target.start) for c in future):
                flow['bad_followup'] += 1
                continue
            if target is None:
                flow['no_target'] += 1
                continue
            gaps = np.log(np.diff(a.us) / T)
            early, late = abs(gaps[[0, -1]] - np.median(gaps))
            period = (wearer[-1]-wearer[-2])/T if len(wearer) >= 2 else 10
            base = [(freeze-wearer[-1])/T, period, len(wearer) == 1,
                    len(wearer), len(past)-len(wearer), (a.us[-1]-start)/T,
                    len(a.us), gaps.std(), early+late]
            block.append((date, rec, a.key, target.key, (target.start-freeze)/T,
                          base, late-early))
            flow.update(scored=1, cue_clicks=len(a.us))
        if block:
            flow.update(scored_files=1, singletons=int(len(block) == 1))
            for i, row in enumerate(block):
                rows.append((*row, block[i-1][-1]))
    print(flow)
    return rows


def predict(x, y, test):
    train = x[~test]
    spread = train.std(axis=0)
    z = (x - train.mean(axis=0)) / np.where(spread > 0, spread, 1)
    w = z[~test]
    mean = y[~test].mean()
    coef = np.linalg.solve(w.T @ w + 10*np.eye(w.shape[1]), w.T @ (y[~test]-mean))
    return np.clip(mean + z[test] @ coef, 0, 6), coef[-1]


def score(rows, misses):
    date, rec, cue, target, y, base, real, decoy = map(np.array, zip(*rows))
    print('unique targets', len(set(target)), 'rotated changes', sum(real != decoy))
    scores = []
    for day in np.unique(date):
        test = date == day
        p, _ = predict(base, y, test)
        q, slope = predict(np.c_[base, real], y, test)
        r, _ = predict(np.c_[base, decoy], y, test)
        losses = (np.array([p, q, r]) - y[test])**2
        scores.append(losses.mean(axis=1))
        worse = losses[1] > losses[0]
        print(day, test.sum(), worse.sum(), scores[-1], 'slope', round(slope, 6))
        for j in np.argsort(losses[0]-losses[1]):
            if not worse[j]:
                break
            i = np.flatnonzero(test)[j]
            print(rec[i], cue[i], target[i], 'contrast, observed, base, real',
                  np.round([real[i], y[i], p[j], q[j]], 6))
            if not misses:
                break
    print('mean', np.mean(scores, axis=0))
    gains = np.array(scores)[:, [0, 2]] - np.array(scores)[:, [1]]
    deleted = (gains.sum(axis=0)-gains) / (len(gains)-1)
    print('gain range vs baseline and rotation', deleted.min(axis=0), deleted.max(axis=0))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--all-misses', action='store_true')
    args = parser.parse_args()
    rows = collect(data(args.folder, False))
    score(rows, args.all_misses)

    # Post hoc sensitivity. Freeze the original scores above. Select one cue per
    # marked return, then rebuild the rotation on the retained rows in REC order.
    from itertools import groupby
    for keep in ('earliest', 'latest'):
        chosen = {}
        for row in rows:
            if keep == 'latest' or row[3] not in chosen:
                chosen[row[3]] = row
        reduced = []
        for _, group in groupby(chosen.values(), key=lambda row: row[:2]):
            block = list(group)
            for i, row in enumerate(block):
                reduced.append((*row[:-1], block[i-1][-2]))
        print('Post hoc sensitivity, keeping', keep, 'cue per target')
        score(reduced, args.all_misses)
