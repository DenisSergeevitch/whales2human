"""Checks chosen AFTER the score. They explain the result and decide nothing.

    python3 -I after.py presence.xlsx > after.txt"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score

table, _ = score.read(sys.argv[1])
c = score.lay_out(table, score.MAIN)
rng = np.random.default_rng(score.SEED)
NAME = {0: 'day and night', 1: 'midnight sun', 2: 'polar night'}
show = lambda r: ('%.2f (%.2f to %.2f), p = %.3f, %d days, %d blocks' % (r['odds ratio'], r['low'], r['high'], r['p'],
                  r['days that count'], r['blocks that count'])) if 'odds ratio' in r else 'abstain, %d blocks' % r.get('blocks that count', 0)


def even(q, inside):
    """Heard hours inside, and the number due if every date's heard hours were spread evenly over its recorded hours."""
    d = np.unique(q['deployment'] * 10 ** 6 + q['day'], return_inverse=True)[1]
    share = np.bincount(d, inside.astype(float)) / np.bincount(d)
    return int(q['heard'][inside].sum()), float((np.bincount(d, q['heard']) * share).sum())


def halves(q):
    """The two sums of the odds ratio for each block, as in score.odds."""
    x, into = q['heard'] > 0, (q['solar'] >= 6) & (q['solar'] < 18)
    _, at, d = np.unique(q['deployment'] * 10 ** 6 + q['day'], return_index=True, return_inverse=True)
    a, b, e, f = (np.bincount(d, w.astype(float)) for w in (into & x, into & ~x, ~into & x, ~into & ~x))
    k = score.blocks_of(q)[at]
    A, B = np.bincount(k, a * f / (a + b + e + f)), np.bincount(k, b * e / (a + b + e + f))
    return A[A + B > 0], B[A + B > 0]


print('1. Daylight by count, by rate and by date, day and night season')
q = score.pick(c, c['season'] == 0)
up = q['height'] > 0
print('   heard with the sun up %d of %d hours heard (%.1f%%); recorded with the sun up %d of %d (%.1f%%)' % (
    q['heard'][up].sum(), q['heard'].sum(), 100 * q['heard'][up].sum() / q['heard'].sum(), up.sum(), len(up), 100 * up.mean()))
print('   heard in %.1f%% of sunlit hours and %.1f%% of the others' % (100 * q['heard'][up].mean(), 100 * q['heard'][~up].mean()))
print('   with the sun up %d, due if each date were even round the clock %.0f' % even(q, up))
print('   noon half %d, due %.0f' % even(q, (q['solar'] >= 6) & (q['solar'] < 18)))

print('2. Autumn by half month: hours heard, noon half and midnight half, days with weight')
date = np.datetime64('1899-12-30', 'D') + q['day'].astype('timedelta64[D]')
half = np.array(['%s-%s' % (str(x)[:7], 'a' if int(str(x)[8:]) < 16 else 'b') for x in np.unique(date)])[np.unique(date, return_inverse=True)[1]]
noon = (q['solar'] >= 6) & (q['solar'] < 18)
for m in np.unique(half):
    k = half == m
    if q['heard'][k].sum():
        r = score.odds(score.pick(q, k))
        print('   %s: %3d and %3d of %3d and %3d recorded; sun up %.0f%% of the time; %d days' % (
            m, q['heard'][k & noon].sum(), q['heard'][k & ~noon].sum(), (k & noon).sum(), (k & ~noon).sum(), 100 * up[k].mean(), r['days that count']))

print('3. How firm is the reversal?')
for s in (0, 1, 2):
    A, B = halves(score.pick(c, c['season'] == s))
    seen = abs(np.log(A.sum() / B.sum()))
    turn = rng.random((99999, len(A))) < .5
    P, Q = np.where(turn, A, B).sum(1), np.where(turn, B, A).sum(1)
    print('   %s: noon and midnight swapped at random in each block, p = %.3f; blocks with fewer / more around noon %d / %d'
          % (NAME[s], (1 + (np.abs(np.log(P / Q)) >= seen - 1e-12).sum()) / 100000, (A < B).sum(), (A > B).sum()))
t = q['utc'][q['heard'] > 0]
visit = np.zeros(len(q['utc']), int)
starts = t[np.concatenate([[True], np.diff(t) > 24])]
visit = np.searchsorted(starts, q['utc'], 'right')
out = []
for v in np.unique(visit[q['heard'] > 0]):
    k = ~((visit == v) & (q['heard'] > 0))
    w = {a: b.copy() for a, b in q.items()}
    w['heard'][~k] = 0
    out.append((score.odds(w), int((~k).sum()), str(np.datetime64('1899-12-30T00') + np.timedelta64(int(starts[v - 1]), 'h'))))
