"""Hatteras 2017-2018, whales placed again from the sound (#2969): the posted numbers beside those from the tables of this folder.

    python3 experiments/adeon/hatteras-from-sound/check.py      under a minute, Python 3 with numpy, pandas and scipy, no download

It lays the tables out as the programs expect them, in a temporary folder, runs the programs of programs/ as they are,
compares the pair, match and common tables they make with those in tables/, and prints every posted number beside the new one."""
import concurrent.futures, hashlib, os, pathlib, re, shutil, subprocess, sys, tempfile

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ADEON = HERE.parent
TABLE, PINNED = ADEON / 'far-first-test.csv.gz', ADEON / 'far-first-sha256.csv'   # bearings of @abarsegov; the recordings of the page's score
WANT = '1c708bea62a94969985d1f5367979198bcade54f3ccb0f59bfb73266a1f4e875'
STEM = {'planned': 'out/first/h', 'stricter': 'out/second/s', 'rule-A': 'out/rule/A', 'rule-B': 'out/rule/B'}

if hashlib.sha256(TABLE.read_bytes()).hexdigest() != WANT:
    sys.exit(f'{TABLE.name} is not the version we used')

W = pathlib.Path(tempfile.mkdtemp(prefix='hatteras-'))
shutil.copytree(HERE / 'programs', W / 'work')
for d in ('data/list', 'out/first', 'out/second', 'out/rule'):
    (W / d).mkdir(parents=True)
# numba only makes loops fast that need the sound; without it the programs still load
(W / 'work/numba.py').write_text('def njit(*a, **k):\n    return a[0] if a and callable(a[0]) else (lambda f: f)\n')
S = pd.read_csv(HERE / 'sound.csv')
S['sha256'] = S.sha256.where(S.file.isin(set(pd.read_csv(PINNED).file)))   # score.py knows the page's 13 days by these
S.to_csv(W / 'data/list/hat-order.csv', index=False)
for k, s in STEM.items():
    shutil.copy(HERE / f'tables/{k}-tracks.csv.gz', W / f'{s}-tracks.csv.gz')
    if 'rule' not in k:
        shutil.copy(HERE / f'tables/{k}-array.json', W / f'{s}-array.json')
        shutil.copy(HERE / f'tables/{k}-noise.csv', W / f'{s}-noise.csv')

AFTER = r"""
import sys, json; sys.path.insert(0, 'work'); import numpy as np, pandas as pd, chain, score
s = sys.argv[1]; T = pd.read_csv(s + '-tracks.csv.gz'); T = T[T.station_day != score.DEV]; P = chain.pairs(T); part = sys.argv[2]
if part == 'turn':
    try: score.turned(T, P, json.load(open(s + '-array.json')))      # prints what the tracks give, then asks for the noise of the recordings
    except FileNotFoundError: score.noise(pd.read_csv(s + '-noise.csv'))
if part == 'twice': K = pd.read_csv(sys.argv[3]); Q = P.merge(K, on=['recording', 'a', 'b'], validate='1:1'); print('told', K.told.notna().sum(), 'of', len(Q), 'pairs'); score.line('without the told ones', Q[Q.told.isna()])
if part == 'strangers':
    q = score.strangers(T, P); print(f"strangers of other days: 95% below {q['top']:+.3f}, as high as ours {round(q['p'] * 2001) - 1} of 2000")
    x = pd.read_csv(sys.argv[3]).v; v = score.value(P); print(f'strangers put into the recording: 95% below {x.quantile(.95):+.3f}, as high as ours {(x >= v).sum()} of {len(x)}')
if part == 'rule':                                                      # by our program and by the critic's, whose intervals were posted
    import critic_score_own as so
    score.line('score.py', P, True); Q = so.mkpairs(T); so.line('critic', Q)
    src = open('work/critic_last.py').read(); exec(src[src.index('def factor'):src.index("H=pd.read_csv(D+")])
    G = so.daysum(Q); v = G.s.sum() / G.w.sum(); lo, hi = so.boot(G); f = np.median([factor(G.w.values, k) for k in range(5, 14)]); print(f'critic, widened: {v - f * (v - lo):+.3f} to {v + f * (hi - v):+.3f}')
if part == 'page':
    X = pd.read_csv(sys.argv[3]); X = X[(X.tilt == 0) & X.recording.str.startswith(('AMAR381', 'AMAR509'))].copy(); X['station_day'] = X.recording.map(chain.day_of); X = X[X.station_day.str[3:].ne('20180707')]
    F = set(pd.read_csv('data/list/hat-order.csv').recording); Q = chain.pairs(X[X.recording.isin(F)]); score.line('page, 20 degrees or more', Q[Q.apart.abs() >= 20])
"""
(W / 'work/check_after.py').write_text(AFTER)


