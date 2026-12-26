"""Two rows that the review asked for, written AFTER the score.  python3 -I review.py TABLE penguin.py
1. How often would made-up groups give a planned forecast as low as ours, with and without a link?
2. The shuffles of after.py again, now with a two-sided p."""
import importlib.util, sys
import numpy as np
sp = importlib.util.spec_from_file_location('penguin', sys.argv[2]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
d = m.Data(m.load(sys.argv[1])); a = m.risk(d.ans, d.come); ours = m.gain(d, d.ans, d.come)

print(f'1. the planned forecast at 5 s, ours {ours:+.1%}. Made-up groups, 2,000 tries a row')
for b in (0., 1.6, 3.):
    rng = np.random.default_rng(2765); q = np.array([m.gain(d, *m.made_up(rng, d, link=b)) for _ in range(2000)])
    print(f'   true link {b}: at or below ours in {np.mean(q <= ours):.0%}, better than without the answer in {np.mean(q > 0):.0%}')

print('2. answers shuffled, 4,000 times a row')
T0 = m.at(0, *a, d.Z, d.date)[0]
for name, key in (('date', d.date), ('activity and kind of call', [x + y for x, y in zip(d.ctx, d.call)]),
                  ('date and activity', [f'{x}{y}' for x, y in zip(d.date, d.ctx)]), ('played recording', [r['PlaybackTrack'] for r in d.rows])):
    key = np.unique(key, return_inverse=True)[1]; i = np.argsort(key, kind='stable'); rng = np.random.default_rng(2766); s = []
    for _ in range(4000):
        x = np.empty(d.n); x[i] = d.ans[np.lexsort((rng.random(d.n), key))]; s.append(m.at(0, *m.risk(x, d.come), d.Z, d.date)[0])
    s = np.array(s); one = (1 + np.sum(s >= T0 - 1e-9)) / 4001
    print(f'   within the same {name:26s} excess {T0:+.1f}, shuffled {s.mean():+.1f} on average | p one-sided {one:.3f}, two-sided {min(1, 2 * one):.3f}')
