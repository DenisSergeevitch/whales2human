#!/usr/bin/env python3
"""Reviewer's trial, chosen after the score: are the four rules blind because whales stay away for DAYS, or because the source keeps coming back while they are away?
One burst of an hour at a time, at least GAP days apart, instead of 11 bursts in eight days. Then silence for 148 h or for 6 h after a part of the bursts.
Uses the author's quiet.py only to run the four committed rules. Needs numpy.   python3 -I review_trial.py HEARD.csv LEVELS RULES"""
import importlib.util, os, sys
import numpy as np

spec = importlib.util.spec_from_file_location('quiet', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'quiet.py')); Q = importlib.util.module_from_spec(spec); spec.loader.exec_module(Q)
c = Q.whales(sys.argv[1]); real, _ = Q.sonar(sys.argv[2]); M = Q.rules(sys.argv[3]); rng = np.random.default_rng(11); SETS = 40
w = np.nan_to_num(c).reshape(Q.ND, 288) > 0; rec = (~np.isnan(c)).reshape(Q.ND, 288).mean(1) > .9
clear = np.array([abs(d - Q.EX0 - 4) > 20 for d in range(Q.ND)])
usual = np.array([w[max(d - 30, 0):d + 31][clear[max(d - 30, 0):d + 31]].mean() if clear[max(d - 30, 0):d + 31].any() else 0 for d in range(Q.ND)])
ok = [d for d in range(4, Q.ND - 12) if clear[d] and usual[d] >= .2 and rec[d - 3:d + 8].all()]
print(f'days that can take a burst (usual share .20 or more, more than 20 days from the exercise): {len(ok)}; {SETS} sets a row')
for gap in (9, 20):
    sets = []
    for _ in range(SETS):
        p = []
        for d in rng.permutation(ok):
            if all(abs(d - e) >= gap for e in p): p.append(int(d))
        sets.append([d * 288 + 12 * int(rng.integers(0, 24)) for d in sorted(p)])
    print(f'bursts at least {gap} days apart, {np.mean([len(p) for p in sets]):.1f} a set')
    for hours, part in ((0, 0), (6, .5), (6, .75), (6, 1), (148, .5), (148, .75), (148, 1)):
        V = []
        for p in sets:
            s = np.zeros(Q.N, bool); lev = np.full(Q.N, -np.inf); z = c.copy()
            for a in p:
                s[a:a + 12] = True; lev[a:a + 12] = 0
                if rng.random() < part: z[a:a + 12 + hours * 12] *= 0
            V.append(Q.everything(M, z, s, lev, s | real, Q.gale_spread(M, c, s), np.zeros(1), rng))
        print(f'  silent for {hours:3d} h after {part:4.0%}: ' + '; '.join(f'{k} loss {np.mean([v[i][0] in Q.LOSS for v in V]):.2f} (scored {np.mean([v[i][1] for v in V]):.0f}, missing {np.nanmedian([v[i][3] for v in V]):+.2f})' for i, k in enumerate(Q.NAMES[:4])), flush=True)