out.sort(key=lambda r: r[0]['odds ratio'])
print('   leaving out one visit of %d (heard hours of the visit set to not heard):' % len(out))
for r, n, day in (out[0], out[-1]):
    print('      without the visit from %s, %d hours: %s' % (day, n, show(r)))
print('      highest upper end %.3f; visits with more than 24 heard hours %d' % (max(r[0]['high'] for r in out), sum(n > 24 for _, n, _ in out)))

print('4. All seasons and sites together, noon half against midnight half')
for site in score.SITES:
    w = score.lay_out(table, site)
    for s in (0, 1, 2):
        print('   %s, %s: %s' % (site, NAME[s], show(score.odds(score.pick(w, w['season'] == s)))))
print('   Eastern Fram Strait, whole record:', show(score.odds(c)))

print('5. The class "night" of the paper, opened after the score: figure 6 shows 11% night, 39% twilight, 50% day at Eastern Fram Strait')
print('   and 11%, 59%, 30% at Atwain (read from the picture). The text gives -24 degrees as the limit of night.')
for site in (score.MAIN, 'Atwain'):
    w = score.lay_out(table, site)
    w = score.pick(w, w['season'] == 0)
    x, e = w['heard'] > 0, w['height']
    for limit in (-24, -18, -12):
        print('   %s, below %d: %d of %d heard hours (%.0f%%), %.1f%% of recorded hours; due if each date were even %.0f; sun up %.0f%%' % (
            site, limit, (e[x] < limit).sum(), x.sum(), 100 * (e[x] < limit).mean(), 100 * (e < limit).mean(), even(w, e < limit)[1],
            100 * (e[x] > 0).mean()))

print('6. The clock at Eastern Fram Strait, solar time, three hours at a time: hours heard, and due if each date were even round the clock')
for name, code in (('day and night', 0), ('polar night', 2), ('midnight sun', 1)):
    w = score.lay_out(table, score.MAIN)
    w = score.pick(w, w['season'] == code)
    for years, part in (('both', w), ('first', score.pick(w, w['deployment'] == 0)), ('second', score.pick(w, w['deployment'] == 1))):
        if years != 'both' and code:
            continue
        cells = []
        for start in range(0, 24, 3):
            inside = (part['solar'] >= start) & (part['solar'] < start + 3)
            cells.append('%d-%d h %d (%.0f)' % (start, start + 3, part['heard'][inside].sum(), even(part, inside)[1]))
        print('   %s, %s: %s' % (name, dict(both='both recorder-years', first='first', second='second')[years], ' · '.join(cells)))

print('7. Asked for by the critic')
q = score.pick(c, c['season'] == 0)
A, B = [], []
for v in np.unique(visit[q['heard'] > 0]):                  # one visit instead of four days as the unit
    days = np.unique(q['deployment'][(visit == v) & (q['heard'] > 0)] * 10 ** 6 + q['day'][(visit == v) & (q['heard'] > 0)])
    k = np.isin(q['deployment'] * 10 ** 6 + q['day'], days)
    a, b = halves(score.pick(q, k))
    A.append(a.sum()), B.append(b.sum())
A, B = np.array(A), np.array(B)
A, B = A[A + B > 0], B[A + B > 0]
u, w = A / A.sum() - B / B.sum(), A + B
g, se, free = np.log(A.sum() / B.sum()), np.sqrt((u ** 2).sum() * len(A) / (len(A) - 1)), w.sum() ** 2 / (w ** 2).sum() - 1
t = score.student.ppf(.975, free)
print('   whole visits as units: %.2f (%.2f to %.2f), p = %.3f, %d visits with weight, %.1f degrees of freedom' % (
    np.exp(g), np.exp(g - t * se), np.exp(g + t * se), 2 * score.student.sf(abs(g) / se, free), len(A), free))
date = np.datetime64('1899-12-30', 'D') + q['day'].astype('timedelta64[D]')
month = date.astype('datetime64[M]')
print('   without September 2016: %s' % show(score.odds(score.pick(q, month != np.datetime64('2016-09')))))
print('   September 2016 alone: %s' % show(score.odds(score.pick(q, month == np.datetime64('2016-09')))))
late = date.astype('datetime64[M]').astype(int) % 12 >= 7
print('   sunlit share of the recorded hours, August to October only: %.1f%%; spring days without a heard hour: %d' % (
    100 * (q['height'][late] > 0).mean(), len(np.unique(q['day'][~late]))))
