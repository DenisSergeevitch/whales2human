"""Forward interval join + BFGS versus backward join + Newton for every cell."""
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import restart_repeat_check as audit
import reciprocal_clocks as grid


def forward(folder):
    train = audit.rebuild(audit.read(folder, 0), 0)
    common = audit.refit(train, 26, 'y')
    cue = audit.refit(train, 25, 'x')
    tags = audit.read(folder, 1)
    records = {}
    for link in audit.LINKS[1].split():
        a, b = link[:4], link[4:]
        targets = {int(round(z.t*10)): z for z in tags[b].itertuples()
                   if z.anchor == 1 and z.restart and z.z >= 100 and np.isfinite(z.flag)}
        times = np.array(sorted(targets))
        for end in tags[a].itertuples():
            # Union of qualifying B boundaries as relative time varies.
            lag = times-int(round(end.t*10))
            for stamp in times[(lag >= 700) & (lag < 1700)]:
                z = targets[stamp]
                diff = stamp-int(round(end.t*10))
                vec = (*z.vec, 1, *end.vec, abs(z.z-end.z), diff/10, end.anchor)
                for k in range(max(-200, diff-1499), min(200, diff-900)+1):
                    key = (b, z.Index, k)
                    assert key not in records
                    records[key] = (int(end.prev), vec, z.flag, k if a < b else -k)
    keys = sorted(records)
    ar, x, y, d = map(np.array, zip(*(records[key] for key in keys)))
    x = x.astype(float)
    gains = []
    for mode in ('guard', 'clock'):
        if mode == 'clock':
            x[:, -2] -= np.array([k/10 for b, j, k in keys])
        p = expit(common(x))
        odds = p/(1-p)*1.5**(x[:, -1]-expit(cue(x)))
        f = odds/(1+odds)
        gains.append(np.log(np.where(y, f/p, (1-f)/(1-p))))
    return keys, ar, d, gains


def check(folder):
    keys, ar, d, gains = forward(folder)
    tags = grid.source.read(folder, False)
    train = grid.parent.trials(tags, grid.source.EARLY)
    frame = grid.score(train, grid.design(tags)).sort_values(['b', 'br', 'k'])
    assert keys == list(zip(frame.b, frame.br, frame.k))
    np.testing.assert_array_equal(ar, frame.ar)
    np.testing.assert_array_equal(d, frame.d)
    for name, result in zip(['guard', 'clock'], gains):
        np.testing.assert_allclose(result, frame[name], atol=1e-6, rtol=0)
        print(name, len(keys), 'checked, max error', max(abs(result-frame[name])))
    frame['check'] = gains[1]
    g = frame.groupby(['d', 'group']).check.mean().unstack()
    print('minimum', g.min().mean(), 'maximum', g.max().mean())
    print('floors at 5.9 and 6.0 seconds', g.loc[-59:59].min().mean(), g.loc[-60:60].min().mean())


if __name__ == '__main__':
    check(Path(sys.argv[1]))
