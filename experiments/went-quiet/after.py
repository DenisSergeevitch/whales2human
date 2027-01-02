#!/usr/bin/env python3
"""Checks chosen after the score. Needs numpy.   python3 -I after.py TABLE LEVELS RULES"""
import importlib.util, os, sys
import numpy as np

spec = importlib.util.spec_from_file_location('quiet', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'quiet.py')); Q = importlib.util.module_from_spec(spec); spec.loader.exec_module(Q)
c = Q.whales(sys.argv[1]); s, lev = Q.sonar(sys.argv[2]); M = Q.rules(sys.argv[3]); mv, block, zero = Q.moved, Q.block, lambda x, a, b: x.__setitem__(slice(a, b), x[a:b] * 0)
at = lambda b: str(np.datetime64((Q.K0 + b) * 300, 's'))[:16]; D = Q.places(c, s, s); X = [block(c, mv(s, d), s | mv(s, d)) for d in D]; G = [d for d, x in zip(D, X) if x[2] >= Q.RICH]; null = np.array([x[0] for x in X if x[2] >= Q.RICH])

print('1. How long was nobody heard? Longest runs of recordings without a whale, hours')
p = c[::4]; r = sorted(((b - a) / 3, a) for a, b in Q.runs(np.nan_to_num(p, nan=1) == 0)); rich = np.convolve(np.nan_to_num(p) > 0, np.ones(72 * 61) / (72 * 61), 'same')
for h, a in r[-8:][::-1]: print(f'  {h:.0f} h from {at(4 * a)}, share of recordings with a whale in the 61 days around it {rich[a]:.2f}')
print('  longest where that share is .15 or more:', ', '.join(f'{h:.0f} h from {at(4 * a)}' for h, a in [z for z in r if rich[z[1]] >= .15][-6:][::-1]))

print('2. Around the first sonar: recordings with a whale, by 6 hours'); i0 = np.flatnonzero(s)[0]; i1 = np.flatnonzero(s)[-1] + 1
print('  before', [int((c[i0 - 72 * k:i0 - 72 * (k - 1)][::4] > 0).sum()) for k in range(8, 0, -1)], 'after', [int((c[i0 + 72 * k:i0 + 72 * (k + 1)][::4] > 0).sum()) for k in range(8)], 'of 18')

print('3. The block rule told otherwise (missing; share of moved dates with as large a loss)')
def variant(name, **k):
    old = {a: getattr(Q, a) for a in k}
    for a, v in k.items(): setattr(Q, a, v)
    x = block(c, s, s); n = np.array([block(c, mv(s, d), s | mv(s, d))[0] for d in G]); print(f'  {name}: {x[0]:+.3f}; {np.nanmean(n >= x[0]):.3f}')
    for a, v in old.items(): setattr(Q, a, v)
variant('as planned'); variant('usual days within 15 days', REACH=15); variant('within 60 days', REACH=60); variant('usual days from 5 days off', EDGE=5)
q = np.zeros(Q.N, bool); q[i0] = q[i1 - 1] = True; old = Q.JOIN; Q.JOIN = 10 ** 6; x = block(c, q, s); Q.JOIN = old; print(f'  pieces with sonar counted too: {x[0]:+.3f}')
for d in range(8): z = c.copy(); a = (Q.EX0 + d) * 288; z[a:a + 288] = np.nan; print(f'  without {13 + d} September: {block(z, s, s)[0]:+.3f}', end=';')
print()

print('4. How small a loss does the block rule see with one exercise? Share of rich dates on which it prints a loss'); rng = np.random.default_rng(3)
for lost in (.25, .5, .6, .7, .8, .9):
    v = []
    for d in G:
        q = mv(s, d); a, b = np.flatnonzero(q)[[0, -1]]; z = c.copy()
        for k in range(a, b + 1, 4):
            if rng.random() < lost: zero(z, k, k + 4)
        v.append(Q.block_word(block(z, q, q | s), null) == 'loss')
    print(f'  {lost:.0%} of the recordings, at random: {np.mean(v):.2f}')
for days in (1, 2, 4, 6):
    v = []
    for d in G: q = mv(s, d); a, b = np.flatnonzero(q)[[0, -1]]; z = c.copy(); k = a + int(rng.integers(0, b - a - days * 288)); zero(z, k, k + days * 288); v.append(Q.block_word(block(z, q, q | s), null) == 'loss')
    print(f'  silence of {days} days within the eight: {np.mean(v):.2f}')

print('5. The kind of loss the four rules were made for: a part of the bouts is followed by silence, to 6 h after the bout'); n = 60
for k in (1, 8):
    sets = [[d] for d in G]
    if k > 1:
        sets = []
        while len(sets) < n:
            p = []
            for d in rng.permutation(G):
                if all(abs(d - e) >= 16 for e in p): p.append(int(d))
                if len(p) == k: sets.append(p); break
    S = [np.any([mv(s, d) for d in p], 0) for p in sets]; nul = np.array([block(c, q, q | s)[0] for q in S]); spread = Q.gale_spread(M, c, S[0])
    for part in (0, .25, .5, .75):
        V = []
        for p, q in zip(sets, S):
            z = c.copy()
            for a, b in Q.bouts(q):
                if rng.random() < part: zero(z, a, b + 72)
            V.append(Q.everything(M, z, q, np.max([mv(lev, d, -np.inf) for d in p], 0), q | s, spread, nul, rng))
        print(f' {k} exercise(s), {part:.0%} of the bouts'); Q.lines([[v[i] for v in V] for i in range(5)])
