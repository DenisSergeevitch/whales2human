"""Checks chosen AFTER the score. None changes the answer of plan.md.
  python3 -I after.py MONICET FUTURISMO"""
import collections as C, importlib.util, math, os, sys
import numpy as np
s = importlib.util.spec_from_file_location('hours', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hours.py'))
H = importlib.util.module_from_spec(s); s.loader.exec_module(H)
rng = np.random.default_rng(H.SEED+1); REST = {'resting', 'socialising'}

def swap(T, y, n=4000):
    """How often do halves swapped by chance, date by date, give a change as strong?"""
    d, at = np.unique(T.day, return_inverse=True); real = abs(H.ratio(*T.parts(y))); hit = 0
    for _ in range(n): hit += abs(H.ratio(*T.parts(y, T.b ^ rng.integers(0, 2, len(d))[at][T.i]))) >= real
    return (hit+1)/(n+1)

def words(E, want=REST): return np.array([bool(e['state'] & want) for e, _, _ in E.rows], float)

def second_words(folder, F):
    names = {}; by = {(e['id'], e['kind']): e for e in F}
    for o in H.read(os.path.join(folder, 'occurrence.txt')):
        if o['scientificName'] in H.NAMES: names[o['occurrenceID']] = o['eventID'], H.NAMES[o['scientificName']]
    for m in H.read(os.path.join(folder, 'extendedmeasurementorfact.txt')):
        k = names.get(m['occurrenceID'])
        if m['measurementType'] == 'behavior' and k in by: by[k]['state'] |= {w.strip().lower() for w in m['measurementValue'].split('|') if w.strip()}

def main(mon, fut):
    E = H.monicet(mon, C.Counter()); F = H.futurismo(fut, C.Counter(), E); second_words(fut, F)
    G = [e for e in E if e['kind'] == 'sperm']; S = H.Table(G); y = H.big(S)
    show = lambda name, T, y: H.show(name, T, y, rng)
    W = [e for e in G if len(e['state']) == 1]; T = H.Table(W); w = words(T)

    print('1. THE WORDS IN THE SECOND TABLE (rule fixed in the plan\'s note before this was seen)')
    Q = [e for e in F if e['kind'] == 'sperm' and e['state']]; T2 = H.Table(Q)
    show('resting or socialising named', T2, words(T2)); show('fluke, mid-water dive or foraging named', T2, words(T2, {'fluke', 'mid-water dive', 'foraging'}))
    D2 = H.Table([e for e in F if e['kind'] == 'common' and e['state']]); show('common dolphins: resting or socialising named', D2, words(D2))

    print('\n2. How firm is the lead in the words, MONICET'); show('as planned', T, w); print('   halves swapped by chance are as strong in %.4f' % swap(T, w))
    for k in ('foraging', 'travelling', 'resting', 'socialising'): show(k, T, words(T, {k}))
    out = sorted(H.one_out(T, w, name=True)); rank = {'firm '+f: 'firm no. %d' % (i+1) for i, (f, _) in enumerate(C.Counter(k[1] for k in S.keys).most_common())}
    print('   without one: lowest', [(rank.get(n, n), round(math.exp(v), 2)) for v, n in out[:4]], 'highest', [(rank.get(n, n), round(math.exp(v), 2)) for v, n in out[-2:]])
    R = H.fresh(W); show('days with one half only', R, words(R)); N = H.mirror(W); show('afternoon against the next morning', N, words(N))
    for a, b in ((12, 15), (15, 18), (18, 22)):
        B = H.Table(W, side=lambda e: 0 if 9 <= e['h'] < 12 else 1 if a <= e['h'] < b else None); show('%d to %d h against 9 to 12 h' % (a, b), B, words(B))
    for lab, f in (('one to three whales', lambda e: e['n'] < 4), ('four or more whales', lambda e: e['n'] >= 4), ('2009 to 2016', lambda e: e['t'].year < 2017), ('2017 to 2020', lambda e: e['t'].year > 2016),
                   ('Sao Miguel', lambda e: e['isl'] == 'Sao Miguel'), ('Pico and Faial', lambda e: e['isl'][0] == 'P')):
        B = H.Table([e for e in W if f(e)]); show(lab, B, words(B))
    one = {}
    for e in sorted(W, key=lambda e: e['t']): one.setdefault((e['trip'],), e)
    B = H.Table(list(one.values())); show('first meeting of each trip', B, words(B))
    B = H.Table(W, key=lambda e: (e['day'], e['firm'], e['n'] >= 4, e['n'] == 1)); show('compared only among meetings of like size (1, 2-3, 4+)', B, words(B))
    for kind in ('common', 'risso', 'bottlenose', 'spotted'):
        B = H.Table([e for e in E if e['kind'] == kind and len(e['state']) == 1]); show('%s dolphins: resting or socialising' % kind, B, words(B))
        show('%s dolphins: resting' % kind, B, words(B, {'resting'}))
    print('   states where there is one: %d of %d meetings before noon, %d of %d after 14:00' % tuple(sum(f(e) for e, b, _ in S.rows if b == q) for q in (0, 1) for f in (lambda e: len(e['state']) == 1, lambda e: True)))

    print('\n3. Four or more ADULTS'); A = [dict(e, whole=e['n'], n=e['adult']) for e in G if e['adult']]; B = H.Table(A)
    show('adults, planned row', B, H.big(B)); print('   halves swapped by chance are as strong in %.4f' % swap(B, H.big(B)))
    show('the same meetings, all whales', B, np.array([e['whole'] >= 4 for e, _, _ in B.rows], float))
    show('meetings where adults were not counted, all whales', *(lambda t: (t, H.big(t)))(H.Table([e for e in G if not e['adult']])))
    show('are adults counted? share of all meetings', S, np.array([bool(e['adult']) for e, _, _ in S.rows], float))
    big = [e for e in G if e['n'] >= 4]; Z = H.Table(big); show('are adults counted? share of big meetings', Z, np.array([bool(e['adult']) for e, _, _ in Z.rows], float))
    show('of all meetings, 4 or more adults written down', S, np.array([(e['adult'] or 0) >= 4 for e, _, _ in S.rows], float))
    Rn = H.fresh(A); show('days with one half only', Rn, H.big(Rn)); Nn = H.mirror(A); show('afternoon against the next morning', Nn, H.big(Nn))

    print('\n4. The dolphins fall. Is a rise of the sperm whales hidden by crews that count fewer?')
    share = np.mean([e['n'] >= 4 for e in G]); size = H.limits_of_size(E, share); K, z = H.control(E, size); show('dolphins, planned control', K, z)
    weeks = np.unique(np.concatenate([S.week, K.week])); D = H.draw(weeks, rng, 4000); a, c = S.weekly(y, weeks), K.weekly(z, weeks)
    q = H.ratio(*a, D)-H.ratio(*c, D); print('sperm whales over dolphins %.2f (%.2f to %.2f)' % (math.exp(H.ratio(*a)-H.ratio(*c)), *np.exp(H.ends(q))))
    for low in ((8, 20), (10, 30), (15, 40), (20, 50), (24, 70), (30, 100), (40, 150)):
        lim = dict(zip(H.CONTROL, low)); show("Risso's %d or more, common %d or more" % low, K, np.array([e['n'] >= lim[e['kind']] for e, _, _ in K.rows], float))
    fr = [H.fresh([e for e in E if e['kind'] == k]) for k in H.CONTROL]
    for k, t in zip(H.CONTROL, fr): show('%s, days with one half only' % k, t, H.big(t, size[k]))
    n = np.array([e['n'] for e, _, _ in S.rows], float); late = S.b == 1
    print('sperm whales if afternoon crews had written down only a part f of the whales (numbers divided by f, rounded by chance, 40 tries):')
    nk = np.array([e['n'] for e, _, _ in K.rows], float); lim = np.array([size[e['kind']] for e, _, _ in K.rows]); lk = K.b == 1
    for f in (.95, .93, .9, .85, .8):
        r = []
        for _ in range(40):
            x = n/f; g = np.floor(x); g = np.where(late, g+(rng.random(len(n)) < x-g), n); up = S.weekly((g >= 4).astype(float), weeks); r.append((H.ratio(*up), *H.ends(H.ratio(*up, D[:400]))))
        m = np.exp(np.mean(r, 0)); dol = math.exp(H.ratio(*K.parts(np.where(lk, nk/f, nk) >= lim))); print('   f %.2f: sperm whales %.2f (%.2f to %.2f), dolphins %.2f' % (f, *m, dol))

    print('\n5. The main row by other ways'); print('halves swapped by chance are as strong in %.4f' % swap(S, y)); show('main', S, y)
    both = [dict(e, firm='x '+e['firm']) for e in G]+[e for e in F if e['kind'] == 'sperm']; B = H.Table(both); show('both tables joined', B, H.big(B))
    one = [(H.big(S)[(S.i == i) & (S.b == 0)].max(), H.big(S)[(S.i == i) & (S.b == 1)].max()) for i in range(S.k)]; c = C.Counter(one)
    print('pairs by "any big meeting": morning only %d, afternoon only %d, both %d, none %d; ratio %.2f' % (c[1, 0], c[0, 1], c[1, 1], c[0, 0], c[0, 1]/c[1, 0]))
    x = clogit(S, y); print('conditional logistic regression, pairs as strata: %.2f' % math.exp(x))

    print('\n6. Words: whales or crews?')
    print('second table, halves swapped by chance are as strong in %.4f' % swap(T2, words(T2)))
    def against(name, A, B):
        a, b = words(A), words(B); wk = np.unique(np.concatenate([A.week, B.week])); d = H.draw(wk, rng, 4000); u, v = A.weekly(a, wk), B.weekly(b, wk); q = H.ratio(*u, d)-H.ratio(*v, d)
        print('%-62s %5.2f (%.2f to %.2f)' % (name, math.exp(H.ratio(*u)-H.ratio(*v)), *np.exp(H.ends(q))))
    against('MONICET, sperm whales over common dolphins', T, H.Table([e for e in E if e['kind'] == 'common' and len(e['state']) == 1]))
    against('MONICET, sperm whales over four kinds of dolphins', T, H.Table([e for e in E if e['kind'] != 'sperm' and len(e['state']) == 1], key=lambda e: (e['day'], e['firm'], e['kind'])))
    against('second table, sperm whales over common dolphins', T2, D2)
    r2 = H.fresh(Q); show('second table, days with one half only', r2, words(r2)); n2 = H.mirror(Q); show('second table, afternoon against the next morning', n2, words(n2))
    r3 = H.fresh([e for e in E if e['kind'] == 'common' and len(e['state']) == 1]); show('MONICET, common dolphins, days with one half only', r3, words(r3))
    used = {e['day'] for e, _, _ in T.rows if e['isl'] == 'Sao Miguel'}; X = H.Table([e for e in Q if e['day'] not in used]); show('second table, dates that MONICET does not use there', X, words(X))
    for k in ('resting', 'socialising', 'logging'): show('second table, %s named' % k, T2, words(T2, {k}))
    n1 = H.Table([e for e in Q if e['n'] and e['n'] < 4]); show('second table, one to three whales', n1, words(n1))
    print('meetings with words, second table: %d of %d' % (len(Q), sum(e['kind'] == 'sperm' for e in F)))

def clogit(T, y):
    """Exact conditional likelihood for a 2 x 2 table a stratum: the big meetings of a pair are spread over its halves."""
    a = np.bincount(T.i, y*(T.b == 1), T.k).astype(int); t = np.bincount(T.i, y, T.k).astype(int); m1, m0 = T.m[1].astype(int), T.m[0].astype(int); lo, hi = -3., 3.
    def score(b):
        s = 0.
        for k in range(T.k):
            if 0 < t[k] < m1[k]+m0[k]:
                j = np.arange(max(0, t[k]-m0[k]), min(t[k], m1[k])+1); w = np.array([math.comb(m1[k], i)*math.comb(m0[k], t[k]-i) for i in j])*np.exp(b*j); s += a[k]-(w*j).sum()/w.sum()
        return s
    for _ in range(50):
        mid = (lo+hi)/2; lo, hi = (mid, hi) if score(mid) > 0 else (lo, mid)
    return mid

if __name__ == '__main__': main(*sys.argv[1:3])
