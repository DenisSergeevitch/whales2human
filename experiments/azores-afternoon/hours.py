"""Do boats off the Azores meet four or more sperm whales together more often after 14:00 than before noon
of the same date?  Rules: plan.md in this folder.  Needs numpy.

  python3 -I hours.py supply   MONICET FUTURISMO            counts only, no size by hour
  python3 -I hours.py dominica PHOTOS.xlsx AFTERNOON.py     what the lead of T-2543 would look like here
  python3 -I hours.py trials   MONICET FUTURISMO RUNS SEED  false alarms and power
  python3 -I hours.py rehearse MONICET FUTURISMO SHIPS.jsonl STATED.csv     the score on numbers dealt out at random
  python3 -I hours.py score    MONICET FUTURISMO SHIPS.jsonl STATED.csv     the one score
MONICET and FUTURISMO are folders with the unpacked archives."""
import collections as C, csv, datetime as D, json, math, os, re, sys
import numpy as np
csv.field_size_limit(10**9)
NAMES = {'Physeter macrocephalus': 'sperm', 'Grampus griseus': 'risso', 'Delphinus delphis': 'common',
         'Tursiops truncatus': 'bottlenose', 'Stenella frontalis': 'spotted'}
CONTROL = ('risso', 'common')
BIG = 4                 # whales in one meeting
NOON, LATE = 12.0, 14.0 # morning: starts before NOON; afternoon: starts at LATE or later
BOOT, SEED = 4000, 20261225
LEAST, NOT = 1.25, 1.5  # a yes needs this rise at least; a no needs the high end below NOT
ONE_OUT = 1.15          # what must be left without any one firm, month, year or island group

def read(path):
    with open(path, encoding='utf-8', errors='replace', newline='') as f:
        yield from csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)

def km(a, b):
    return 111.2*math.hypot(b[0]-a[0], (b[1]-a[1])*math.cos(math.radians((a[0]+b[0])/2)))

def stamp(text):
    v = text.split('/')
    if 'T' not in v[0]: return None, None
    a = D.datetime.fromisoformat(v[0][:16])
    b = D.datetime.fromisoformat(v[1][:16]) if len(v) > 1 and 'T' in v[1] else None
    m = (b-a).total_seconds()/60 if b else None
    return a, m if m is not None and 0 <= m <= 300 else None

def group(lon):
    return 'Sao Miguel' if lon > -26.4 else 'Terceira' if lon > -27.7 else 'Pico and Faial'

def finish(E, lost):
    """Leave out what cannot be used, then doubles: same firm and species, within 3 minutes and 100 m."""
    out, by = [], C.defaultdict(list)
    for e in sorted(E, key=lambda e: (str(e['t']), e['id'])):
        lost[e['kind'], 'meetings'] += 1
        if not e['n']: lost[e['kind'], 'no number'] += 1; continue
        if e['t'] is None or e['p'] is None: lost[e['kind'], 'no time or place'] += 1; continue
        if not 6 <= e['t'].hour <= 21: lost[e['kind'], 'clock before 6 or after 21'] += 1; continue
        e['day'] = e['t'].date().toordinal(); e['h'] = e['t'].hour+e['t'].minute/60; e['isl'] = group(e['p'][1])
        k = e['kind'], e['firm'], e['day']
        if any(abs((e['t']-f['t']).total_seconds()) <= 180 and km(e['p'], f['p']) < .1 for f in by[k]):
            lost[e['kind'], 'entered twice'] += 1; continue
        by[k].append(e); out.append(e)
    return out

