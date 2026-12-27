#!/usr/bin/env python3
"""Second count, no code shared with score.py. python3 -I check.py ARRANZ.xlsx   Needs openpyxl, pandas, statsmodels."""
import sys
import numpy as np, pandas as pd, statsmodels.formula.api as smf
d = pd.read_excel(sys.argv[1], sheet_name=1, header=0)
d.columns = ['tag', 'gap']
d = d.dropna().reset_index(drop=True)
for name, q in (('all 12 tags', d), ('without tag 14', d[d.tag != 14].reset_index(drop=True))):
    fast = q.gap < .016
    f = q[fast].assign(piece=(~fast).cumsum()[fast])
    f['n'] = f.groupby('piece').gap.transform('size')
    f.loc[f.gap == 0, 'gap'] = f.gap[f.gap > 0].mean()
    f = f[f.n > 1]
    y, x = np.log(f.gap), np.log(f.n)
    f = f.assign(y=(y - y.mean()) / y.std(), x=(x - x.mean()) / x.std())
    r = smf.mixedlm('y ~ x', f, groups=f.piece).fit(reml=False)
    print(name, 'slope %.3f, se %.4f, gaps %d, pieces %d' % (r.params['x'], r.bse['x'], len(f), f.piece.nunique()))
S = []
for t, q in d[d.tag != 14].groupby('tag'):
    g, rows, i = q.gap.tolist(), [], 3
    while i < len(g):
        if g[i] < .016 and min(g[i - 3:i]) >= .016:
            j = i
            while j < len(g) and g[j] < .016:
                j += 1
            if j - i >= 20 and min(g[i:j]) > 0:
                rows.append((np.log(j - i), np.log(g[i:j]).mean(), np.log(g[i:i + 10]).mean()))
            i = j
        else:
            i += 1
    if len(rows) >= 15:
        r = np.array(rows)
        S.append((np.polyfit(r[:, 0], r[:, 1], 1)[0], np.polyfit(r[:, 0], r[:, 2], 1)[0]))
        print('tag', t, len(rows), 'whole %+.3f first ten %+.3f' % S[-1])
print('mean whole %+.3f, first ten %+.3f' % tuple(np.mean(S, 0)))
