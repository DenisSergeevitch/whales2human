#!/usr/bin/env python3
"""Checks chosen after the score. Needs numpy and ships.py next to it.

  python3 -I after.py HARP_ZIP LADC_ZIP PASSES_CSV... [parts=1,2,...]     all parts if none are named
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, ships as S


def pick(D, f): return {s: dict(q, mids=np.array([k for k, r in zip(q['mids'], q['ships']) if f(r)], int)) for s, q in D.items()}


def around(D, recs, lo, hi, step, rng=None):
    """clicks per bin at a lag from the closest approach, over the same lag at comparison times: same recording and hour, 2 to 30 days off, no ship within 2 h, no state asked for"""
    o = []; W = {}
    for s in recs:
        c = D[s]['c']; free = S.near(D[s]['all'], len(c), S.ALONE) == 0; off = np.concatenate([j * 288 + np.arange(-12, 13, 4) for j in range(-30, 31) if abs(j) >= 2])
        for r in D[s]['mids']:
            i = r + off; i = i[(i > 40) & (i < len(c) - 40)]; i = i[free[i]]
            if len(i) < 20 or r < 40 or r > len(c) - 40: continue
            W.setdefault((S.K0 + r) // 2016, []).append([(np.nanmean(c[r + a:r + a + step]) if np.mean(~np.isnan(c[r + a:r + a + step])) > .5 else np.nan, np.nanmean([c[i + a + b] for b in range(step)])) for a in range(lo, hi, step)])
    G = [np.array(v) for v in W.values()]
    def ratio(P):
        x = np.concatenate(P); ok = ~np.isnan(x[:, :, 0]) & ~np.isnan(x[:, :, 1]); return np.where(ok, x[:, :, 0], 0).sum(0) / np.where(ok, x[:, :, 1], 0).sum(0)
    b = np.array([ratio([G[k] for k in rng.integers(0, len(G), len(G))]) for _ in range(1000)]); return ratio(G), np.percentile(b, [2.5, 97.5], 0), sum(map(len, G))


TRACK, HOLE = (lambda r: r['from'] == 'track'), (lambda r: r['from'] == 'bridge')


def cutouts(D):
    """the cut-out check of ships.py count at Mississippi Canyon, for ships with a full track and ships over a hole apart"""
    for s in ('MC-2015', 'MC-2016'):
        q = D[s]; gap = np.isnan(q['c']); e = np.flatnonzero(np.diff(np.r_[0, gap.astype(int), 0])); w = np.array([(a + b) / 2 for a, b in zip(e[::2], e[1::2]) if b - a <= 18])
        for hi in (2, 4):
            for lab, f in (('full track', TRACK), ('over a hole', HOLE)):
                k = np.array([x for x, r in zip(q['mids'], q['ships']) if hi - 2 <= float(r['km']) < hi and f(r) and gap[x - 144:x + 144].mean() < .5])
                o = lambda j: np.array([w[np.argmin(abs(w - x - .5 - j * 288))] - x - .5 - j * 288 for x in k]) * 5; a = o(0); hit = abs(a) <= 20; far = [np.mean((abs(o(j)) > 20) & (abs(o(j)) <= 90)) for j in (-3, -2, 2, 3)]; near = [np.mean(abs(o(j)) <= 20) for j in (-3, -2, 2, 3)]
                if not hit.any(): print(f'   {s}, {hi - 2} to {hi} km, {lab}: ships {len(k)}, no cut-out within 20 min'); continue
                print(f'   {s}, {hi - 2} to {hi} km, {lab}: ships {len(k)}, cut-out within 20 min {hit.sum()} = {hit.mean():.2f} (2 and 3 days off {np.mean(near):.2f}), the nearest one 20 to 90 min away {np.mean(~hit & (abs(a) <= 90)):.2f} (days off {np.mean(far):.2f}); '
                      f'matched ones: middle {np.median(a[hit]):+.0f} min, middle half {np.percentile(a[hit], 25):+.0f} to {np.percentile(a[hit], 75):+.0f}, 10 to 90% {np.percentile(a[hit], 10):+.0f} to {np.percentile(a[hit], 90):+.0f}')


def main():
    part = next((a[6:].split(',') for a in sys.argv if a.startswith('parts=')), [str(i) for i in range(1, 14)]); sys.argv = [a for a in sys.argv if not a.startswith('parts=')]
    np.seterr(all='ignore'); import warnings; warnings.simplefilter('ignore')
    D = S.load(sys.argv[1:]); L = ('N-2015', 'S-2015', 'W-2015', 'S-2016'); rng = np.random.default_rng(3)
    if '1' in part:
        print('1. The two planned lines that the program did not reach (no fishing vessel among the passages)')
        print('   fishing vessels among lone passages:', {s: len(q['fish']) for s, q in D.items()})
        S.show('   ships of 100 m or longer', S.table(pick(D, lambda r: float(r['length']) >= 100))[0]); S.show('   passages within 3 km', S.table(pick(D, lambda r: float(r['km']) <= 3))[0])
    if '2' in part:
        print('2. Clicks around the closest approach against other days at the same hour, no state asked for: ratio (95% range)')
        for lab, recs, f in (('N, S and W, ships within 3 km', L, lambda r: float(r['km']) <= 3), ('N, S and W, ships at 3 to 6 km', L, lambda r: float(r['km']) > 3), ('N, S and W, 100 m or longer within 6 km', L, lambda r: float(r['length']) >= 100), ('MC, within 6 km', ('MC-2015', 'MC-2016'), lambda r: True)):
            for step, lo, hi in ((3, -12, 12), (12, -36, 36)):
                m, (a, b), n = around(pick(D, f), recs, lo, hi, step, rng); print(f'   {lab}, {n} passages:', '; '.join(f'{(lo + j * step) * 5:+d} to {(lo + j * step + step) * 5:+d} min {m[j]:.2f} ({a[j]:.2f} to {b[j]:.2f})' for j in range(len(m))))
    if '3' in part:
        print('3. As in 2001: clicks in the 35 min after against the 35 min before the closest approach, same passages; and 17.5 min nearest before against 35 to 17.5 before (bins of 5 min, so 15 min pieces)')
        for lab, recs in (('N, S and W', L), ('W alone, their place', ('W-2015',)), ('MC', ('MC-2015', 'MC-2016'))):
            for what, x, y in (('after / before, 35 min', (0, 7), (-7, 0)), ('0 to 15 before / 15 to 30 before', (-3, 0), (-6, -3)), ('45 to 105 after / before', (9, 21), (-21, -9))):
                v = {}
                for s in recs:
                    c = D[s]['c']
                    for r in D[s]['mids']:
                        p, q = np.nanmean(c[r + x[0]:r + x[1]]), np.nanmean(c[r + y[0]:r + y[1]])
                        if not np.isnan(p + q): v.setdefault((S.K0 + r) // 2016, []).append((p, q))
                g = np.array([np.sum(z, 0) for z in v.values()]); w = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), 4000) @ g; t = g.sum(0); n = sum(map(len, v.values()))
                print(f'   {lab}, {what}: {t[0] / t[1]:.2f} ({np.percentile(w[:, 0] / w[:, 1], 2.5):.2f} to {np.percentile(w[:, 0] / w[:, 1], 97.5):.2f}), {n} passages')
    if '4' in part:
        print('4. Clicks taken away after the real passages: what would the rule have said?')
        for size in (.12, .15, .20, .23, .32):
            c = []; m = []
            for _ in range(100):
                E = {s: dict(q, c=q['c'].copy(), cut=S.View(q['c']).cut) for s, q in D.items()}
                for q in E.values():
                    for k in q['mids']: i = np.arange(k, min(k + S.B, len(q['c']))); q['c'][i] = np.where(np.isnan(q['c'][i]), np.nan, rng.binomial(np.nan_to_num(q['c'][i]).astype(int), 1 - size))
                v = S.verdict(S.table(E)[0], rng, 1000); c.append(v[0]); m.append(v[1])
            print(f'   {size:.0%} gone: yes {c.count("yes") / 100:.2f}, no {c.count("no") / 100:.2f}, undecided {c.count("undecided") / 100:.2f}, measured {np.mean(m):+.3f}')
    if '5' in part:
        print('5. Other settings of the planned line')
        keep = (S.KM, S.ALONE, S.DAYS, S.SHIFT)
        S.DAYS = 14; S.show('   comparison days up to 14 days off', S.table(D)[0]); S.DAYS = keep[2]
        S.SHIFT = 4; S.show('   same hour within 20 min', S.table(D)[0]); S.SHIFT = keep[3]
        S.show('   ships of 50 m or longer', S.table(pick(D, lambda r: float(r['length']) >= 50))[0]); S.show('   10 knots or more', S.table(pick(D, lambda r: float(r['knots']) >= 10))[0])
        S.show('   closest approach seen, not bridged', S.table(pick(D, lambda r: r['from'] == 'track'))[0]); S.show('   N, S and W only', S.table(D, only=L)[0]); S.show('   MC only', S.table(D, only=('MC-2015', 'MC-2016'))[0])
        Q = {s: dict(q, c=np.where(np.isnan(q['c']), np.nan, np.sqrt(q['c']))) for s, q in D.items()}; S.show('   square root of clicks', S.table(Q)[0])
    if '6' in part:
        print('6. Cut-out times at Mississippi Canyon, full tracks and holes apart'); cutouts(D)
    if '7' in part:
        print('7. The planned line for full tracks and for ships over a hole apart, and with the window moved')
        for lab, f in (('all passages, as planned', lambda r: True), ('full tracks alone', TRACK), ('over a hole alone', HOLE)):
            R = S.table(pick(D, f))[0]; S.show('   ' + lab, R); print('      by recording:', ', '.join(f'{s} {(q[:, 2] == 1).sum()} passages {S.loss(q, 1):+.3f}' for i, s in enumerate(S.REC) for q in [R[R[:, 0] == i]]))
        for lab, f in (('full tracks', TRACK), ('over a hole', HOLE)): S.show(f'   {lab}, 15 to 105 min after', S.table(pick(D, f), x=3)[0])
        print('   N, S and W within 3 km, clicks around the closest approach over other days at the same hour (does the clock agree, and is the time good over a hole?)')
        for lab, f in (('full tracks', TRACK), ('over a hole', HOLE)):
            m, (a, b), n = around(pick(D, lambda r: f(r) and float(r['km']) <= 3), L, -36, 36, 6, rng); print(f'   {lab}, {n} passages:', '; '.join(f'{(-36 + j * 6) * 5:+d} {m[j]:.2f} ({a[j]:.2f} to {b[j]:.2f})' for j in range(len(m))))
    if '8' in part:
        print('8. Do ships add false clicks? Passages with no click from 105 to 45 min before, against comparison times that began the same way')
        for lab, recs in (('N, S and W', L), ('MC', ('MC-2015', 'MC-2016'))):
            q = S.table(D, only=recs)[0]; use = q[q[:, 2] == 1, 4].mean(); print(f'   {lab}: clicks per 5 min expected after a planned passage {use:.1f}')
            for x, y in ((-9, -3), (-3, 3), (3, 9), (9, 21)):
                O = {w: [] for w in ('bins', 'clicks')}; E = {w: [] for w in O}; W = []
                for s in recs:
                    v = S.View(D[s]['c']); r0 = np.arange(v.L); st = v.state(r0, 1); free = S.near(D[s]['all'], v.L, S.ALONE) == 0; off = np.concatenate([j * 288 + np.arange(-12, 13, 2) for j in range(-30, 31) if abs(j) >= 2])
                    out = {w: v.win(r0 + x, 1, 0, y - x, w) for w in O}
                    for r in D[s]['mids']:
                        i = r + off; i = i[(i > 40) & (i < v.L - 40)]; i = i[free[i] & (st[i] == 0) & ~np.isnan(out['bins'][i])]
                        if st[r] == 0 and not np.isnan(out['bins'][r]) and len(np.unique((i - r + 144) // 288)) >= 5:
                            W.append((S.K0 + r) // 2016)
                            for w in O: O[w].append(out[w][r]); E[w].append(out[w][i].mean())
                W = np.array(W); line = f'   {lab}, {x * 5:+d} to {y * 5:+d} min, {len(W)} passages:'
                for w, u, t in (('bins', 1, 'share of bins with a click'), ('clicks', use, 'clicks per bin')):
                    o, e = np.array(O[w]), np.array(E[w]); g = np.array([[(o - e)[W == k].sum(), (W == k).sum()] for k in np.unique(W)]); b = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), 4000) @ g; lo, hi = np.percentile(b[:, 0] / b[:, 1] / u, [2.5, 97.5])
                    line += f' {t} {o.mean():.2f} against {e.mean():.2f}, ' + (f'difference {(o - e).mean():+.2f} ({lo:+.2f} to {hi:+.2f});' if u == 1 else f'difference {(o - e).mean() / u:+.2f} ({lo:+.2f} to {hi:+.2f}) of the clicks expected')
                print(line)
    if '9' in part:
        print('9. The clock of the second table: the same share of bins with a click within 15 min of the ship, after an hour without clicks, if the click times were wrong by up to 12 h, steps of 30 min')
        for recs in (L,) + tuple((s,) for s in L):
            z = []
            for h in range(-144, 145, 6):
                o = []
                for s in recs: v = S.View(D[s]['c']); k = D[s]['mids'] + h; k = k[(k > 60) & (k < v.L - 60)]; a, b = v.win(k, -1, S.A, S.B, 'bins'), v.win(k - 3, 1, 0, 6, 'bins'); o += list(b[(a == 0) & ~np.isnan(b)])
                z.append((np.mean(o) if o else np.nan, h / 12, len(o)))
            v0 = next(x for x in z if x[1] == 0); t = sorted((x for x in z if x[1] != 0 and x[2]), reverse=True)
            print(f'   {" ".join(recs)}: as given {v0[0]:.2f} ({v0[2]} passages), the highest of 48 wrong clocks {t[0][0]:.2f} at {t[0][1]:+.1f} h ({t[0][2]}), middle one {np.median([x[0] for x in t]):.2f}')
        for lab, f in (('full tracks', TRACK), ('over a hole', HOLE)):
            o = []; Q = pick(D, f)
            for s in L: v = S.View(D[s]['c']); k = Q[s]['mids']; a, b = v.win(k, -1, S.A, S.B, 'bins'), v.win(k - 3, 1, 0, 6, 'bins'); o += list(b[(a == 0) & ~np.isnan(b)])
            print(f'   the clock as given, {lab}: {np.mean(o):.2f} ({len(o)} passages)')
    if '10' in part:
        print('10. The planned line by how much was heard before: a few false clicks matter least where there were many true ones')
        for lab, recs in (('all', None), ('N, S and W', L), ('MC', ('MC-2015', 'MC-2016'))):
            R = S.table(D, only=recs)[0]; c = np.zeros(len(R), int)
            for i, s in enumerate(S.REC):
                v = S.View(D[s]['c'])
                for d in (1, -1): m = (R[:, 0] == i) & (R[:, 2] == d); c[m] = v.state(R[m, 5].astype(int), int(d)) // 3
            for k, n in ((1, 'lowest third'), (2, 'middle third'), (3, 'highest third')): q = R[c == k]; print(f'   expected {q[q[:, 2] == 1, 4].mean():5.1f} clicks per bin', end=' '); S.show(f'{lab}, {n}', q)
    if '11' in part:
        print('11. Clicks taken away and false clicks put in, 0 to 105 min after the real passages at N, S and W: what would the rule have said?')
        for size, add in ((0, 0), (.23, 0), (.23, 1), (.23, 2), (.23, 4), (.32, 2), (.32, 4)):
            c = []; m = []
            for _ in range(100):
                E = {s: dict(q, c=q['c'].copy(), cut=S.View(q['c']).cut) for s, q in D.items()}
                for s, q in E.items():
                    for k in q['mids']: i = np.arange(k, min(k + S.B, len(q['c']))); q['c'][i] = np.where(np.isnan(q['c'][i]), np.nan, rng.binomial(np.nan_to_num(q['c'][i]).astype(int), 1 - size) + (rng.poisson(add, len(i)) if s in L else 0))
                v = S.verdict(S.table(E)[0], rng, 1000); c.append(v[0]); m.append(v[1])
            print(f'   {size:.0%} gone, {add} false clicks per 5 min added: yes {c.count("yes") / 100:.2f}, no {c.count("no") / 100:.2f}, undecided {c.count("undecided") / 100:.2f}, measured {np.mean(m):+.3f}')
    if '12' in part:                                                       # parts 12 and 13 were added after the independent review
        print('12. Power with the real passages: their weeks drawn again, clicks after the ship cut by a fixed share, 400 sets a row')
        R = S.table(D)[0]; W = np.unique(R[:, 1]); G = [R[R[:, 1] == w] for w in W]; seen = 1 - S.loss(R, 1)
        for lab, k0 in (('cut from the counts as they are', 1), ('the 0.8% seen put back first', 1 / seen)):
            for size in (0, .12, .15, .20, .23, .32):
                c = []; n = []
                for _ in range(400):
                    Q = []
                    for j, w in enumerate(rng.integers(0, len(W), len(W))): q = G[w].copy(); q[:, 1] = j; Q.append(q)
                    Q = np.concatenate(Q); Q[Q[:, 2] == 1, 3] *= (1 - size) * k0; c.append(S.verdict(Q, rng, 1000)[0]); n.append((Q[:, 2] == 1).sum())
                print(f'   {lab}, {size:.0%} gone: yes {c.count("yes") / 400:.2f}, no {c.count("no") / 400:.2f}, undecided {c.count("undecided") / 400:.2f}, passages {np.mean(n):.0f}')
    if '13' in part:
        print('13. As part 3, 35 min after / 35 min before, ships of 100 m or longer')
        for lab, recs in (('N, S and W', L), ('W alone, their place', ('W-2015',))):
            v = {}; Q = pick(D, lambda r: float(r['length']) >= 100)
            for s in recs:
                c = D[s]['c']
                for r in Q[s]['mids']:
                    p, q = np.nanmean(c[r:r + 7]), np.nanmean(c[r - 7:r])
                    if not np.isnan(p + q): v.setdefault((S.K0 + r) // 2016, []).append((p, q))
            g = np.array([np.sum(z, 0) for z in v.values()]); w = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), 4000) @ g; t = g.sum(0)
            print(f'   {lab}: {t[0] / t[1]:.2f} ({np.percentile(w[:, 0] / w[:, 1], 2.5):.2f} to {np.percentile(w[:, 0] / w[:, 1], 97.5):.2f}), {sum(map(len, v.values()))} passages')

if __name__ == '__main__': main()