def monicet(folder, lost):
    ev = {e['eventID']: e for e in read(os.path.join(folder, 'event.txt'))}
    occ = {o['occurrenceID']: o for o in read(os.path.join(folder, 'occurrence.txt'))
           if o['scientificName'] in NAMES and o['occurrenceStatus'] == 'present'}
    E = {}
    for i, o in occ.items():
        k = o['eventID'], NAMES[o['scientificName']]
        if k not in E:
            e = ev[o['eventID']]; t, m = stamp(e['eventDate'])
            E[k] = dict(id=o['eventID'], kind=k[1], firm=o['recordedBy'], trip=e['parentEventID'], t=t, min=m, n=0, adult=None,
                        calf=0, state=set(), sea=None, view=None,
                        p=(float(e['decimalLatitude']), float(e['decimalLongitude'])) if e['decimalLatitude'] else None)
    stage, number = {}, {}
    for m in read(os.path.join(folder, 'extendedmeasurementorfact.txt')):
        o = occ.get(m['occurrenceID'])
        if o is None: continue
        e, what, v = E[o['eventID'], NAMES[o['scientificName']]], m['measurementType'], m['measurementValue'].strip()
        if what == 'life stage': stage[m['occurrenceID']] = v
        elif what == 'count (best estimate)' and v.isdigit(): number[m['occurrenceID']] = int(v)
        elif what == 'behavior': e['state'].add(v)
        elif what == 'Beaufort wind force' and v.isdigit(): e['sea'] = int(v)
        elif what == 'visibility': e['view'] = v
    for i, v in number.items():
        e, s = E[occ[i]['eventID'], NAMES[occ[i]['scientificName']]], stage.get(i)
        if s is None: e['n'] = v
        elif s == 'adult': e['adult'] = v
        elif s == 'calf': e['calf'] = v
    return finish(E.values(), lost)

def futurismo(folder, lost, other):
    """The second table. A meeting is an event. It has one row for the whole number and rows by age or sex.
    The number is the row without age and sex; if that is empty, the sum of the other rows without calves. A range such as
    5-10 counts by its lower end, "1-30" means unknown. Meetings that also stand in MONICET (firm Futurismo, within
    10 minutes and 2 km) are left out."""
    ev = {e['eventID']: e for e in read(os.path.join(folder, 'event.txt'))}
    twin, G = C.defaultdict(list), C.defaultdict(list)
    for e in other:
        if e['firm'].startswith('Futurismo'): twin[e['kind'], e['day']].append(e)
    for o in read(os.path.join(folder, 'occurrence.txt')):
        if o['scientificName'] in NAMES and o['occurrenceStatus'] == 'present': G[o['eventID'], NAMES[o['scientificName']]].append(o)
    E = []
    for (i, kind), v in G.items():
        q = [(o['lifeStage'], int(re.match(r'\d+', o['organismQuantity']).group()) if re.match(r'\d+', o['organismQuantity']) and o['organismQuantity'] != '1-30' else 0,
              not o['lifeStage'] and not o['sex']) for o in v]
        n = max([x for _, x, total in q if total], default=0) or sum(x for s, x, total in q if not total and s != 'calf')
        t, m = stamp(ev[i]['eventDate']); e = ev[i]
        E.append(dict(id=i, kind=kind, firm='second table', trip=i.split(':')[0], t=t, min=m, n=n, adult=None, calf=0, state=set(), sea=None, view=None,
                      p=(float(e['decimalLatitude']), float(e['decimalLongitude'])) if e['decimalLatitude'] else None))
    out = []
    for e in finish(E, lost):
        if any(abs((e['t']-f['t']).total_seconds()) <= 600 and km(e['p'], f['p']) < 2 for f in twin[e['kind'], e['day']]):
            lost[e['kind'], 'also in MONICET'] += 1
        else: out.append(e)
    return out

# ------------------------------------------------------------------ the measure

def half(e):
    return 0 if e['h'] < NOON else 1 if e['h'] >= LATE else None

class Table:
    """2 x 2 counts by stratum. y = 1 for a big meeting. Mantel-Haenszel odds ratio, whole weeks drawn."""
    def __init__(s, E, key=lambda e: (e['day'], e['firm']), side=half, day=lambda k: k[0]):
        s.rows = [(e, side(e), key(e)) for e in E if side(e) is not None and key(e) is not None]
        n = C.defaultdict(lambda: [0, 0])
        for e, b, k in s.rows: n[k][b] += 1
        keep = sorted((k for k, v in n.items() if v[0] and v[1]), key=str); s.at = {k: i for i, k in enumerate(keep)}
        s.rows = [r for r in s.rows if r[2] in s.at]
        s.i = np.array([s.at[r[2]] for r in s.rows], int); s.b = np.array([r[1] for r in s.rows], int)
        s.k = len(keep); s.keys = keep
        s.day = np.array([day(k) for k in keep], int); s.week = (s.day-1)//7
        s.m = [np.bincount(s.i, s.b == b, s.k) if s.k else np.zeros(0) for b in (0, 1)]
    def parts(s, y, b=None):
        b = s.b if b is None else b
        m = s.m if b is s.b else [np.bincount(s.i, b == q, s.k) for q in (0, 1)]
        pm, am = np.bincount(s.i, y*(b == 1), s.k), np.bincount(s.i, y*(b == 0), s.k)
        n = m[0]+m[1]
        return pm*(m[0]-am)/n, am*(m[1]-pm)/n
    def weekly(s, y, weeks, b=None):
        up, down = s.parts(y, b); j = np.searchsorted(weeks, s.week)
        return np.bincount(j, up, len(weeks)), np.bincount(j, down, len(weeks))