def P(program, *a):
    return ['work/' + program, *map(str, a)]


RUN = {'main': P('score.py', STEM['planned'], 'main'), 'compare': P('compare.py', STEM['planned'], TABLE),
       'main, stricter': P('score.py', STEM['stricter'], 'main'), 'compare, stricter': P('compare.py', STEM['stricter'], TABLE),
       'rule A': P('check_after.py', STEM['rule-A'], 'rule'), 'rule B': P('check_after.py', STEM['rule-B'], 'rule'),
       'page': P('check_after.py', STEM['planned'], 'page', TABLE)}
for k in ('planned', 'stricter'):
    t = '' if k == 'planned' else ', stricter'
    RUN['turn' + t] = P('check_after.py', STEM[k], 'turn')
    RUN['twice' + t] = P('check_after.py', STEM[k], 'twice', HERE / f'tables/{k}-twice.csv')
    RUN['strangers' + t] = P('check_after.py', STEM[k], 'strangers', HERE / f'tables/{k}-strangers.csv')


def go(a):
    r = subprocess.run([sys.executable, *a], cwd=W, capture_output=True, text=True, env={**os.environ, 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'})
    return r.stdout if not r.returncode else sys.exit(f'{a} failed\n{r.stderr[-2000:]}')


with concurrent.futures.ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
    OUT = dict(zip(RUN, pool.map(go, RUN.values())))
OUT['more draws'] = go(P('stable.py'))   # reads the pair tables just made
if '--print' in sys.argv:
    for k, t in OUT.items():
        print(f'=== {k}\n{t}')

NUM = r'[-+]?\d+(?:\.\d+)?'
POSTED = [line.split(' | ') for line in (HERE / 'posted.txt').read_text().splitlines() if line and line[0] != '#']
good = 0
for run, start, words, numbers in POSTED:
    t = OUT[run]
    m = re.search(r'(?m)^ *' + re.escape(start), t) or re.search(re.escape(start), t)   # at the head of a line, else inside one
    found = [float(x) for x in re.findall(NUM, t[m.end():])] if m else []
    pairs = [(float(a), len(a.split('.')[1]) if '.' in a else 0, b) for a, b in zip(numbers.split(), found) if a != '.']
    ok = len(found) >= len(numbers.split()) and all(abs(a - b) <= .5 * 10 ** -d + 1e-9 + (.0005 if d == 2 else 0) for a, d, b in pairs)
    good += ok
    print(f"{'ok ' if ok else 'NOT'} {words}: posted {' '.join(x for x in numbers.split() if x != '.')} | here {' '.join(f'{b:g}' for _, _, b in pairs)}")

same = 0
for k in ('planned', 'stricter'):
    for n in ('pairs', 'match', 'common'):
        a, b = pd.read_csv(W / f'{STEM[k]}-{n}.csv'), pd.read_csv(HERE / f'tables/{k}-{n}.csv')
        try:
            pd.testing.assert_frame_equal(a, b, rtol=1e-6, atol=1e-6)
            same += 1
        except AssertionError as e:
            print(f'NOT tables/{k}-{n}.csv: {e}')
shutil.rmtree(W)
print(f'tables made again and equal: {same} of 6')
done = good == len(POSTED) and same == 6
print(f"{'ALL AGREE' if done else 'DIFFERENCES'}: {good} of {len(POSTED)} posted lines")
sys.exit(not done)
