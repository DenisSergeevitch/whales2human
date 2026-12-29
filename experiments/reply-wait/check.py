"""Post-result implementation check on the first illustrative panel only."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import library, schedules
from replay import rd, read, near
from score import score, close, ratios


def run(path):
    seed = np.random.SeedSequence(124465).spawn(3)[1].spawn(6)[2].spawn(3)
    rows = schedules(library(read(path)[0], .5), np.arange(40) % 4 < 2,
                     1, np.random.default_rng(seed[0]))
    tags = {i: [] for i in range(40)}
    for block, t, d, role in rows:
        tags[int(block)].append(dict(s=t, d=d, spk='O' if role else 'W', date=int(block)//4))
    far = {k: near(v) for k, v in tags.items()}
    mask = close(rows)
    assert sum(map(len, far.values())) == len(rows) - mask.sum()
    for v, x in [(tags, rows), (far, rows[~mask])]:
        obs, exp = rd.per_date({k: r for k, r in v.items() if r})
        table = score(x, np.arange(40)//4, 10, np.random.default_rng(979), 1000)
        t = np.array([[[sum(obs[i][d]) for d in 'WN'],
                       [obs[i][d][0] for d in 'WN'],
                       [exp[i][d][0] for d in 'WN']] for i in range(10)])
        assert np.array_equal(t[:, :2], table[:, :2])
        assert (table[:, 0] >= 10).all()
        print('blocks', sum(bool(y) for y in v.values()), 'rows', len(x),
              'identical pair and turn counts on all ten dates')
        print('1000 draws each, original', ratios(t.sum(axis=0)),
              'independent', ratios(table.sum(axis=0)))
        assert np.max(np.abs(ratios(t.sum(axis=0)) - ratios(table.sum(axis=0)))) < .02


if __name__ == '__main__':
    run(sys.argv[1])
