#!/usr/bin/env python3
"""Reviewer's own recount of the planned test, written from plan.md alone,
before five_six.py, check.py or any output was opened. Standard library only.

python3 -I review_check.py rsos211737_si_002.xlsx hvj6k.csv
"""
import collections, csv, datetime, math, random, re, sys, zipfile
import xml.etree.ElementTree as ET

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
EC1 = '14 7-18 8 A D DD F-U J N R T-V'.split()
EC2 = '15 16 20-Y 21 22 4 5 EE H K P X'.split()
CLAN = {**{g: 'EC1' for g in EC1}, **{g: 'EC2' for g in EC2}}
MERGE = {'F': 'F-U', 'U': 'F-U', 'T': 'T-V', 'V': 'T-V', '7': '7-18', '18': '7-18'}


def caribbean(path):
    z = zipfile.ZipFile(path)
    shared = [''.join(t.text or '' for t in si.iter(NS + 't'))
              for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    head = None
    for _, el in ET.iterparse(z.open('xl/worksheets/sheet2.xml')):   # sheet FULL
        if el.tag != NS + 'row':
            continue
        d = {}
        for c in el:
            v = c.find(NS + 'v')
            if v is not None:
                d[re.match('[A-Z]+', c.get('r')).group()] = shared[int(v.text)] if c.get('t') == 's' else v.text
        el.clear()
        if head is None:
            head = d
            continue
        r = {head[k]: v for k, v in d.items() if k in head}
        gaps = [float(r.get(f'ICI{i}') or 0) for i in range(1, 41)]
        yield dict(table='C', label=r['FVUnit'], n=int(r['NumClicks']), gaps=[g for g in gaps if g > 0],
                   date=datetime.date(int(r['Year']), int(r['Month']), int(r['Day'])), rec=r['REC'],
                   place=r.get('LocName'))


def greece(path):
    for r in csv.DictReader(open(path, newline='')):
        gaps = [float(r[f'ICI{i}'] or 0) for i in range(1, 10)]
        yield dict(table='G', label=r['socunit'], dialect=r['dialectname'], n=int(r['nclicks']),
                   gaps=[g for g in gaps if g > 0], rec=r['file'], place=r['loc'], contam=r['codacontam'],
                   date=datetime.date(int(r['year']), int(r['month']), int(r['day'])))


def load(cpath, gpath):
    seen, out, copies = collections.defaultdict(list), [], 0
    for r in list(caribbean(cpath)) + list(greece(gpath)):
        if not 4 <= r['n'] <= 7 or len(r['gaps']) != r['n'] - 1:
            continue
        key = r['table'], r['date'], r['n']
        dup = any(all(abs(a - b) <= .002 for a, b in zip(r['gaps'], g)) for g in seen[key])
        seen[key].append(r['gaps'])
        if dup:
            copies += 1
            continue
        if r['table'] == 'C':
            r['group'] = MERGE.get(r['label'], r['label'])
            r['clan'] = CLAN.get(r['group'])
        else:
            r['group'] = r['label']
            ok = r['label'] and 'UNK' not in r['label'] and r['dialect'] == 'fast'
            r['clan'] = 'GRE' if ok else None
        r['y'] = math.log(r['gaps'][-1] / (sum(r['gaps'][:-1]) / (len(r['gaps']) - 1)))
        if r['clan']:
            out.append(r)
    return out, copies


def mean(v):
    return sum(v) / len(v)


def corr(a, b):
    ma, mb = mean(a), mean(b)
    return (sum((x - ma) * (y - mb) for x, y in zip(a, b)) /
            math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)))


def centre(v, strata):
    m = collections.defaultdict(list)
    for x, s in zip(v, strata):
        m[s].append(x)
    return [x - mean(m[s]) for x, s in zip(v, strata)]


def link(units):
    s = [u['clan'] for u in units]
    return corr(centre([u['a'] for u in units], s), centre([u['b'] for u in units], s))


def shuffle_p(units, block, deals=19999, seed=2603):
    """two-sided p: deal b among units of the same block, clan means taken off after dealing"""
    rng, obs = random.Random(seed), link(units)
    s = [u['clan'] for u in units]
    a, b = centre([u['a'] for u in units], s), [u['b'] for u in units]
    pos = collections.defaultdict(list)
    for i, u in enumerate(units):
        pos[block(u)].append(i)
    hit = 0
    for _ in range(deals):
        c = b[:]
        for ix in pos.values():
            v = [b[i] for i in ix]
            rng.shuffle(v)
            for i, x in zip(ix, v):
                c[i] = x
        hit += abs(corr(a, centre(c, s))) >= abs(obs) - 1e-12
    return obs, (hit + 1) / (deals + 1)


def make(rows, na=5, nb=6, bar=10, key=lambda r: (r['clan'], r['group'])):
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        g[key(r)][r['n']].append(r)
    out = []
    for k, v in sorted(g.items(), key=str):
        if len(v[na]) >= bar and len(v[nb]) >= bar:
            both = v[na] + v[nb]
            out.append(dict(clan=k[0], name=k[1], a=mean([r['y'] for r in v[na]]), b=mean([r['y'] for r in v[nb]]),
                            na=len(v[na]), nb=len(v[nb]), A=v[na], B=v[nb],
                            late=sum(r['date'].year >= 2019 for r in both) / len(both)))
    return out


def main():
    rows, copies = load(*sys.argv[1:3])
    U = make(rows)
    print('second copies left out (whole of both tables):', copies)
    print('groups', len(U), dict(collections.Counter(u['clan'] for u in U)),
          '· fives', sum(u['na'] for u in U), '· sixes', sum(u['nb'] for u in U))
    for u in U:
        print(f"  {u['clan']} {u['name']:12} fives {u['na']:5} {u['a']:+.3f}  sixes {u['nb']:4} {u['b']:+.3f}"
              f"  from 2019 {u['late']:.0%}  dates of sixes {len({r['date'] for r in u['B']})}")
    r, p = shuffle_p(U, lambda u: u['clan'])
    z, h = math.atanh(r), 1.959964 / math.sqrt(len(U) - 3 - 2)
    print(f'link {r:+.3f}  Fisher 95% {math.tanh(z - h):+.2f} to {math.tanh(z + h):+.2f}  p {p:.4f}')
    r2, p2 = shuffle_p(U, lambda u: (u['clan'], u['late'] >= .5))
    print(f'dealt inside clan and period (period = where most of its calls are) p {p2:.4f}')
    loo = sorted((link([v for v in U if v is not u]), u['name']) for u in U)
    print('lowest links without one group:', ', '.join(f'{n} {x:+.3f}' for x, n in loo[:4]))


if __name__ == '__main__':
    main()
