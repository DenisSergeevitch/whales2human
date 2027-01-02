"""Replays the planned score: the forest, its loss intervals and the sinking control. Written after review.
uv run --no-project --with numpy --with pandas --with scipy --with scikit-learn python experiments/text-grid/forest.py DominicaCodas.csv S19A.csv [--one-view]
It runs grid.py, the program that was locked before the score, unchanged. Only the two loaders are replaced, so that they read public files:
the table of S01, the table of S19A and the sinking labels in experiments/dive-call-labels/calls.csv.
--one-view leaves out the second rows of calls that two tags recorded (tools/coda-pairs.csv), after types and calls were chosen as planned."""
import hashlib, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / 'tools')]
import coda_pairs, grid, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
S01, S19A = [a for a in sys.argv[1:] if a[0] != '-']; ONE = '--one-view' in sys.argv
for f, h in ((S01, '53dd44fb'), (S19A, '17b37605'), (H / 'grid.py', '96eb8d91')):
    assert hashlib.sha256(Path(f).read_bytes()).hexdigest().startswith(h), f'another version of {f}'
def gaps(d): return [r[:n - 1] * 1000 for r, n in zip(d[[f'ICI{i}' for i in range(1, 10)]].to_numpy(float), d.nClicks.astype(int))]
def types():
    d = pd.read_csv(S01, encoding='utf-8-sig'); d['line'] = np.arange(len(d)) + 2
    d = d[~d.CodaType.str.contains('NOISE') & d.nClicks.between(3, 10)].reset_index(drop=True)
    k = d.groupby('CodaType').Date.agg(['size', 'nunique']); k = k.index[(k['size'] >= 50) & (k['nunique'] >= 5)]
    ok = np.array([(g > 0).all() for g in gaps(d)]) & d.CodaType.isin(k).to_numpy()
    if ONE: ok &= ~d.line.isin(coda_pairs.second('DominicaCodas')).to_numpy()
    d = d[ok]; return gaps(d), d.CodaType.to_numpy(), pd.to_datetime(d.Date, dayfirst=True, format='mixed').dt.strftime('%Y-%m-%d').to_numpy()
def sinking():
    a = pd.read_csv(H.parent / 'dive-call-labels/calls.csv', low_memory=False, keep_default_na=False); a = a[(a.how == 'tag') & (a.clicks.astype(int) <= 10)]
    if ONE: a = a[~a.row.astype(int).isin(coda_pairs.second('S19A'))]
    x = pd.read_csv(S19A, encoding='utf-8-sig', low_memory=False).iloc[a.row.astype(int).to_numpy() - 2]
    return gaps(x), (a.label == 'diving').to_numpy(), a.file.map(grid.DATE).to_numpy()
grid.types, grid.sinking = types, sinking
names = ['exact', 'count only', 400., 31.25, 10, 5, 2, 'gaps 31.25', 'gaps 10']; o = grid.runs(names)
for w in ('type', 'sinking'):
    day = o[w, 'day']; print(f"{w}: {len(day)} rows, {len(set(day))} days{', one view of each call' if ONE else ''}")
    for n in names:
        a = grid.left_out(grid.measure(o, w, n), day); d = grid.left_out(lambda k: grid.measure(o, w, 'exact')(k) - grid.measure(o, w, n)(k), day)
        print('  %-11s %.3f (%.3f to %.3f) | loss %+.4f (%+.4f to %+.4f) | %s' % (n, *a[:3], *d[:3], grid.verdict(*d[:3])), flush=True)
y = o['type', 'y']; s = {n: pd.Series(o['type', n]).groupby(y).mean() for n in ('exact', 31.25)}; t = (s['exact'] - s[31.25]).sort_values(ascending=False).index[:5]
print('types that lose most on 31.25 ms:', ', '.join(f"{c} {s['exact'][c]:.1%} to {s[31.25][c]:.1%}" for c in t), '| 5R1', f"{s['exact']['5R1']:.1%} to {s[31.25]['5R1']:.1%}")
G, y, day = sinking(); L = np.array([g.sum() for g in G]); n = np.array([len(g) for g in G])
print('sinking, call length alone, shorter = sinking, no training: AUC %.3f, calls of five clicks only %.3f' % (roc_auc_score(y, -L), roc_auc_score(y[n == 4], -L[n == 4])))