def big(T, least=BIG): return np.array([e['n'] >= least for e, _, _ in T.rows], float)

def draw(weeks, rng, n):
    return rng.multinomial(len(weeks), np.full(len(weeks), 1/len(weeks)), n)

def ratio(up, down, W=None):
    if W is None: return math.log(up.sum()/down.sum()) if up.sum() and down.sum() else math.nan
    with np.errstate(all='ignore'): v = np.log((W @ up)/(W @ down))
    v[~np.isfinite(v)] = np.nan
    return v

def ends(v, q=(2.5, 97.5)): return np.nanpercentile(v, q)

def limits_of_size(E, share):
    """For another species: the size whose share of all its meetings is nearest to the share of big sperm whale meetings."""
    out = {}
    for kind in set(e['kind'] for e in E):
        n = np.array([e['n'] for e in E if e['kind'] == kind])
        out[kind] = BIG if kind == 'sperm' else int(min(np.unique(n), key=lambda s: abs((n >= s).mean()-share)))
    return out

def control(E, size):
    G = [e for e in E if e['kind'] in CONTROL]
    T = Table(G, key=lambda e: (e['day'], e['firm'], e['kind']))
    return T, np.array([e['n'] >= size[e['kind']] for e, _, _ in T.rows], float)

def judge(S, y, K, z, rng, boot=BOOT, bs=None, bk=None):
    """Sperm whales S, y against the control K, z. Returns numbers and the answer."""
    weeks = np.unique(np.concatenate([S.week, K.week])); W = draw(weeks, rng, boot)
    a, c = S.weekly(y, weeks, bs), K.weekly(z, weeks, bk)
    A, B = ratio(*a, W), ratio(*c, W); est, con = ratio(*a), ratio(*c)
    lo, hi = ends(A); gap = ends(A-B, 5)
    alone = min(one_out(S, y, bs))
    rise = lo > 0 and est >= math.log(LEAST) and alone >= math.log(ONE_OUT)
    if rise: v = 'YES' if gap > 0 else 'RISE, WHALES OR CREWS NOT TOLD APART'
    elif hi < math.log(NOT): v = 'NO'
    else: v = 'CANNOT TELL'
    return dict(est=est, lo=lo, hi=hi, con=con, clo=ends(B)[0], chi=ends(B)[1], gap=gap, alone=alone), v

def one_out(S, y, b=None, name=False):
    up, down = S.parts(y, b); out, names = [], []
    tags = getattr(S, 'tags', None)
    if tags is None:
        first = {}
        for e, _, k in S.rows: first.setdefault(k, e)
        tags = S.tags = []
        for what in (lambda e: 'firm '+e['firm'], lambda e: 'month %d' % e['t'].month, lambda e: 'year %d' % e['t'].year, lambda e: e['isl']):
            t = np.array([what(first[k]) for k in S.keys]); tags += [(u, t != u) for u in np.unique(t)]
    for u, keep in tags:
        if keep.any() and up[keep].sum() and down[keep].sum(): out.append(ratio(up[keep], down[keep])); names.append(str(u))
    out = out or [math.nan]
    return sorted(zip(out, names)) if name else out

# ------------------------------------------------------------------ made-up worlds

def lift(p, odds): return (odds*p/(1-p)/(1+odds*p/(1-p))-p)/(1-p)

