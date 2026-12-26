"""Review check of T-2842. Written from the text of plan.md by a second agent; shares no code with hours.py, after.py or recount.py.
(The reviewer had read hours.py before writing this. The Dominica block uses the loader of T-2543.)  Needs numpy.

  python3 -I check.py MONICET FUTURISMO PHOTOS.xlsx AFTERNOON.py
"""
import csv, datetime as dt, importlib.util, math, sys
from collections import Counter, defaultdict
import numpy as np

SPECIES = {'Physeter macrocephalus': 'Pm', 'Grampus griseus': 'Gg', 'Delphinus delphis': 'Dd',
           'Tursiops truncatus': 'Tt', 'Stenella frontalis': 'Sf'}
RNG = np.random.default_rng(842)
DRAWS = 4000


def table(path):
    with open(path, encoding='utf-8', newline='') as f:
        head = f.readline().rstrip('\r\n').split('\t')
        for line in f:
            yield dict(zip(head, line.rstrip('\r\n').split('\t')))


def metres(a, b):
    la = math.radians((a[0] + b[0]) / 2)
    return 6371000 * math.hypot(math.radians(a[0] - b[0]), math.radians(a[1] - b[1]) * math.cos(la))


def last_sunday(y, m):
    d = dt.date(y, m, 31)
    return d - dt.timedelta(days=(d.weekday() + 1) % 7)


def equation_of_time(date):
    b = 2 * math.pi * (date.timetuple().tm_yday - 81) / 364
    return (9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)) / 60


def sun_azores(t, lon):
    """Legal time of the Azores (UTC in summer, UTC-1 in winter) to time by the sun, 12 = sun highest."""
    summer = last_sunday(t.year, 3) <= t.date() < last_sunday(t.year, 10)
    return t.hour + t.minute / 60 + (0 if summer else 1) + lon / 15 + equation_of_time(t.date())


def clean(meet):
    keep, near, lost = [], defaultdict(list), Counter()
    for m in sorted(meet, key=lambda m: (m['t'] or dt.datetime.min, m['id'])):
        if not m['n']: lost[m['sp'], 'no number'] += 1; continue
        if m['t'] is None or m['pos'] is None: lost[m['sp'], 'no time or place'] += 1; continue
        if not 6 <= m['t'].hour < 22: lost[m['sp'], 'night clock'] += 1; continue
        k = m['sp'], m['firm'], m['t'].date()
        if any((m['t'] - o['t']).total_seconds() <= 180 and metres(m['pos'], o['pos']) < 100 for o in near[k]):
            lost[m['sp'], 'twice'] += 1; continue
        m['h'] = m['t'].hour + m['t'].minute / 60; m['sun'] = sun_azores(m['t'], m['pos'][1])
        near[k].append(m); keep.append(m)
    return keep, lost


def when(s):
    s = s.split('/')[0]
    return dt.datetime.strptime(s[:16], '%Y-%m-%dT%H:%M') if 'T' in s else None


def place(e):
    return (float(e['decimalLatitude']), float(e['decimalLongitude'])) if e['decimalLatitude'] else None


def load_monicet(d):
    events = {e['eventID']: e for e in table(d + '/event.txt')}
    who, meet = {}, {}
    for o in table(d + '/occurrence.txt'):
        sp = SPECIES.get(o['scientificName'])
        if not sp or o['occurrenceStatus'] != 'present': continue
        who[o['occurrenceID']] = (o['eventID'], sp); e = events[o['eventID']]
        meet.setdefault((o['eventID'], sp), dict(id=o['eventID'], sp=sp, firm=o['recordedBy'], trip=e['parentEventID'],
                        t=when(e['eventDate']), pos=place(e), n=0, adult=0, words=set()))
    age, num = {}, {}
    for m in table(d + '/extendedmeasurementorfact.txt'):
        o = m['occurrenceID']
        if o not in who: continue
        if m['measurementType'] == 'life stage': age[o] = m['measurementValue']
        elif m['measurementType'].startswith('count'): num[o] = int(m['measurementValue'])
        elif m['measurementType'] == 'behavior': meet[who[o]]['words'].add(m['measurementValue'])
    for o, v in num.items():
        if o not in age: meet[who[o]]['n'] = v
        elif age[o] == 'adult': meet[who[o]]['adult'] = v
    return clean(meet.values())