both = [(site, first, last) for site, first, last in (('Eastern_Fram_Strait', '2016-09-01', '2016-10-01'), ('Atwain', '2013-10-01', '2013-11-01'))]
found = [[v for k, v in table[s].items() if score.hour_of(f) <= k < score.hour_of(l)] for s, f, l in both]
print('   the two months the authors checked in full: %d and %d heard hours of %d and %d in the table; the authors found 623 of 1,464 by hand and give 64%% for the program' % (
    sum(found[0]), sum(found[1]), len(found[0]), len(found[1])))
print('   hypothetical, for the two counts only: if clicks were audible in as many hours of both halves and 64% of those hours were found in all,')
print('      %.1f%% found around noon and %.1f%% around midnight would give 318 and 400' % (64 * 318 / 359, 64 * 400 / 359))
print('   clock 1 hour behind UTC: %s' % show(score.odds(score.pick(*[(z := score.lay_out(table, score.MAIN, zone=-1)), z['season'] == 0]))))

print('8. Asked for by a review of the first version')
import second                                                # only for its rougher sun formula (Spencer)
EFS = score.SITES[score.MAIN]
q = score.pick(c, c['season'] == 0)
x, noon, up = q['heard'] > 0, (q['solar'] >= 6) & (q['solar'] < 18), q['height'] > 0
pooled = lambda i: (x & i).sum() * (~x & ~i).sum() / ((~x & i).sum() * (x & ~i).sum())
print('   counts alone, dates ignored: noon half against midnight half %.2f, sun up against sun down %.2f' % (pooled(noon), pooled(up)))
print('   sun up against sun down, same date: %s' % show(score.odds(q, inside=up)))
d = np.unique(q['deployment'] * 10 ** 6 + q['day'], return_inverse=True)[1]
h, n, first = np.bincount(d, x), np.bincount(d), np.bincount(d, noon.astype(float))
print('   eligible dates %d: no heard hour %d, every hour heard %d, some %d' % (len(h), (h == 0).sum(), (h == n).sum(), ((h > 0) & (h < n)).sum()))
gap = lambda g: np.cumsum(np.concatenate([[0], np.diff(q['utc'][x]) > g]))
print('   sequences of heard hours if a gap of more than 12, 24 or 48 hours ends one: %d, %d, %d' % tuple(gap(g).max() + 1 for g in (12, 24, 48)))
in_block = [len(np.unique(score.blocks_of(q)[x][gap(24) == s])) for s in np.unique(gap(24))]
print('   of the %d with 24 hours, %d cross a block border; the longest has %d heard hours and touches %d blocks' % (
    len(in_block), sum(k > 1 for k in in_block), np.bincount(gap(24)).max(), in_block[np.bincount(gap(24)).argmax()]))
for n_year, (a, b, _, _) in enumerate(EFS):
    print('   hours of recorder-year %d in the table: %d' % (n_year + 1, sum(score.hour_of(a) <= k < score.hour_of(b) + 24 for k in table[score.MAIN])))
print('   longest step between hours inside a run of the test: %d hour; hours of Atwain in the table: %d' % (
    max(np.diff(q['utc'][(q['deployment'] == a) & (q['run'] == b)]).max() for a, b in set(zip(q['deployment'], q['run']))), len(table['Atwain'])))
good = (score.dt.datetime(2018, 9, 9, 14, 54, 58) - score.EPOCH).total_seconds() / 3600        # PANGAEA 967551, metadata sheet
early = (q['deployment'] == 1) & (q['utc'] < good)
print('   without the %d hours (%d heard) before the good sound of the second recorder: %s' % (early.sum(), x[early].sum(), show(score.odds(score.pick(q, ~early)))))
exact, rough = score.sun, lambda hours: second.sun_spencer(np.asarray(hours, float) / 24)
for when in ('2016-09-22 14:21', '2017-03-20 10:29', '2018-09-23 01:54', '2019-03-20 21:58'):
    k = (score.dt.datetime.strptime(when, '%Y-%m-%d %H:%M') - score.EPOCH).total_seconds() / 3600
    print('   equinox %s, declination should be 0: score.py %.3f, rougher formula %.3f' % (when, exact([k])[0][0], rough([k])[0][0]))
score.sun = rough
w = score.lay_out(table, score.MAIN)
r = score.odds(score.pick(w, w['season'] == 0))
score.sun = exact
print('   with the rougher formula %d hours change season: %.3f (%.3f to %.5f), p = %.4f, %d days, %d blocks' % (
    (w['season'] != c['season']).sum(), r['odds ratio'], r['low'], r['high'], r['p'], r['days that count'], r['blocks that count']))
pN, pM = .64 * 318 / 359, .64 * 400 / 359                    # no measured rates: they only make the two counts equal
last = n - first
share = np.minimum(1, h / (first * pN + last * pM))          # share of hours with audible clicks on a date, the same in both halves
a, b = first * share * pN, last * share * pM
print('   if %.1f%% of the hours were found around noon and %.1f%% around midnight on every date: ratio within dates %.2f' % (
    100 * pN, 100 * pM, (a * (last - b) / n).sum() / ((first - a) * b / n).sum()))