def trials(E, F, runs, seed):
    rng = np.random.default_rng(seed)
    for label, X in (('MONICET', E), ('second table', F)):
        share = np.mean([e['n'] >= BIG for e in X if e['kind'] == 'sperm']); size = limits_of_size(X, share)
        S = Table([e for e in X if e['kind'] == 'sperm']); K, z = control(X, size); y = big(S)
        n = np.array([e['n'] for e, _, _ in S.rows]); nk = np.array([e['n'] for e, _, _ in K.rows]); lim = np.array([size[e['kind']] for e, _, _ in K.rows])
        days = np.unique(np.concatenate([S.day, K.day])); ds, dk = np.searchsorted(days, S.day)[S.i], np.searchsorted(days, K.day)[K.i]
        R = fresh([e for e in X if e['kind'] == 'sperm']); yr = big(R); mon = np.unique(R.day); dr = np.searchsorted(mon, R.day)[R.i]
        trip = np.unique([e['trip'] for e, _, _ in S.rows], return_inverse=True)[1]; firm = np.unique([e['firm'] for e, _, _ in S.rows], return_inverse=True)[1]
        p = y.mean(); print('\n%s: %d strata, %d dates, %d weeks; control %d strata, sizes %s; %d runs a row, seed %d' % (
            label, S.k, len(set(S.day)), len(set(S.week)), K.k, {k: size[k] for k in CONTROL}, runs, seed))
        print('%-58s %5s %5s %5s %5s | %5s %12s | %7s | %s' % ('made-up world', 'YES', 'RISE', 'NO', '?', 'ratio', '10 to 90%', 'control', 'one-half days above 1'))
        def count(v, f):                       # a crew that counts f times as many whales in the afternoon
            x = v*f; w = np.floor(x); return w+(rng.random(len(v)) < x-w)
        worlds = [('no change: real days, halves swapped by chance', {}), ('no change: invented, crews and days differ', dict(own=1)),
                  ('no change: invented, days differ much', dict(own=2)),
                  ('rise 1.25', dict(up=1.25)), ('rise 1.5', dict(up=1.5)), ('rise 1.75', dict(up=1.75)), ('rise 2', dict(up=2)), ('rise 2.8', dict(up=2.8)),
                  ('rise about 1.5, on a quarter of the dates only', dict(some=.25)), ('fall 1/1.5', dict(up=1/1.5)),
                  ('ARTEFACT crews count 1.15 times as many, all kinds', dict(care=1.15)), ('ARTEFACT the same, 1.3 times', dict(care=1.3)),
                  ('ARTEFACT 1.3 times, sperm whales only', dict(care=1.3, only=1)),
                  ('ARTEFACT 30% go back to the largest of the morning', dict(back=.3)), ('ARTEFACT 60% go back', dict(back=.6)),
                  ('ARTEFACT lone whales half as often noted later', dict(lone=.5))]
        for name, w in worlds:
            T, est, con = C.Counter(), [], []
            for _ in range(runs):
                flip = rng.integers(0, 2, len(days)); bs, bk = S.b ^ flip[ds], K.b ^ flip[dk]; yy, zz = y.copy(), z.copy(); late = bs == 1
                if 'own' in w:
                    d = 1.0*w['own']; x = -2.1-.35*(d > 1)*2 + rng.normal(0, d, len(days))[ds]+rng.normal(0, .5, trip.max()+1)[trip]+rng.normal(0, .5, firm.max()+1)[firm]
                    yy = (rng.random(len(y)) < 1/(1+np.exp(-x))).astype(float)
                if w.get('up', 1) > 1: yy[late & (rng.random(len(y)) < lift(p, w['up']))] = 1
                if w.get('up', 1) < 1: yy[~late & (rng.random(len(y)) < lift(p, 1/w['up']))] = 1
                if 'some' in w: yy[late & (rng.random(len(days)) < w['some'])[ds] & (rng.random(len(y)) < lift(p, 1.5)/w['some'])] = 1
                if 'care' in w:
                    yy = np.where(late, count(n, w['care']) >= BIG, y).astype(float)
                    if 'only' not in w: zz = np.where(bk == 1, count(nk, w['care']) >= lim, z).astype(float)
                if 'back' in w:
                    top = np.zeros(S.k); np.maximum.at(top, S.i[~late], y[~late]); go = late & (rng.random(len(y)) < w['back']); yy[go] = top[S.i][go]
                keep = None
                if 'lone' in w:                # a lone whale of the afternoon is not written down
                    gone = late & (n == 1) & (rng.random(len(y)) < w['lone']); U = Sub(S, ~gone, bs)
                    r, v = judge(U, yy[~gone][U.keep], K, zz, rng, 400, U.b, bk)
                else: r, v = judge(S, yy, K, zz, rng, 400, bs, bk)
                fb = R.b ^ rng.integers(0, 2, len(mon))[dr]; fy = yr.copy()
                if w.get('up', 1) > 1: fy[(fb == 1) & (rng.random(len(fy)) < lift(p, w['up']))] = 1
                T['fresh'] += second_look(R, rng, fy, fb, 400)[1] > 0
                T[v[:4]] += 1; est.append(r['est']); con.append(r['con'])
            q = np.exp(np.nanpercentile(est, (10, 90)))
            print('%-58s %5.1f %5.1f %5.1f %5.1f | %5.2f %4.2f to %4.2f | %7.2f | %s' % ((name,)+tuple(100*T[k]/runs for k in ('YES', 'RISE', 'NO', 'CANN')) +
                  (math.exp(np.nanmedian(est)), *q, math.exp(np.nanmedian(con)), '%.1f' % (100*T['fresh']/runs) if 'up' in w or not w else '-')), flush=True)

