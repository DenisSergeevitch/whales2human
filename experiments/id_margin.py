"""T-1446. Arguments: data root, id_waveform.py, id_pulse.py."""
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import runpy
import sys

import numpy as np

source = Path(sys.argv[3])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
        "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e"):
    raise ValueError("Use #1399 at 4a8b4ddde")
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(str(source))
g = p["g"]
days, y, lag = g["days"], g["y"], p["peak"]
assert len(y) == 231 and g["idx"] == sorted(g["idx"])


def quality(i):
    x = g["audio"][i]
    a = np.mean([p["curve"](x[t-88:t+353]) for t in p["peaks"](i)], axis=0)
    winner = np.argmax(a)
    local = (a > np.r_[-np.inf, a[:-1]]) & (a >= np.r_[a[1:], -np.inf])
    rivals = local & (abs(np.arange(len(a))-winner) >= 3)
    return 89 + winner, a[winner], a[winner]-a[rivals].max(initial=0.)


replay, height, gap = np.array([quality(i) for i in g["idx"]]).T
assert np.array_equal(replay, lag)


def score(earlier):
    print("earlier only", earlier, "all / height / gap: n hits ties")
    masks = np.zeros((3, len(y)), dtype=bool)
    hit = np.zeros(len(y))
    tied = np.zeros(len(y), dtype=bool)

    def report(group):
        return [(int(m.sum()), hit[m].sum(), int(tied[m].sum())) for m in masks & group]

    daily = []
    for day in g["score_days"]:
        train = days < day if earlier else days != day
        labels = sorted(set(y[train]))
        supported = [i for i in labels if len(set(days[train & (y == i)])) >= 2]
        test = (days == day) & np.isin(y, supported)
        if len(set(y[test])) < 2:
            continue
        idx = np.flatnonzero(test)
        masks[0, idx] = True
        for mask, quality_values in zip(masks[1:], (height, gap)):
            order = np.argsort(quality_values[idx], kind="stable")
            mask[idx[order[len(idx)//4:]]] = True
        med = np.array([np.median(lag[train & (y == label)]) for label in labels])
        for j in idx:
            dist = abs(lag[j]-med)
            best = dist <= dist.min()+1e-10
            tied[j] = best.sum() > 1
            hit[j] = best[labels.index(y[j])] / best.sum()
        print(day, report(test))
        daily.append([h/n for n, h, _ in report(test)])
    if earlier:
        assert masks[0].sum() == 103 and len(daily) == 4
    else:
        assert np.array_equal(masks[0], g["keep"]) and tied.sum() == 30
    print("pooled", report(masks[0]))
    for label in sorted(set(y[masks[0]])):
        print(label, report(y == label))
    print("equal dates", np.mean(daily, axis=0))
    gains = np.array(daily)[:, 2:] - np.array(daily)[:, :2]
    print("omit: gap minus all, gap minus height", (gains.sum(0)-gains)/(len(daily)-1))


score(False)
score(True)
