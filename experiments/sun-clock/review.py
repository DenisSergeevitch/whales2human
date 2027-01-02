#!/usr/bin/env python3
"""Checks asked for by the review of T-2808, all chosen after the score. Needs NumPy, and results/first_files.txt from first_files.py.

  python3 -I review.py INPUTS > results/review.txt
"""
import collections, csv, datetime as dt, importlib.util, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); I = sys.argv[1]
spec = importlib.util.spec_from_file_location('sunclock', f'{HERE}/sunclock.py'); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
unit = lambda z: z / np.maximum(np.abs(z), 1e-12)

print('1. "Mean direction" and "one vote" read as length 1: every date an arrow of length 1, and every series too. The scorer keeps the length, so a date or a series spread over the day counts less')
for name in S.TABLES:
    K = S.load(I, name); Z = [s.z() for s in K]; rng = np.random.default_rng(7); U = [unit(z) for z in Z]
    a = S.pooled(K, Z, rng); b = S.pooled(K, U, rng); own = unit(np.array([z.mean() for z in U])); q = S.step(K, U, S.us_dst, rng)
    print(f'   {name}: as scored {a[0]:+.2f} {S.verdict(*a[:4])} | dates of length 1 {b[0]:+.2f} ({b[1]:+.2f} to {b[2]:+.2f}) {S.verdict(*b[:4])} | dates and series of length 1 {float(S.hours(own.mean())):+.2f} | summer time step, dates of length 1 {q[0]:+.2f} ({q[1]:+.2f} to {q[2]:+.2f}) {S.step_verdict(q)}')

print('2. Ship surveys, 60 other seeds of the random draw: how often each answer comes out')
V = S.surveys(I); T = {r['gbif_dataset']: r['title'] for r in csv.DictReader(open(f'{HERE}/stated.csv'))}; tot = collections.defaultdict(list); out = set()
C = {k: collections.Counter() for k in V}
for seed in range(60):
    n = collections.Counter()
    for k, v in V.items():
        rng = np.random.default_rng(seed); u, l = S.people(v, 0, rng), S.people(v, 1, rng); x = S.survey_verdict(u, l).split(',')[0]; C[k][x] += 1; n[x] += 1
        if u[3] >= 3 and u[3] >= .1 * u[4]: out.add(k)
    for x in ('legal', 'universal', 'cannot tell'): tot[x].append(n[x])
print('   surveys named over the seeds: ' + ', '.join(f'{x} {min(v)} to {max(v)}' for x, v in tot.items()) + f'. Universal time ruled out by the dark in {len(out)} of {len(V)}, no draw needed')
for k, c in C.items():
    if len(c) > 1: print(f'   changes with the seed: {T[k]}: ' + ', '.join(f'{a} {b}' for a, b in c.most_common()))

print('3. First sound file in the archive minus 10 hours, rounded down to the hour, against the first label of the table')
same = near = n = 0
for l in open(f'{HERE}/results/first_files.txt'):
    m = re.match(r'(\w+): table (\S+ \S+), archive (\S+ \S+) (\S+):', l)
    if not m: continue
    a = dt.datetime.fromisoformat(m[2]); b = dt.datetime.fromisoformat(m[3]) - dt.timedelta(hours=10); n += 1; ok = b.replace(minute=0, second=0) == a; same += ok; near += b == a
    if ok: print(f'   {m[1]}: table {a:%Y-%m-%d %H:%M}, archive in Hawaiian time {b:%Y-%m-%d %H:%M:%S}')
print(f'   the same hour in {same} of {n}, to the second in {near}, other in {n - same}')

print('4. Hours printed by the owners in Hawaiian time (Ziegenhorn 2023), against the labels of the table: share of recorded hours with clicks, in %, labels 0 to 23')
for s, k, says in (('Kauai', 'Sb', 'rough-toothed dolphins, printed: fewest at 14:00 to 15:00'), ('Manawai', 'Zc', "Cuvier's beaked whales, printed: most at 8:00 to 9:00"),
                   ('Kauai', 'Pc', 'false killer whales, printed: most at 10:00 to 11:00'), ('Hawaii', 'Ko', 'Kogia, printed: most around 13:00')):
    c = np.zeros(24); e = np.zeros(24)
    for r in csv.DictReader(open(f'{I}/ziegenhorn-2022-hawaii-hourly/{s}_allCounts.csv')): h = round(float(r['hours']) * 24) % 24; e[h] += 1; c[h] += float(r[k + '_counts']) > 0
    p = 100 * c / e; print(f'   {says}, {s}: {int(c.sum())} hours, most at {p.argmax()}, fewest at {p.argmin()}: ' + ' '.join(f'{x:.1f}' for x in p))