class Sub(Table):
    """A table with some rows taken out."""
    def __init__(s, S, keep, b):
        i, b = S.i[keep], b[keep]; m = [np.bincount(i, b == q, S.k) for q in (0, 1)]; ok = (m[0] > 0) & (m[1] > 0); s.keep = ok[i]
        s.i = (np.cumsum(ok)-1)[i[s.keep]]; s.b = b[s.keep]; s.k = int(ok.sum()); s.day, s.week = S.day[ok], S.week[ok]
        s.keys = [k for k, o in zip(S.keys, ok) if o]; rows = [r for r, k in zip(S.rows, keep) if k]; s.rows = [r for r, k in zip(rows, s.keep) if k]
        s.m = [m[0][ok], m[1][ok]]

# ------------------------------------------------------------------ output

def supply(E, F, lost, lostF):
    for name, X, L in (('MONICET', E, lost), ('second table (Futurismo)', F, lostF)):
        print('\n'+name)
        for kind in ('sperm',)+CONTROL: print('  %-7s' % kind, {k[1]: v for k, v in L.items() if k[0] == kind}, 'left', sum(e['kind'] == kind for e in X))
        G = [e for e in X if e['kind'] == 'sperm']; share = np.mean([e['n'] >= BIG for e in G])
        print('  share of meetings with %d or more: %.3f; sizes for the control %s' % (BIG, share, {k: v for k, v in limits_of_size(X, share).items() if k in CONTROL}))
        for label, key in (('date and firm (main)', lambda e: (e['day'], e['firm'])), ('date and island group', lambda e: (e['day'], e['isl'])), ('date', lambda e: (e['day'],))):
            T = Table(G, key); print('  %-22s strata %d, dates %d, weeks %d, meetings %d before noon, %d after 14:00, %d big in all' % (
                label, T.k, len(set(T.day)), len(set(T.week)), T.m[0].sum(), T.m[1].sum(), big(T).sum()))
        T = Table(G); y = big(T); both = np.bincount(T.i, y, T.k); print('  main strata that decide (some big, some not): %d' % ((both > 0) & (both < T.m[0]+T.m[1])).sum())
        print('  main strata by firm, no names', [v for _, v in C.Counter(k[1] for k in T.keys).most_common()])
        print('  by year', dict(sorted(C.Counter(D.date.fromordinal(k[0]).year for k in T.keys).items())), 'by month', dict(sorted(C.Counter(D.date.fromordinal(k[0]).month for k in T.keys).items())))
        R = fresh(G); print('  days with one half only: strata %d, months %d, meetings %d before noon, %d after 14:00, big %d' % (R.k, len(set(R.day)), R.m[0].sum(), R.m[1].sum(), big(R).sum()))
        K, _ = control(X, limits_of_size(X, share)); print('  control strata %d, meetings %d and %d' % (K.k, K.m[0].sum(), K.m[1].sum()))
        N = mirror(G); print('  afternoon and next morning, same firm: strata %d' % N.k)
        print('  meetings by hour', dict(sorted(C.Counter(int(e['h']) for e in G).items())))

def fresh(G):
    """Days on which a firm met sperm whales in one half only. Afternoon-only days against morning-only days of the same
    firm and month. No meeting of the main comparison is in here, and there was no morning meeting of the firm to go back to.
    Whole months are drawn for the range."""
    has = C.defaultdict(set)
    for e in G:
        if e['h'] < NOON: has[e['day'], e['firm']].add(0)
        else: has[e['day'], e['firm']].add(1 if e['h'] >= LATE else 2)
    only = [e for e in G if len(has[e['day'], e['firm']]) == 1 and half(e) is not None]
    month = lambda e: e['t'].year*12+e['t'].month
    return Table(only, key=lambda e: (month(e), e['firm']), day=lambda k: k[0]*7+1)

