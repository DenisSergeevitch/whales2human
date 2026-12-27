#!/usr/bin/env python3
"""Reviewer's attacks, all chosen after the result was read. Standard library only, about a minute and a half.

python3 -I review_attacks.py rsos211737_si_002.xlsx hvj6k.csv
Parts 1 and 2 use review_check.py. Parts 3 and 4 use the author's functions on purpose, with one thing changed.
"""
import collections, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import checks, five_six as f
from review_check import load, make, mean, shuffle_p, centre

rows, _ = load(*sys.argv[1:3])
clan = lambda u: u['clan']


def show(name, units):
    r, p = shuffle_p(units, clan)
    print(f'  {name}: {len(units)} units, {r:+.3f}, p {p:.4f}')


print('1. DATES INSIDE GROUPS, how much rests on one date')
for bar in (5, 3):
    D = make(rows, bar=bar, key=lambda r: ((r['clan'], r['group']), str(r['date'])))
    c = collections.Counter(u['clan'] for u in D)
    D = [u for u in D if c[u['clan']] > 1]
    s = [u['clan'] for u in D]
    a, b = centre([u['a'] for u in D], s), centre([u['b'] for u in D], s)
    q = (sum(x * x for x in a) * sum(x * x for x in b)) ** .5
    top = max(range(len(D)), key=lambda i: a[i] * b[i])
    odd = D[top]
    print(f" bar {bar}: most weight {odd['clan'][1]} {odd['name']} ({odd['na']} fives, {odd['nb']} sixes), {a[top] * b[top] / q / (sum(x * y for x, y in zip(a, b)) / q):.0%} of the link")
    rest = [u for u in D if u is not odd]
    car = [u for u in D if u['clan'][0] != 'GRE']
    show('all', D)
    show('without that date', rest)
    show('Caribbean', car)
    show('Caribbean without that date', [u for u in car if u is not odd])
    for k in ('EC1', 'EC2', 'GRE'):
        show(k + ' alone', [u for u in D if u['clan'][0] == k])

print('2. PLANNED LINK, other cuts')
U = make(rows)
place = lambda u: collections.Counter(r['place'] for r in u['A'] + u['B']).most_common(1)[0][0]
V = [dict(u, clan=(u['clan'], place(u))) for u in U]
c = collections.Counter(map(clan, V))
show('means and deals inside clan and place, 3 groups or more', [u for u in V if c[u['clan']] >= 3])
new = [u for u in U if u['name'] in '14 8 DD 7-18 20-Y 21 22 EE H'.split()]
show('nine groups T-1709 did not score', new)
show('the same without DD', [u for u in new if u['name'] != 'DD'])

print("3. SAME DATES AGAINST OTHER DATES, the author's halves() by sea")
ar = f.once(f.caribbean(sys.argv[1])[0] + f.greece(sys.argv[2])[0])
for name, sub in (('Caribbean', [r for r in ar if r[0] != 'GREECE']), ('Greece', [r for r in ar if r[0] == 'GREECE'])):
    print(' ' + name)
    for bar in (3, 5):
        checks.halves(sub, random.Random(1), bar)

print("4. EXTRA CLICKS PUT ELSEWHERE, the author's wrong() and judge()")
keep, t = f.table(ar)
s, teams, rng, old = [k[0] for k in keep], f.team_of(ar, keep), random.Random(7), f.damage


def damage(kind):
    def go(g, _, r):
        if kind == 'one of the earlier gaps split':
            i, u = r.randrange(len(g) - 1), r.random()
            return g[:i] + [g[i] * u, g[i] * (1 - u)] + g[i + 1:]
        if kind == 'echo 5 to 30 ms after a click':
            i = r.randrange(len(g))
            e = min(r.uniform(.005, .03), g[i] / 2)
            return g[:i] + [e, g[i] - e] + g[i + 1:]
        if kind == 'click added before the call':
            return [mean(g[:-1]) * r.uniform(.7, 1.3)] + g
        return old(g, 'extra click', r)
    return go


for kind in ('as in the plan, any gap split', 'one of the earlier gaps split', 'echo 5 to 30 ms after a click', 'click added before the call'):
    f.damage = damage(kind)
    for rate in (.027, .048):
        W = [f.wrong(keep, t, s, 'extra click', rate, rng) for _ in range(1500)]
        v = sorted(f.link(*w, s) for w in W)
        held = mean([f.judge(*w, s, teams, .439, rng, 999)[0] == 'HELD' for w in W[:600]])
        print(f'  {kind}, {rate:.1%}: mean {mean(v):+.2f}, 95th percentile {v[1425]:+.3f}, reach +.530 {mean([q >= .530 for q in v]):.1%}, whole rule says HELD {held:.1%}', flush=True)