def load_futurismo(d, first):
    events = {e['eventID']: e for e in table(d + '/event.txt')}
    rows, who = defaultdict(list), {}
    for o in table(d + '/occurrence.txt'):
        sp = SPECIES.get(o['scientificName'])
        if sp and o['occurrenceStatus'] == 'present':
            rows[o['eventID'], sp].append(o); who[o['occurrenceID']] = (o['eventID'], sp)

    def low(q):
        a = q.split('-')[0]
        return int(a) if q != '1-30' and a.isdigit() else 0
    meet = {}
    for (i, sp), v in rows.items():
        total = [low(o['organismQuantity']) for o in v if not o['lifeStage'] and not o['sex']]
        part = [low(o['organismQuantity']) for o in v if (o['lifeStage'] or o['sex']) and o['lifeStage'] != 'calf']
        meet[i, sp] = dict(id=i, sp=sp, firm='F', trip=i.split(':')[0], t=when(events[i]['eventDate']), pos=place(events[i]),
                           n=max(total, default=0) or sum(part), adult=0, words=set())
    for m in table(d + '/extendedmeasurementorfact.txt'):
        if m['measurementType'] == 'behavior' and m['occurrenceID'] in who:
            meet[who[m['occurrenceID']]]['words'] |= {w.strip().lower() for w in m['measurementValue'].split('|') if w.strip()}
    kept, lost = clean(meet.values()); twin = defaultdict(list); out = []
    for m in first:
        if m['firm'].startswith('Futurismo'): twin[m['sp'], m['t'].date()].append(m)
    for m in kept:
        if any(abs((m['t'] - o['t']).total_seconds()) <= 600 and metres(m['pos'], o['pos']) < 2000 for o in twin[m['sp'], m['t'].date()]):
            lost[m['sp'], 'in first table'] += 1
        else: out.append(m)
    return out, lost


def halves(clock='h', noon=12, late=14, early=0, end=24):
    def f(m):
        x = m[clock]
        return 0 if early <= x < noon else 1 if late <= x < end else None
    return f


class MH:
    """Pairs -> per-week sums for the Mantel-Haenszel odds ratio and ratio of shares."""
    def __init__(s, meet, hit, side=None, key=None, block=None):
        side = side or halves(); key = key or (lambda m: (m['t'].date(), m['firm'], m['sp']))
        block = block or (lambda m: m['t'].date().toordinal() - m['t'].weekday())
        g = defaultdict(lambda: [[], [], None])
        for m in meet:
            b = side(m)
            if b is None: continue
            k = key(m); g[k][b].append(bool(hit(m)))
            if g[k][2] is None: g[k][2] = block(m)
        s.pairs = {k: v for k, v in g.items() if v[0] and v[1]}
        w = defaultdict(lambda: np.zeros(4)); s.count = [0, 0, 0, 0]
        for am, pm, wk in s.pairs.values():
            a, n1, c, n0 = sum(pm), len(pm), sum(am), len(am); n = n1 + n0
            w[wk] += (a * (n0 - c) / n, c * (n1 - a) / n, a * n0 / n, c * n1 / n)
            for i, x in enumerate((c, n0, a, n1)): s.count[i] += x
        s.week = w

    def odds(s): x = sum(s.week.values()); return x[0] / x[1]
    def share(s): x = sum(s.week.values()); return x[2] / x[3]

    def draws(s, weeks=None, W=None, share=False):
        weeks = weeks or sorted(s.week); W = RNG.multinomial(len(weeks), np.full(len(weeks), 1 / len(weeks)), DRAWS) if W is None else W
        x = W @ np.array([s.week[k] if k in s.week else np.zeros(4) for k in weeks]); i = 2 if share else 0
        with np.errstate(all='ignore'): return x[:, i] / x[:, i + 1]

    def line(s, name, share=False):
        lo, hi = np.nanpercentile(s.draws(share=share), (2.5, 97.5)); c = s.count
        print('%-66s %.2f (%.2f to %.2f) | %4d pairs %3d blocks drawn | %d/%d and %d/%d' % (
            name, s.share() if share else s.odds(), lo, hi, len(s.pairs), len(s.week), *c))
        return hi