def mirror(G):
    """Afternoon of a date against the morning of the next date, same firm."""
    side = half
    return Table(G, key=lambda e: None if half(e) is None else (e['day']-(half(e) == 0), e['firm']), side=side)

def show(name, T, y, rng, boot=BOOT):
    if not T.k or not y.sum(): print('%-62s no data' % name); return
    weeks = np.unique(T.week); up, down = T.weekly(y, weeks)
    v = ratio(up, down, draw(weeks, rng, boot)); lo, hi = np.exp(ends(v)) if np.isfinite(v).sum() > boot/2 else (math.nan, math.nan)
    am, pm = [(y[T.b == b].sum(), (T.b == b).sum()) for b in (0, 1)]
    print('%-62s %5.2f (%.2f to %.2f) | %4d strata %4d dates | %d/%d %.1f%% before noon, %d/%d %.1f%% after 14:00' % (
        name, math.exp(ratio(up, down)), lo, hi, T.k, len(set(T.day)), am[0], am[1], 100*am[0]/am[1], pm[0], pm[1], 100*pm[0]/pm[1]))

def blocks(E, rng):
    """Three-hour blocks against 9 to 12, each block by itself with the same Mantel-Haenszel rule."""
    for a, b in ((6, 9), (12, 15), (15, 18), (18, 22)):
        T = Table(E, side=lambda e: 0 if 9 <= e['h'] < 12 else 1 if a <= e['h'] < b else None)
        show('  %d to %d h (second number) against 9 to 12 h' % (a, b), T, big(T), rng)

def mean_log(E, rng, kinds):
    T = Table([e for e in E if e['kind'] in kinds], key=lambda e: (e['day'], e['firm'], e['kind'])); x = np.log([e['n'] for e, _, _ in T.rows])
    d = np.bincount(T.i, x*(T.b == 1), T.k)/T.m[1]-np.bincount(T.i, x*(T.b == 0), T.k)/T.m[0]; w = T.m[0]*T.m[1]/(T.m[0]+T.m[1])
    weeks = np.unique(T.week); j = np.searchsorted(weeks, T.week); W = draw(weeks, rng, BOOT); v = (W @ np.bincount(j, d*w))/(W @ np.bincount(j, w))
    print('%-62s %5.2f (%.2f to %.2f) | %4d strata' % ('  %s: mean size after 14:00 / before noon' % ' and '.join(kinds), math.exp((d*w).sum()/w.sum()), *np.exp(ends(v)), T.k))

def nearest(E):
    """For each main stratum: least distance between a morning and an afternoon meeting, and could one group have made it (6 km/h + 3 km)?"""
    G = C.defaultdict(lambda: ([], []))
    for e in E:
        if half(e) is not None: G[e['day'], e['firm']][half(e)].append(e)
    out = {}
    for k, (a, b) in G.items():
        if a and b: out[k] = min(km(x['p'], y['p']) for x in a for y in b), any(km(x['p'], y['p']) <= 3+6*(y['h']-x['h']) for x in a for y in b)
    return out

def second_look(G, rng, y=None, b=None, boot=BOOT):
    """The reading of a yes. True if the days with one half only show the rise too (whole range above 1)."""
    R = fresh(G) if not isinstance(G, Table) else G; y = big(R) if y is None else y; weeks = np.unique(R.week)
    a = R.weekly(y, weeks, b); v = ratio(*a, draw(weeks, rng, boot)); return ratio(*a), *ends(v)

def whole(name, E, rng):
    G = [e for e in E if e['kind'] == 'sperm']; share = np.mean([e['n'] >= BIG for e in G]); size = limits_of_size(E, share)
    S = Table(G); y = big(S); K, z = control(E, size); r, v = judge(S, y, K, z, rng)
    e = {k: math.exp(x) for k, x in r.items()}
    print('\n== %s\nMAIN odds of %d or more, after 14:00 against before noon, same date and firm: %.2f (%.2f to %.2f)' % (name, BIG, e['est'], e['lo'], e['hi']))
    print('control, Risso\'s and common dolphins, sizes %s: %.2f (%.2f to %.2f); sperm whales / control, 5%% point %.2f' % ({k: size[k] for k in CONTROL}, e['con'], e['clo'], e['chi'], e['gap']))
    print('lowest without one firm, month, year or island group: %.2f\nANSWER: %s' % (e['alone'], v))
    q = second_look(G, rng); print('days with one half only: %.2f (%.2f to %.2f)' % tuple(map(math.exp, q)))
    if v == 'YES': print('READING:', 'BY THE HOUR' if q[1] > 0 else 'BOATS THAT GO BACK TO THE BIG GROUP NOT EXCLUDED')
    print()
    show('main', S, y, rng); show('control', K, z, rng)
    return G, S, y, size