print('   but then at most %.2f hours of a full day would be found on average, and %d dates with %d heard hours have more' % (
    12 * (pN + pM), (h > first * pN + last * pM).sum(), h[h > first * pN + last * pM].sum()))

print('9. Asked for by three agents that checked the repaired text')
for k in np.flatnonzero(n != 24):
    i = d == k
    print('   hours in the table on the eligible dates: %d of %d; the only short date is %s with %d hours (%d around noon), %d heard' % (
        len(x), 24 * len(n), (score.EPOCH + score.dt.timedelta(days=int(q['day'][i][0]))).date(), i.sum(), (i & noon).sum(), (i & x).sum()))
autumn = np.isin((np.datetime64('1899-12-30', 'D') + q['day'].astype('timedelta64[D]')).astype('datetime64[M]').astype(int) % 12, (7, 8, 9))
print('   autumn dates alone: %d of %d around noon, %d of %d around midnight; spring dates: %d and %d hours, %d heard' % (
    (x & noon & autumn).sum(), (noon & autumn).sum(), (x & ~noon & autumn).sum(), (~noon & autumn).sum(), (noon & ~autumn).sum(), (~noon & ~autumn).sum(), x[~autumn].sum()))
count = ((h > 0) & (h < n))[d]
print('   counts alone on the 74 dates that count, dates ignored: noon half against midnight half %.2f' % (
    (x & noon & count).sum() * (~x & ~noon & count).sum() / ((~x & noon & count).sum() * (x & ~noon & count).sum())))
blocks_of = score.blocks_of
for g in (12, 24, 48):                                       # whole sequences as units; two sequences on one date are joined
    s = gap(g)
    unit = np.arange(s.max() + 1)
    for k in np.unique(d[x]):
        on = np.unique(unit[s[d[x] == k]])
        unit[np.isin(unit, on)] = on[0]
    of_date = np.full(len(n), -1)
    of_date[d[x]] = unit[s]
    of_date[of_date < 0] = 10 ** 6 + np.flatnonzero(of_date < 0)
    score.blocks_of = lambda w, size=0: np.unique(of_date[d], return_inverse=True)[1]
    r = score.odds(q)
    score.blocks_of = blocks_of
    longest = np.bincount(s).argmax()
    t = q['utc'][x][s == longest]
    w = {a: b.copy() for a, b in q.items()}
    w['heard'][np.flatnonzero(x)[s == longest]] = 0
    print('   sequences ended by %d hours as units: %s' % (g, show(r).replace('blocks', 'units')))
    print('      the longest, %s to %s, holds %d of %d heard hours; without it %s' % (
        score.EPOCH + score.dt.timedelta(hours=int(t[0])), score.EPOCH + score.dt.timedelta(hours=int(t[-1])), len(t), x.sum(), show(score.odds(w))))
print('   all twelve ways to cut the day into two halves at a full hour of solar time, by the hour the first half starts:', ', '.join(
    '%d h %.2f' % (k, score.odds(q, inside=(q['solar'] - k) % 24 < 12)['odds ratio']) for k in range(12)))
share = h / (first * pN + last * pM)
b = np.minimum(last, last * share * pM)                      # what the midnight half has no room for goes to the noon half
a = h - b
print('   the same rates, but the 16 dates keep all their heard hours, split as near to that proportion as twelve hours in a half allow: ratio within dates %.2f' % (
    (a * (last - b) / n).sum() / ((first - a) * b / n).sum()))

if len(sys.argv) > 2:                       # one row per solar day of Eastern Fram Strait, enough to recompute the main number
    w = score.lay_out(table, score.MAIN)
    noon = (w['solar'] >= 6) & (w['solar'] < 18)
    key = np.unique(np.stack([w['deployment'], w['day']]), axis=1).T
    with open(sys.argv[2], 'w') as out:
        out.write('recorder_year,solar_day,season,block,noon_heard,noon_recorded,midnight_heard,midnight_recorded\n')
        for n, day in key:
            on = (w['deployment'] == n) & (w['day'] == day)
            i = np.flatnonzero(on)[0]
            out.write('%d,%s,%s,%d,%d,%d,%d,%d\n' % (
                n + 1, (score.EPOCH + score.dt.timedelta(days=int(day))).date(), ('day and night', 'midnight sun', 'polar night')[w['season'][i]],
                w['run'][i] * 1000 + w['offset'][i] // 4, w['heard'][on & noon].sum(), (on & noon).sum(), w['heard'][on & ~noon].sum(), (on & ~noon).sum()))
