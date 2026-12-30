"""Loader for grow.py: the calls of 14 tags, one a day, from the S19A table. Put the table's path into the variable S19A.
Same rules as our own loader; that one also reads ocean recordings not used here."""
import os
import numpy as np, pandas as pd
DAY = {'sw061b': '2015-03-02', 'sw078a': '2015-03-19', 'sw085a': '2015-03-26', 'sw090b': '2015-03-31', 'sw091b': '2015-04-01', 'sw097a': '2015-04-07', 'sw100b': '2015-04-10',
       'sw103a': '2016-04-12', 'sw106a': '2014-04-16', 'sw114b': '2014-04-24', 'sw115b': '2016-04-24', 'sw119a': '2014-04-29', 'sw133b': '2016-05-12', 'sw134a': '2016-05-13'}
def dominica(tags):
    x = pd.read_csv(os.environ['S19A'], encoding='utf-8-sig', low_memory=False)
    I = x[[f'ICI{i}' for i in range(1, 41)]].fillna(0).to_numpy(float)
    x['g'] = [r[:int(n) - 1] if n > 1 else r[:0] for r, n in zip(I, x.nClicks.fillna(0))]
    x = x[x.Tag.isin(tags) & (x.nClicks >= 3) & np.array([len(g) > 1 and (g > .001).all() for g in x.g])].copy()
    x['s'] = x.TsTo.astype(float); x['dur'] = [g.sum() for g in x.g]; x['e'] = x.s + x.dur; x['who'] = x.Whale; x['type'] = x.guy_coda_type
    return x.sort_values(['Tag', 's'])[['Tag', 's', 'e', 'dur', 'who', 'type', 'nClicks', 'g', 'Focal']].drop_duplicates(['Tag', 's']).reset_index(drop=True)
