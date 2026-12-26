#!/usr/bin/env python3
"""Asked for by the review of T-2851, after the score. Needs numpy.

  python3 -I corrections.py HARP_ZIP PIECES_DIR

HARP_ZIP is R4.x267.180.0012.zip (S397G), PIECES_DIR the folder experiments/twilight/pieces of T-2802 at a74c7736f.
Each shallow place of T-2802 between 27 June and 19 October against each side alone, with ranges. The recorder of Mississippi Canyon (MC) stood
   over 980 m until 2013 and over 800 m, 15 km further north, from 2014 (Solsona-Berga and others 2022): the two places are kept apart.
Then the rule of the plan for one summer at a time at MC and GC, with the mornings weighed by minutes recorded, as in dawn.py, and all alike, as in check_review.py.
"""
import csv, os, re, sys, warnings, zipfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dawn as A

H, PC = sys.argv[1:3]; rng = np.random.default_rng(2851); warnings.simplefilter('ignore'); np.seterr(invalid='ignore', divide='ignore')


def line(name, z):
    b = A.blocks(z); d = rng.multinomial(len(b), np.full(len(b), 1 / len(b)), 10000) @ b; s = z.sum(0)
    f = lambda o, v: f'{o:+.3f} ({np.nanpercentile(v, 2.5):+.3f} to {np.nanpercentile(v, 97.5):+.3f})'
    print(f'  {name}, {len(z)} mornings: both sides {f(A.change(s), A.change(d))} | before alone {f(A.side(s, 2), A.side(d, 2))} | after alone {f(A.side(s, 4), A.side(d, 4))}', flush=True)


print('Between 27 June and 19 October. Change against both sides, against the hours before alone, against the hours after alone')
B0 = np.datetime64('2010-01-01', 's').astype('int64'); NB = 8 * 366 * 288; rx = re.compile(r'<Detection>\s*<Start>([^<]+)Z</Start>\s*<Count>([^<]*)</Count>(.*?)</Detection>', re.S); zf = zipfile.ZipFile(H); one = []
for site, parts in (('MC', (('MC over 980 m', 28.85, -88.47, (2010, 2011, 2012, 2013)), ('MC over 800 m', 28.98, -88.47, (2014, 2015, 2016)), ('MC over 800 m, 2015', 28.98, -88.47, (2015,)))),
                    ('GC', (('GC 1,100 m', 27.56, -91.17, tuple(range(2010, 2017))), ('GC 1,100 m, 2015', 27.56, -91.17, (2015,))))):
    c = np.full(NB, np.nan)
    for n in zf.namelist():
        if re.match(site + r'_Sperm_', os.path.basename(n)):
            for a, x, b in rx.findall(zf.read(n).decode('utf8', 'replace')):
                if float(re.search(r'<Bin_Effort_sec>([^<]*)<', b).group(1)) >= 240 and x: c[(int(np.datetime64(a[:19], 's').astype('int64')) - B0) // 300] = float(x)
    for name, la, lo, years in parts:
        out = []; used = []; keep = len(years) > 1
        for y in years:
            A.PLACES['x'] = ('', f'{y}-06-27', 115, la, lo, ()); up = A.sun('x')[0]; o = int(np.datetime64(f'{y}-06-27', 's').astype('int64') - B0) // 300; s = np.repeat(c[o:o + 115 * 288], 5)
            q = A.six({a: A.cut(s, up, *b) for a, b in A.WIN.items()}, 1); q = q[(q[:, 1::2] > 0).all(1)]
            if len(q) >= 40: out.append(q); used.append(str(y)); one += [(f'{site} {y}', q)] if keep else []
        line(name + (' (' + ' '.join(used) + ')' if len(years) > 1 else ''), np.concatenate(out))
for name, fs in (('S3 712 m, 2018', ['dep01_s3']), ('S6 685 m, 2018 and 2019, sides 3 hours away', ['dep01_s6', 'dep03_s6'])):
    D = {}
    for f in fs:
        for r in csv.DictReader(open(f'{PC}/{f}.csv')):
            if '06-27' <= r['date'][5:] <= '10-19': o = float(r['offset_h']); j = 2 if o < -1 else 4 if o > 0 else 0; v = D.setdefault((f, r['date']), np.zeros(6)); v[j] += float(r['sperm']) >= 3; v[j + 1] += 1
    q = np.array([D[k] for k in sorted(D)]); line(name, q[(q[:, 1::2] > 0).all(1)])

print('One summer at a time by the rule of the plan, W alone against it: change and word')
def word(z, g):
    r = A.judge(z, z, z, g); return r['W'], 'drop' if r['p'] < .025 and r['p_before'] < .10 and r['p_after'] < .10 else r['word']
W = {k: [] for k in ('by minutes', 'all alike')}
for name, z in one:
    e = z.copy(); e[:, ::2] /= e[:, 1::2]; e[:, 1::2] = 1; r = [word(v, np.random.default_rng(7)) for v in (z, e)]
    for k, v in zip(W, r): W[k].append(v)
    print(f'  {name}, {len(z)} mornings, {(z[:, 1::2].sum(1) < 132).sum()} with holes:', ' | '.join(f'{k} {v[0]:+.3f} {v[1]}' for k, v in zip(W, r)))
for k, v in W.items(): print(f'  {k}:', {w: [x[1] for x in v].count(w) for w in sorted({x[1] for x in v})}, f'of {len(v)}, from {min(x[0] for x in v):+.3f} to {max(x[0] for x in v):+.3f}')
