import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import rdata

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')
source = rdata.read_rda(path)
m = source['mtab']
m['ok'] = source['fitBool_baseline']
cases = pd.read_csv(sys.argv[2])
partners = dict(zip('241a 241b 244a 245a 255b 255c 259a 259b'.split(),
                    '241b 241a 245a 244a 255c 255b 259b 259a'.split()))
gains = []
for key, group in cases.groupby('pair'):
    correct = []
    for a in (key, partners[key]):
        donor = m[m.ind == 'sw19_' + a]
        recipient = m[m.ind == 'sw19_' + partners[a]]
        ends = dict(zip(donor.datetime, donor.index))
        for j in recipient.index:
            t = m.at[j, 'datetime']
            end = max((u for u in ends if u <= t), default=t-60)
            if t-end >= 60:
                continue
            i = ends[end]
            past = [*range(i-5, i), *range(j-5, j)]
            span = [*range(i-5, i+1), *range(j-5, j+4)]
            if i-5 < donor.index.min() or j-5 < recipient.index.min() or j+3 > recipient.index.max():
                continue
            if not m.ok.loc[span].all() or m.depth_first.loc[span].isna().any():
                continue
            if m.fluken.loc[past+[j, j+1, j+2]].isna().any() or not m.BUZZ_pres.loc[past].isin([0, 1]).all():
                continue
            s = list(m.fluken.loc[j:j+2])
            d = [abs(m.depth_first[k+1]-m.depth_first[k]) for k in range(j, j+3)]
            first = d.index(max(d))
            hit = 2-s[::-1].index(max(s)) < first
            correct.append((i-1, j, m.BUZZ_pres[i-1], hit, s.index(max(s)) < first))
        print(a, sorted({datetime.fromtimestamp(m.datetime[j], timezone.utc).date().isoformat() for i, j, *_ in correct}))
    assert correct == list(group[['cue_row', 'start_row', 'cue', 'strict', 'early']].itertuples(index=False, name=None))
    delta = group.adjusted - group.base
    assert (abs(delta-.05*group.cue) < 1e-12).all()
    gain = (delta*(2*group.strict-group.base-group.adjusted)).mean()
    gains.append(gain)
    print(key, len(correct), group.strict.sum(), group.miss.sum(), gain)
print('omit', [(sum(gains)-v)/3 for v in gains])