def score(E, F, ships, stated, rehearse=None):
    rng = np.random.default_rng(SEED)
    if rehearse:            # every number and state dealt out again at random within its species: tests the program, shows nothing
        for X in (E, F):
            for kind in NAMES.values():
                v = [e for e in X if e['kind'] == kind]; o = rehearse.permutation(len(v)); w = [{q: v[j][q] for q in ('n', 'adult', 'calf', 'state', 'min')} for j in o]
                for e, q in zip(v, w): e.update(q)
    G, S, y, size = whole('MONICET', E, rng)
    rank = {'firm '+f: 'firm no. %d' % (i+1) for i, (f, _) in enumerate(C.Counter(k[1] for k in S.keys).most_common())}   # firms are not named
    out = [(v, rank.get(n, n)) for v, n in one_out(S, y, name=True)]; print('without one: lowest', [(n, round(math.exp(v), 2)) for v, n in out[:4]], 'highest', [(n, round(math.exp(v), 2)) for v, n in out[-3:]])
    print('\nplanned side rows, no part in the answer')
    sub = lambda f: [e for e in G if f(e)]
    def row(name, E, least=BIG, **k): T = Table(E, **k); show(name, T, big(T, least), rng)
    row('date and island group, all firms', G, key=lambda e: (e['day'], e['isl'])); row('date only', G, key=lambda e: (e['day'],))
    N = mirror(G); show('MIRROR afternoon against the NEXT morning, same firm', N, big(N), rng)
    for q in (2, 3, 5, 6, 8): row('%d or more whales' % q, G, q)
    A = [dict(e, n=e['adult']) for e in G if e['adult']]; row('4 or more ADULTS, where adults were counted', A)
    row('4 or more against 2 and 3, lone whales left out', sub(lambda e: e['n'] > 1))
    top = {}
    for e in sorted(G, key=lambda e: (e['trip'], -e['n'], e['t'])): top.setdefault((e['trip'], half(e)), e)
    row('largest meeting of each trip', list(top.values()))
    first = {}
    for e in sorted(G, key=lambda e: e['t']): first.setdefault((e['trip'],), e)
    row('first meeting of each trip', list(first.values()))
    near = nearest(G)
    row('one group could have made both meetings', sub(lambda e: near.get((e['day'], e['firm']), (0, None))[1] is True)); row('no group could have made both', sub(lambda e: near.get((e['day'], e['firm']), (0, None))[1] is False))
    row('nearest two meetings under 5 km', sub(lambda e: near.get((e['day'], e['firm']), (99, 0))[0] < 5)); row('nearest two meetings 5 km or more', sub(lambda e: near.get((e['day'], e['firm']), (0, 0))[0] >= 5))
    other = C.defaultdict(lambda: [set(), set()])
    for e in G:
        if half(e) is not None: other[e['day'], e['isl']][half(e)].add(e['firm'])
    row('different firms only', [e for e in G if half(e) is not None and e['firm'] not in other[e['day'], e['isl']][1-half(e)]], key=lambda e: (e['day'], e['isl']))
    row('same sea (Beaufort 0-1, 2, 3, 4+)', sub(lambda e: e['sea'] is not None), key=lambda e: (e['day'], e['firm'], min(max(e['sea'], 1), 4)))
    row('same visibility class', sub(lambda e: e['view']), key=lambda e: (e['day'], e['firm'], e['view']))
    row('meetings of 10 minutes or more', sub(lambda e: e['min'] is not None and e['min'] >= 10)); row('no calf noted', sub(lambda e: not e['calf']))
    row('2009 to 2016', sub(lambda e: e['t'].year <= 2016)); row('2017 to 2020', sub(lambda e: e['t'].year >= 2017))
    for i in ('Sao Miguel', 'Pico and Faial', 'Terceira'): row(i, sub(lambda e: e['isl'] == i))
    row('July and August', sub(lambda e: e['t'].month in (7, 8))); row('other months', sub(lambda e: e['t'].month not in (7, 8)))
    print('three-hour blocks, same date and firm'); blocks(G, rng)
    T = Table(sub(lambda e: len(e['state']) == 1)); show('words: resting or socialising', T, np.array([bool(e['state'] & {'resting', 'socialising'}) for e, _, _ in T.rows], float), rng)
    for kind in ('risso', 'common', 'bottlenose', 'spotted'): T = Table([e for e in E if e['kind'] == kind]); show('%s dolphins, %d or more' % (kind, size[kind]), T, big(T, size[kind]), rng)
    mean_log(E, rng, ('sperm',)); mean_log(E, rng, CONTROL)
    m = [[e['min'] for e, b, _ in S.rows if b == q and e['min'] is not None] for q in (0, 1)]
    print('minutes of a meeting, median: %.0f before noon (%d), %.0f after 14:00 (%d)' % (np.median(m[0]), len(m[0]), np.median(m[1]), len(m[1])))
    per = [[C.Counter(e['trip'] for e, b, _ in S.rows if b == q)] for q in (0, 1)]; print('meetings a trip: %.2f before noon, %.2f after 14:00' % tuple(np.mean(list(p[0].values())) for p in per))
    H, SF, yF, _ = whole('SECOND TABLE, one firm off Sao Miguel, 2008 to 2018', F, rng); N = mirror(H); show('afternoon against the next morning', N, big(N), rng); blocks(H, rng)
    keys = {r['gbif_dataset'] for r in csv.DictReader(open(stated, encoding='utf-8'))}; X, seen = [], set()
    for line in open(ships, encoding='utf-8'):
        r = json.loads(line)
        if r['ds'] not in keys or 'T' not in r['t'] or not r['n']: continue
        t = D.datetime.fromisoformat(r['t'][:16])-D.timedelta(hours=4*r['ds'].startswith('e5de46e1')); k = r['ds'], t, r['lat'], r['lon']
        if 5 <= t.hour <= 21 and k not in seen: seen.add(k); X.append(dict(kind='sperm', n=int(r['n']), t=t, h=t.hour+t.minute/60, day=t.date().toordinal(), firm=r['ds']))
    if rehearse:
        for e, n in zip(X, rehearse.permutation([e['n'] for e in X])): e['n'] = int(n)
    T = Table(X); print('\n== SHIP SURVEYS, no answer planned'); show('4 or more, same survey and date', T, big(T), rng); print('surveys', len({k[1] for k in T.keys}))

