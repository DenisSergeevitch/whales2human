#!/usr/bin/env python3
"""After the review: the position effect of the 2025 recipe, rebuilt. python3 -I position.py ARRANZ.xlsx
Needs openpyxl, pandas, statsmodels.

Model of the 2025 program: scale(log gap) ~ scale(log length) + scale(position) + (1 | piece), maximum likelihood,
position = (k - 1) / (length - 1) inside the piece. Its intervals are the estimate +/- 1.96 standard errors.
"""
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
    f = f.assign(y=np.log(f.gap), x=np.log(f.n), p=f.groupby('piece').cumcount() / (f.n - 1))
    for c in 'yxp':
        f[c] = (f[c] - f[c].mean()) / f[c].std()
    r = smf.mixedlm('y ~ x + p', f, groups=f.piece).fit(reml=False)
    print(name + ':', ', '.join('%s %.3f (%.3f to %.3f)' % (w, r.params[c], r.params[c] - 1.96 * r.bse[c], r.params[c] + 1.96 * r.bse[c])
                                for w, c in (('length', 'x'), ('position', 'p'))), '| gaps %d, pieces %d' % (len(f), f.piece.nunique()))
print('share of the 610,219 elements and intervals of the 2025 study: %.1f%%' % (100 * 117641 / 610219))
