"""Replace intact galleries while keeping each #3094 outside query fixed."""
import csv
import gzip
import subprocess
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
REV = '8700deb52380335fe5b2c0203ea4231c409b580a'
R = D('.100')


def read(name):
    data = subprocess.check_output(['git', 'show', REV + ':experiments/' + name], cwd=HERE)
    return (gzip.decompress(data) if name.endswith('.gz') else data).decode().splitlines()


def save(name, rows):
    with (HERE / f'id-bandcopy-next-outside-{name}.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def night(g):
    return (datetime.fromtimestamp(g[1], timezone.utc) - timedelta(hours=4)).date().isoformat()


def angle(i, j):
    delta = abs(bearing[i] - bearing[j])
    return min(delta, 360 - delta)


def width(pair):
    i, j = pair
    return abs(voice[i] - voice[j])


def midpoint(pair):
    return mean(voice[i] for i in pair)


def action(q, pair):
    a, b = [abs(voice[q] - voice[i]) for i in pair]
    if min(a, b) > R:
        return 'hold'
    return 'tie' if a == b else str(pair[int(b < a)])


files = {int(datetime.strptime(s, '%Y-%m-%d--%H-%M-%S.flac').replace(
    tzinfo=timezone.utc).timestamp()) for s in read('who-clicks/files.txt')}
tracks = defaultdict(list)
voice, bearing = {}, {}
for i, v in enumerate(csv.DictReader(read('who-clicks/voices.csv.gz')), 2):
    if D(v['share']) >= D('.300'):
        continue
    tracks[v['site'], int(v['time'])].append(i)
    bearing[i] = D(v['way'])
    if D(v['quality']) >= 2 and D(v['voice']) > D('5.750'):
        voice[i] = D(v['voice'])

galleries, recording = {}, {}
for g, ids in tracks.items():
    site, t = g
    pair = tuple(i for i in ids if i in voice)
    if t // 60 % 2 or len(pair) != 2 or angle(*pair) < 5 or width(pair) < R:
        continue
    galleries[g] = pair
    recording[g] = t // 600 * 600
    assert t % 60 == 30 and recording[g] in files and t + 90 <= recording[g] + 600

blocks = list(csv.DictReader(read('id-bandcopy-next-blocks.csv')))
assert len(blocks) == len(galleries) == 209
assert {(b['site'], int(b['minute'])) for b in blocks} == set(galleries)
queries, own, strict, ties = {}, {}, set(), set()
for g, pair in galleries.items():
    for q in tracks.get((g[0], g[1] + 60), []):
        if q in voice and min(angle(q, i) for i in pair) >= 3:
            assert q not in queries
            queries[q] = g
            original = action(q, pair)
            own[q] = int(original != 'hold')
            if original == 'tie':
                ties.add(q)
            if min(angle(q, i) for i in tracks[g]) >= 3:
                strict.add(q)
choices = [c for c in csv.DictReader(read('id-bandcopy-next-choices.csv'))
           if c['status'].startswith('outside')]
assert len(queries) == len(choices) == 116 and sum(own.values()) == 53
assert set(queries) == {int(c['query']) for c in choices}
for c in choices:
    q = int(c['query'])
    g = queries[q]
    assert (c['site'], int(c['minute'])) == g and night(g) == c['evening']
    assert galleries[g] == (int(c['first']), int(c['second']))
    assert action(q, galleries[g]) == c['action']
    assert (q in strict) == (c['status'] == 'outside_all')

matches = defaultdict(lambda: defaultdict(dict))
levels = ['base', 'separation', 'midpoint']
contexts = ['cross', 'same_file', 'other_file']
for q, g in queries.items():
    p = galleries[g]
    for h, donor in galleries.items():
        if h == g or h[0] != g[0] or min(angle(q, i) for i in donor) < 3:
            continue
        assert set(donor).isdisjoint((*p, q))
        ctx = ('cross' if night(g) != night(h) else
               'same_file' if recording[g] == recording[h] else 'other_file')
        ok = abs(width(p) - width(donor)) <= R and abs(angle(*p) - angle(*donor)) <= 5
        depth = 1 + int(ok) + int(ok and abs(midpoint(p) - midpoint(donor)) <= R)
        result = action(q, donor)
        for level in levels[:depth]:
            matches[level, ctx][q][h] = result


def group_average(data, key):
    groups = defaultdict(list)
    for k, v in data.items():
        groups[key(k)].append(v)
    return {k: mean(v) for k, v in groups.items()}


def balanced(data):
    return mean(group_average(group_average(data, queries.get), night).values())


def rate(donors):
    return mean(group_average({h: int(a != 'hold') for h, a in donors.items()}, night).values())


detail, summary = [], []
for level in levels:
    for ctx in contexts:
        pool = matches[level, ctx]
        for q, g in sorted(queries.items()):
            d = pool.get(q, {})
            detail.append(dict(level=level, context=ctx, query=q, evening=night(g), site=g[0],
                               minute=g[1], outside_all=int(q in strict), own=own[q], own_tie=int(q in ties),
                               donors=len(d), evenings=len(set(map(night, d))),
                               accepted=sum(a != 'hold' for a in d.values()),
                               ties=sum(a == 'tie' for a in d.values()),
                               mean_accept=rate(d) if d else ''))
        panels = {'available': set(pool), 'outside_all': strict.intersection(pool)}
        if ctx != 'cross':
            panels['intersection'] = set(pool).intersection(matches[level, 'cross'])
        for panel, available in panels.items():
            dates = sorted({night(queries[q]) for q in available})
            slices = {'all': available}
            for day in dates:
                today = {q for q in available if night(queries[q]) == day}
                slices[day] = today
                slices['omit_' + day] = available - today
            for selection, qs in slices.items():
                target = {q: own[q] for q in qs}
                control = {q: rate(pool[q]) for q in qs}
                donors = {h for q in qs for h in pool[q]}
                row = dict(level=level, context=ctx, panel=panel, selection=selection,
                           queries=len(qs), blocks=len({queries[q] for q in qs}),
                           evenings=len({night(queries[q]) for q in qs}),
                           donors=len(donors), donor_evenings=len(set(map(night, donors))),
                           links=sum(len(pool[q]) for q in qs), accepted=sum(target.values()),
                           own_ties=len(ties & qs),
                           donor_ties=sum(a == 'tie' for q in qs for a in pool[q].values()),
                           raw_own='', raw_control='', balanced_own='', balanced_control='',
                           delta='', raw_cross='', balanced_cross='')
                if qs:
                    row.update(raw_own=mean(target.values()), raw_control=mean(control.values()),
                               balanced_own=balanced(target), balanced_control=balanced(control),
                               delta=balanced(target) - balanced(control))
                    if panel == 'intersection':
                        cross = {q: rate(matches[level, 'cross'][q]) for q in qs}
                        row.update(raw_cross=mean(cross.values()), balanced_cross=balanced(cross))
                summary.append(row)
save('queries', detail)
save('summary', summary)