def dominica(photos, program):
    """T-2543's table in this study's halves: 20-minute steps from 9 to 12 h against 14 h and later, same date."""
    import importlib.util
    s = importlib.util.spec_from_file_location('afternoon', program); A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
    days = A.load(photos); rng = np.random.default_rng(SEED); st = A.steps(days)
    for c in st:
        lo, hi = c['clock']*3600-600, c['clock']*3600+600; on = [v[2] for v in days[c['day']]['clusters'].values() if v[0] < hi and v[1] >= lo]
        c.update(top=max(on, default=0), all=sum(on), t=None, h=c['clock'])
    for name, key in (('largest cluster in the step', 'top'), ('all adults around the boat in the step', 'all')):
        for lab, hrs in (('9 to 12 h', 9), ('all before 12 h', 0)):
            for by, k in (('same date', lambda c: (c['day'],)), ('same year', lambda c: (c['year'],))):
                X = [dict(c, n=c[key]) for c in st if c[key] and c['clock'] >= hrs]
                T = Table(X, key=k)
                if by == 'same date': show('%s, 4 or more; after 14 h against %s, %s' % (name, lab, by), T, big(T), rng)
                else: up, down = T.parts(big(T)); print('%-62s %5.2f' % ('   the same, whole years side by side', math.exp(ratio(up, down))))

if __name__ == '__main__':
    what, a = sys.argv[1], sys.argv[2:]
    if what == 'dominica': dominica(*a); sys.exit()
    lost, lostF = C.Counter(), C.Counter(); E = monicet(a[0], lost); F = futurismo(a[1], lostF, E)
    if what == 'supply': supply(E, F, lost, lostF)
    if what == 'trials': trials(E, F, int(a[2]), int(a[3]))
    if what == 'score': score(E, F, a[2], a[3])
    if what == 'rehearse': score(E, F, a[2], a[3], np.random.default_rng(7))