def main(mon, fut, photos, prog):
    M, lostM = load_monicet(mon); F, lostF = load_futurismo(fut, M)
    pm = [m for m in M if m['sp'] == 'Pm']; fm = [m for m in F if m['sp'] == 'Pm']; four = lambda m: m['n'] >= 4
    print('1. COUNTS'); print('MONICET left', len(pm), {k[1]: v for k, v in lostM.items() if k[0] == 'Pm'}, 'four or more %.3f' % np.mean([four(m) for m in pm]))
    print('second table left', len(fm), {k[1]: v for k, v in lostF.items() if k[0] == 'Pm'})
    print('\n2. MAIN ROWS'); S = MH(pm, four); S.line('MONICET, four or more, odds'); S.line('   the same as a ratio of shares', share=True)
    S2 = MH(fm, four); S2.line('second table, odds')
    for name, X, lim in (('MONICET', M, dict(Gg=24, Dd=70)), ('second table', F, dict(Gg=30, Dd=80))):
        MH([m for m in X if m['sp'] in lim], lambda m: m['n'] >= lim[m['sp']]).line('control, ' + name)
    by = defaultdict(set)
    for m in pm: by[m['t'].date(), m['firm']].add(0 if m['h'] < 12 else 1 if m['h'] >= 14 else 2)
    one = [m for m in pm if len(by[m['t'].date(), m['firm']]) == 1]; month = lambda m: (m['t'].year, m['t'].month, m['firm'])
    MH(one, four, key=month, block=lambda m: (m['t'].year, m['t'].month)).line('days with one half only')
    MH(pm, four, key=lambda m: (m['t'].date() - dt.timedelta(days=m['h'] < 12), m['firm'])).line('afternoon against the next morning')
    for a, b in ((12, 15), (15, 18)): MH(pm, four, side=lambda m: 0 if 9 <= m['h'] < 12 else 1 if a <= m['h'] < b else None).line('%d to %d h against 9 to 12 h' % (a, b))
    MH([m for m in pm if m['adult']], lambda m: m['adult'] >= 4).line('four or more adults, odds')

    print('\n3. HOW FIRM IS THE UPPER END 1.39 (a NO needs it below 1.5)')
    firms = Counter(k[1] for k in S.pairs).most_common(); hi = []
    for i, (f, _) in enumerate(firms[:7]): hi.append((MH([m for m in pm if m['firm'] != f], four).line('   without firm no. %d' % (i + 1))))
    isl = lambda m: 'Sao Miguel' if m['pos'][1] > -26.4 else 'Terceira' if m['pos'][1] > -27.7 else 'Pico and Faial'
    for g in ('Sao Miguel', 'Pico and Faial'): hi.append(MH([m for m in pm if isl(m) != g], four).line('   without ' + g))
    for q in range(5, 10): hi.append(MH([m for m in pm if m['t'].month != q], four).line('   without month %d' % q))
    for q in range(2009, 2021): hi.append(MH([m for m in pm if m['t'].year != q], four).line('   without %d' % q))
    print('   leave-one-out rows whose upper end is 1.5 or more: %d of %d' % (sum(h >= 1.5 for h in hi), len(hi)))
    MH(pm, four, block=lambda m: m['t'].date()).line('whole dates drawn instead of weeks')
    MH(pm, four, block=lambda m: (m['t'].year, m['t'].month)).line('whole months drawn')
    MH(pm, four, block=lambda m: m['firm']).line('whole firms drawn')
    print('if afternoon crews had written down only a part f of the whales, 60 tries each')
    for f in (.98, .97, .96, .95, .94, .93):
        r = []
        for _ in range(60):
            new = {}
            for m in pm: x = m['n'] / f; new[m['id']] = math.floor(x) + (RNG.random() < x - math.floor(x)) if m['h'] >= 14 else m['n']
            T = MH(pm, lambda m: new[m['id']] >= 4); r.append((T.odds(), np.percentile(T.draws(), 97.5)))
        print('   f %.2f: %.2f, upper end %.2f, tries with upper end 1.5 or more %d of 60' % (f, *np.mean(r, 0), sum(x[1] >= 1.5 for x in r)))

    print('\n4. ARE PLACE AND TRIP THE SAME ON BOTH SIDES?')
    P = defaultdict(lambda: ([], []))
    for m in pm:
        b = halves()(m)
        if b is not None: P[m['t'].date(), m['firm']][b].append(m)
    P = [v for v in P.values() if v[0] and v[1]]
    mean = lambda v: (np.mean([m['pos'][0] for m in v]), np.mean([m['pos'][1] for m in v]))
    d = [metres(mean(a), mean(b)) / 1000 for a, b in P]
    print('distance between the mean place of the morning and of the afternoon, km: quarter %.1f, median %.1f, three quarters %.1f' % tuple(np.percentile(d, (25, 50, 75))))
    print('pairs in which one trip has meetings in both halves: %d of %d' % (sum(bool({m['trip'] for m in a} & {m['trip'] for m in b}) for a, b in P), len(P)))

    print('\n5. CLOCK AND SUN. The sun is highest at which legal time?')
    used = [m for a, b in P for m in a + b]
    print('Azores, meetings of the main pairs: median %.2f h legal' % np.median([12 + m['h'] - m['sun'] for m in used]))
    for lab, q in (('before 12:00', 0), ('after 14:00', 1)):
        print('   %s legal is, by the sun, 5%% to 95%%: %.1f to %.1f h, median %.1f' % ((lab,) + tuple(np.percentile([m['sun'] for m in used if halves()(m) == q], (5, 95, 50)))))
    late = [m for m in used if halves()(m) == 1]
    print('   of %d meetings after 14:00 legal, %d lie before 15 h by the sun, %d at 15 h or later, %d at 16 h or later' % (len(late), sum(m['sun'] < 15 for m in late), sum(m['sun'] >= 15 for m in late), sum(m['sun'] >= 16 for m in late)))
    MH(pm, four, side=halves('sun', 12, 14)).line('MONICET, before 12 against 14 and later BY THE SUN')
    MH(pm, four, side=halves('sun', 12, 12)).line('MONICET, before against after the highest sun')
    for a, b in ((9, 12), (12, 15), (15, 18)): MH(pm, four, side=lambda m: 0 if 6 <= m['sun'] < 9 else 1 if a <= m['sun'] < b else None).line('   %d to %d h against 6 to 9 h, by the sun' % (a, b))
    MH(pm, four, side=lambda m: 0 if 9 <= m['sun'] < 12 else 1 if 15 <= m['sun'] < 18 else None).line('   15 to 18 h against 9 to 12 h, by the sun')
    MH(fm, four, side=halves('sun', 12, 14)).line('second table, before 12 against 14 and later by the sun')

    print('\n6. DOMINICA, WHAT THE LEAD WOULD LOOK LIKE: all rows, and with hours matched by the sun')
    spec = importlib.util.spec_from_file_location('afternoon', prog); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
    days = A.load(photos); X = []
    for c in A.steps(days):
        date = dt.date(1899, 12, 30) + dt.timedelta(days=int(c['day'])); s = c['clock'] * 3600
        on = [v[2] for v in days[c['day']]['clusters'].values() if v[0] < s + 600 and v[1] >= s - 600]
        X.append(dict(t=dt.datetime.combine(date, dt.time()), firm=c['year'], sp='', h=c['clock'], sun=c['clock'] + 4 - 61.5 / 15 + equation_of_time(date), top=max(on, default=0), all=sum(on)))
    print('sun highest at %.2f h legal (median)' % np.median([12 + x['h'] - x['sun'] for x in X]))
    lo, up = np.percentile([m['sun'] for m in used if halves()(m) == 0], (2.5, 97.5)); lo2, up2 = np.percentile([m['sun'] for m in late], (2.5, 97.5))
    print('matched halves by the sun: %.1f to %.1f h against %.1f to %.1f h' % (lo, up, lo2, up2))
    for what, lab in (('top', 'largest cluster'), ('all', 'all adults around the boat')):
        Y = [x for x in X if x[what]]; hit = lambda m: m[what] >= 4; year = lambda m: m['firm']
        MH(Y, hit, side=halves('h', 12, 14, early=9)).line(lab + ', as in the plan, same date')
        MH(Y, hit, side=halves('h', 12, 14, early=9), key=year, block=year).line(lab + ', the same, whole years')
        MH(Y, hit, side=halves('sun', up, lo2, early=lo, end=up2)).line(lab + ', matched by the sun, same date')
        MH(Y, hit, side=halves('sun', up, lo2, early=lo, end=up2), key=year, block=year).line(lab + ', matched by the sun, whole years')

    print('\n7. THE WORDS. Odds and shares are not the same')
    rest = lambda m: bool(m['words'] & {'resting', 'socialising'})
    for name, X, f in (('MONICET', M, lambda m: len(m['words']) == 1), ('second table', F, lambda m: m['words'])):
        for sp in ('Pm', 'Dd', 'Gg', 'Tt', 'Sf'):
            if name != 'MONICET' and sp not in ('Pm', 'Dd'): continue
            T = MH([m for m in X if m['sp'] == sp and f(m)], rest); T.line('%s, %s, odds' % (name, sp)); T.line('   ratio of shares', share=True)
    W = [m for m in pm if len(m['words']) == 1]
    for w in ('resting', 'socialising'): MH(W, lambda m: w in m['words']).line('MONICET, Pm, %s alone, odds' % w)
    V = [m for m in fm if m['words']]
    for w in ('resting', 'socialising', 'logging'): MH(V, lambda m: w in m['words']).line('second table, Pm, %s named, odds' % w)
    MH(V, lambda m: bool(m['words'] & {'resting', 'socialising', 'logging'})).line('second table, Pm, resting, socialising or logging, odds')

    MH([m for m in pm if m['adult']], lambda m: m['adult'] >= 4).line('MONICET, four or more adults, ratio of shares', share=True)


if __name__ == '__main__': main(*sys.argv[1:5])
