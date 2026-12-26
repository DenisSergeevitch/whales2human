#!/usr/bin/env python3
"""Two numbers added to the page on 25 December 2026, after the score and the review. Uses the reviewer's program.

  python3 -I corrections.py TABLES > results/corrections.txt

1. How many pieces with clicks hold only a few?   2. What if the two entries "Inf" in the sperm whale table are kept as they stand?"""
import importlib.util, os, sys, warnings
import numpy as np
s = importlib.util.spec_from_file_location('rc', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'review_check.py')); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
folder = sys.argv[1]; warnings.filterwarnings('ignore')
raw = {k: C.read(folder, C.FILES[k][0]) for k in ('sperm', 'pilot')}
for k, x in raw.items(): z = x[x > 0]; print(f'{k}: {len(z)} pieces with clicks, smallest count {z.min():.2f}, under 40 clicks {np.mean(z < 40):.3f}, under 50 clicks {np.mean(z < 50):.3f}')
pilot = np.nan_to_num(raw['pilot']); V = {x: C.bouts(pilot[i])[0] for i, x in enumerate(C.SITES)}
kept = raw['sperm'].copy()
for site, day, clock in (('WAT_OC', '2017-07-06', '12:00'), ('WAT_GS', '2018-06-28', '15:20')):
    j = C.SITES.index(site); k = int((np.datetime64(f'{day}T{clock}') - np.datetime64('2016-05-01T00:00')).astype(int)) // 5; assert np.isnan(kept[j, k]); kept[j, k] = np.inf
for name, x in (('taken as not recorded', raw['sperm']), ('kept', kept)):
    D = {q: dict(sperm=x[i], pilot=pilot[i], busy=pilot[i], dep=C.deployments(x[i], q)) for i, q in enumerate(C.SITES)}
    for what in ({}, dict(what='num')):
        R, _ = C.run(D, V, **what); R = R[(R[:, 0] == 1)]; R = R[np.isfinite(R[:, 3]) & np.isfinite(R[:, 4])]
        print(f'"Inf" {name}, {"number of clicks" if what else "pieces"}: visits {len(R)}, missing {C.missing(R):+.4f}')
