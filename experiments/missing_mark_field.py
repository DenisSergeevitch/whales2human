"""Missing mark. Run python -I -B missing_mark_field.py DATA [--split] [--stress].

Uses the pinned Diamant et al. S82R workbook and Sharma et al. S01 catalogue.
The post hoc --split check also reads the S01 dialogue file. Original field
recordings by the Dominica Sperm Whale Project. Standard library only.
"""
import csv
import sys
from bisect import bisect_left
from fractions import Fraction as Q
from itertools import accumulate, pairwise
from statistics import median
from typing import NamedTuple
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

S01 = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
S82R = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'


def checked(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Check local input')
    with path.open('rb') as f:
        blob = f.read(8 * 1024**2 + 1)
    if len(blob) > 8 * 1024**2 or sha256(blob).hexdigest() != expected:
        raise ValueError(f'Check release for {path.name}')
    return blob


def xml(book, name, limit):
    if book.namelist().count(name) != 1 or book.getinfo(name).file_size > limit:
        raise ValueError('Unexpected workbook layout')
    with book.open(name) as f:
        raw = f.read(limit + 1)
    if len(raw) > limit or b'\x00' in raw or any(x in raw.upper() for x in (b'<!DOCTYPE', b'<!ENTITY')):
        raise ValueError('Unsafe XML')
    return ET.fromstring(raw)


def sheet(data):
    with ZipFile(BytesIO(checked(data / 'S82R/Results.xlsx', S82R))) as book:
        strings = [''.join(t.text or '' for t in s.iterfind('.//{*}t'))
                   for s in xml(book, 'xl/sharedStrings.xml', 1024**2)]
        rows = xml(book, 'xl/worksheets/sheet1.xml', 24 * 1024**2).find('{*}sheetData')

    def read(row):
        for cell in row.findall('{*}c'):
            key = cell.get('r').rstrip('0123456789')
            value = cell.findtext('{*}v', '')
            if value:
                yield key, strings[int(value)] if cell.get('t') == 's' else value

    header = dict(read(rows[0]))
    if header.get('BF') != 'URN' or 'codaNUM2018' not in header.values():
        raise ValueError('Missing allcodas headers')
    yield header
    for row in rows[1:]:
        yield {header[k]: v for k, v in read(row) if k in header}


def catalogue(data):
    raw = checked(data / 'S01/DominicaCodas.csv', S01)
    return csv.DictReader(StringIO(raw.decode('utf-8-sig'), newline=''))


def day(row):
    return datetime.strptime(row['Date'].replace('-', '/'), '%d/%m/%Y').date()


def gaps(row, n):
    return tuple(Decimal(row[f'ICI{i}']) for i in range(1, n))


def shape(g):
    return (len(g) == 4 and min(g[:2]) > max(g[2:]) and 5 * sum(g[:2]) >= 7 * sum(g[2:]))


def credits(rows):
    """Check all same-day focal credits, including unknown flags on secondary tags."""
    pool = defaultdict(list)
    pairs = []
    for k, r in rows.items():
        key = r.when, len(r.g)
        for j in pool[key]:
            s = rows[j]
            if s.tag != r.tag and all(abs(x-y) < Decimal('.002') for x, y in zip(s.g, r.g)):
                pairs.append((j, k))
        pool[key].append(k)
    return pairs


def support(rows, verbose=False):
    by_cell = defaultdict(Counter)
    for r in rows:
        key = r.when, r.tag, r.rec, int(sum(r.g) * 5)
        by_cell[key][r.flag, 'H' if shape(r.g) else str(len(r.g)+1)] += 1
    common = {k:c for k,c in by_cell.items() if c['0','H'] and c['1','H']}
    if verbose:
        print('date, tag, REC, span bin | H0 H1 other5_0 other5_1 four0 four1')
        for k,c in sorted(common.items()):
            print(*k, '|', *(c[f, t] for t in ('H', '5', '4') for f in '01'))
    dates = len(set(k[0] for k in common))
    recs = len(set(k[:3] for k in common))
    mix = sum(common.values(), Counter())
    good = dates >= 3 and recs >= 5 and min(mix[f,'H'] for f in '01') >= 20
    print('retained', len(rows), 'total cells', len(by_cell),
          'common dates, REC, cells', dates, recs, len(common),
          'H0 H1 other5_0 other5_1 four0 four1', *(mix[f, t] for t in ('H', '5', '4') for f in '01'),
          'gate', 'PASS' if good else 'FAIL')
    return good


class Call(NamedTuple):
    when: date
    tag: str
    rec: str
    g: tuple
    flag: str
    onset: Decimal


def audit(data):
    history = defaultdict(list)
    source = defaultdict(list)
    for s in catalogue(data):
        source[int(s['codaNUM2018'])].append(s)
    book = sheet(data)
    next(book)
    first, tags, focals, issues = {}, set(), {}, {}
    slips, counts, keys = defaultdict(list), Counter(), Counter()
    missing = Counter()
    for r in book:
        tag = r.get('Tag', '')
        if not tag.startswith('sw'):
            continue
        when = date(1899, 12, 30) + timedelta(days=int(r['Date']))
        if not 2014 <= when.year <= 2016:
            raise ValueError('Unexpected tag year')
        tags.add(tag)
        first[when] = min(first.get(when, tag), tag)
        k = int(r['codaNUM2018'])
        keys[k] += 1
        if len(source[k]) != 1:
            missing[int(r['nClicks']), r.get('Focal', ''), len(source[k])] += 1
        if r.get('Focal') != '1':
            continue
        n = int(r['nClicks'])
        counts[n, r.get('URN', '')] += 1
        rec = r.get('REC', '')
        history[when,tag,rec].append((Decimal(r['TsTo']),k,r.get('URN','')))
        if n not in (4, 5):
            continue
        g = gaps(r, n)
        focals[k] = Call(when, tag, rec, g, r.get('URN', ''), Decimal(r['TsTo']))
        bad = issues[k] = []
        if not rec.startswith(tag):
            bad.append('REC')
        if len(source[k]) != 1:
            bad.append('ambiguity' if source[k] else 'unmatched')
            continue
        s, = source[k]
        if day(s) != when:
            bad.append('calendar')
        for col in ('IDN', 'Unit'):
            if s[col] != r.get(col, ''):
                bad.append(col)
        if int(s['nClicks']) != n:
            bad.append('count')
            continue
        y = gaps(s, n)
        dist = max(abs(a-b) for a,b in zip(g,y))
        slips[n].append(dist)
        if any(abs(a-b) > Decimal('0.5').scaleb(b.as_tuple().exponent) + Decimal('1e-12')
               for a,b in zip(g,y)):
            bad.append('timing')

    if any(v != 1 for v in keys.values()):
        raise ValueError('Nonunique workbook key')
    print('tagged workbook, distinct dates, tags, workbook rows without exactly one S01 key',
          len(keys), len(first), len(tags), sum(len(source[k]) != 1 for k in keys))
    print('nonunique or absent joins by count, focal, lookup hits', sorted(missing.items()))
    print('selection before filtering', ' '.join(f'{k}={t}' for k,t in sorted(first.items())))
    print('all focal rows', sum(counts.values()), 'count and label', sorted(counts.items()))
    for n in (4,5):
        d = slips[n]
        print('count', n, 'join issues incl overlap',
              dict(Counter(x for k,c in focals.items() if len(c.g)+1 == n for x in issues[k])))
        print('  timing total, exact decimal, within 1ps, within 0.1us, max s',
              len(d), d.count(0), sum(x<=Decimal('1e-12') for x in d),
              sum(x<=Decimal('1e-7') for x in d), max(d,default=None))
    pairs = credits(focals)
    flagged = {k for pair in pairs for k in pair}
    print('cross tag pairs, distinct credits', len(pairs), len(flagged))
    print('by date and count', sorted(Counter((str(focals[k].when), len(focals[k].g)+1)
                                             for k,j in pairs).items()))
    print('pairs with either flag unknown, discordant labeled',
          sum(focals[j].flag not in ('0','1') or focals[k].flag not in ('0','1') for j,k in pairs),
          sum({focals[j].flag,focals[k].flag}=={'0','1'} for j,k in pairs))
    flow = Counter()
    pre = {}
    primary = {}
    for k,c in focals.items():
        n = len(c.g)+1
        if first[c.when] != c.tag:
            stage = 'other tag'
        elif c.flag not in ('0','1'):
            stage = 'unknown URN'
        elif issues[k]:
            stage = 'join'
        elif min(c.g) < Decimal('.010'):
            stage = 'gap floor'
        else:
            pre[k] = c
            if k in flagged:
                stage = 'duplicate'
            else:
                stage = 'retained'
                primary[k] = c
        flow[n,stage] += 1
    print('sequential exclusions', sorted(flow.items()))
    print('primary by date, tag, clan, count, H, flag')
    for k,n in sorted(Counter((str(c.when),c.tag,source[k][0]['Clan'],len(c.g)+1,shape(c.g),c.flag)
                              for k,c in primary.items()).items()):
        print(*k,n)
    print('primary')
    if not support(list(primary.values()), True):
        raise SystemExit('Stop at the frozen support gate')
    print('no cross-tag timing screen')
    support(list(pre.values()))
    print('exclude collapsed sw061b00')
    support([c for c in primary.values() if c.rec!='sw061b00'])
    return primary, pre, history


def split(data, primary):
    """Separate sensitivity on the shortened key, leaving the frozen roster intact."""
    dialogues = checked(data / 'S01/sperm-whale-dialogues.csv',
                        '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    rows = {k:c for k,c in primary.items() if c.rec=='sw061b00'}
    targets = defaultdict(list)
    for k,c in rows.items():
        targets[len(c.g)+1, round(c.onset, 4)].append(k)
    lookup = defaultdict(list)
    for s in csv.DictReader(StringIO(dialogues.decode('utf-8-sig'), newline='')):
        if not s['REC'].startswith('sw061b') or s['Whale'] != '1' or s['nClicks'] not in ('4','5'):
            continue
        n = int(s['nClicks'])
        t = Decimal(s['TsTo'])
        for k in targets[n, round(t,4)]:
            delta = max(abs(a-b) for a,b in zip(rows[k].g, gaps(s,n)))
            lookup[k].append((s['REC'], abs(rows[k].onset-t), delta))
    print('collapsed-key count, counts of candidate onsets by 0.1ms rounded time and count',
          len(rows), sorted(Counter(len(lookup[k]) for k in rows).items()))
    print('max errors in seconds, TsTo and gap',
          *(max(x[j] for m in lookup.values() for x in m) for j in (1,2)))
    fixed = {}
    for limit in (Decimal(0), Decimal('1e-10'), Decimal('0.00005')):
        resolved = {}
        for k in rows:
            matches = [rec for rec,dt,dg in lookup[k] if dt <= limit and dg <= Decimal('1e-10')]
            if len(matches) == 1:
                resolved[k] = matches[0]
        print('sensitivity time tolerance',limit,'unresolved omitted',len(rows)-len(resolved),
              'groups',sorted(Counter(resolved.values()).items()))
        panel = [r for k,r in primary.items() if k not in rows]
        panel.extend(primary[k]._replace(rec=v) for k,v in resolved.items())
        support(panel,limit==Decimal('1e-10'))
        if limit == Decimal("1e-10"):
            fixed = {k:c if k not in rows else c._replace(rec=resolved[k])
                     for k,c in primary.items() if k not in rows or k in resolved}
    return fixed


def classify(g):
    return 'H' if shape(g) else str(len(g)+1)


def views(g, erase=True):
    """Integer arrival times in any common per-call unit, ending in the span."""
    scale = max(-x.as_tuple().exponent for x in g)
    times = tuple(accumulate(int(x.scaleb(scale)) for x in g))
    if len(g) == 4 and erase:
        return tuple(times[:i]+times[i+1:] for i in range(3))
    return (times,)


class Near:
    """Scan outward by first coordinate, stop at a provable lower bound."""
    def __init__(self, examples):
        self.items = sorted((Q(v[0], v[-1]), v) for v in examples)
        if not self.items:
            raise ValueError('Empty class')

    def __call__(self, v):
        span = v[-1]
        cut = bisect_left(self.items, (Q(v[0], span),))
        # Best distance in query ticks, numerator over denominator.
        num, den = span, 1
        for seq in (range(cut-1, -1, -1), range(cut, len(self.items))):
            for j in seq:
                _, w = self.items[j]
                base = w[-1]
                err = abs(v[0]*base - w[0]*span)
                if err*den >= num*base:
                    break
                for i in range(1,len(v)-1):
                    err = max(err, abs(v[i]*base - w[i]*span))
                if err*den < num*base:
                    num, den = err, base
        return Q(num, den*span)


def donors(data, candidates):
    library = []
    dates = {c.when for c in candidates.values()}
    for s in catalogue(data):
        d = day(s)
        if s['Clan'] != 'EC1' or not 2005 <= d.year <= 2012 or s['nClicks'] not in ('4','5'):
            continue
        if d in dates or int(s['codaNUM2018']) in candidates:
            raise ValueError('Overlap with reference period')
        g = gaps(s,int(s['nClicks']))
        if min(g)>=Decimal('.010'):
            library.append(g)
    return library


def filtered(library, candidates):
    by_length = defaultdict(set)
    for c in candidates.values():
        by_length[len(c.g)].add(c.g)
    print('full-gap exact historical overlaps',sum(g in by_length[len(g)] for g in library))
    allowed = []
    tol = Decimal('.002')
    for g in library:
        if not any(abs(g[0]-h[0]) <= tol and all(abs(x-y)<=tol for x,y in zip(g,h))
                   for h in by_length[len(g)]):
            allowed.append(g)
    return allowed


def matched(rows):
    by = defaultdict(lambda:defaultdict(list))
    for k,c in rows.items():
        by[c.when,c.tag,c.rec,int(sum(c.g)*5)][c.flag,classify(c.g)].append(k)
    return {key:r for key,r in by.items() if all(r[f,'H'] for f in '01')}


def rotate(rows, direction):
    groups = defaultdict(list)
    for k,c in rows.items():
        groups[c.when,c.tag,c.rec].append(k)
    out = {}
    for ids in groups.values():
        ids.sort(key=lambda k: (rows[k].onset,k))
        for i,k in enumerate(ids):
            source = ids[(i-direction*(len(ids)//2)) % len(ids)]
            out[k] = rows[k]._replace(flag=rows[source].flag)
    return out


class Library:
    def __init__(self, library):
        print('historical counts', sorted(Counter(map(classify,library)).items()))
        self.tables = {}
        for clean in (False, True):
            for h in (False, True):
                self.tables[clean,h] = Near(v for g in library if shape(g)==h and
                                          (not clean or len(g)==4) for v in views(g,not clean))
        self.cache = {}

    def distances(self, g, clean=False):
        if (g,clean) not in self.cache:
            self.cache[g,clean] = [(self.tables[clean,False](v),self.tables[clean,True](v))
                                   for v in views(g,not clean)]
        return self.cache[g,clean]

    def decisions(self, g, clean=False, margin=0):
        return tuple(n-p>margin for n,p in self.distances(g,clean))


def weights(cells):
    by_day, by_rec = defaultdict(set), Counter()
    for k in cells:
        by_day[k[0]].add(k[:3])
        by_rec[k[:3]] += 1
    return {k: Q(1,len(by_day)*len(by_day[k[0]])*by_rec[k[:3]]) for k in cells}


def field_means(cells, outcomes):
    w = weights(cells)
    return [sum(w[k]*sum(outcomes[i] for i in rows[f,'H'])/len(rows[f,'H'])
                for k,rows in cells.items()) for f in '01']


def comparison(cells, scores):
    neg,pos = field_means(cells,scores)
    return neg, pos, pos-neg


def show(label, values):
    print(label, *(f'{float(v):.8f}' for v in values))


def field(lib, roster, verbose=False):
    cells = matched(roster)
    if not cells:
        print('no common support')
        return
    ids = {i for cell in cells.values() for f in '01' for i in cell[f,'H']}
    hits = {i:lib.decisions(roster[i].g) for i in ids}
    success = {i:all(y) for i,y in hits.items()}
    neg,pos,diff = comparison(cells, success)
    print('matched H',len(ids),'cells',len(cells),'recs',len({k[:3] for k in cells}),
          'dates',len({k[0] for k in cells}), 'exact contrast',diff)
    show('all ranks URN0 URN1 gap', (neg,pos,diff))
    if not verbose:
        return
    show('clean', comparison(cells,{i:all(lib.decisions(roster[i].g,clean=True)) for i in ids}))
    show('margin',comparison(cells,{i:all(lib.decisions(roster[i].g, margin=Q(1,100))) for i in ids}))
    show('any rank',comparison(cells,{i:any(y) for i,y in hits.items()}))
    show('uniform rank',comparison(cells,{i:Q(sum(y),3) for i,y in hits.items()}))
    for rank in range(3):
        show(f'erased rank {rank+2}',comparison(cells,{i:y[rank] for i,y in hits.items()}))
    for day0 in sorted(set(k[0] for k in cells)):
        show(str(day0),comparison({k:v for k,v in cells.items() if k[0]==day0},success))
        show('drop date '+str(day0),comparison({k:v for k,v in cells.items() if k[0]!=day0},success))
    for rec in sorted(set(k[:3] for k in cells)):
        show('drop REC '+rec[2],comparison({k:v for k,v in cells.items() if k[:3]!=rec},success))
    for k,r in sorted(cells.items()):
        print('cell',*k,'successes and H counts',
              *((sum(success[i] for i in r[f,'H']), len(r[f,'H'])) for f in '01'))
    for f in '01':
        for name,group in [('matched',ids),('all',roster)]:
            for typ in ('4','5','H'):
                gs = [roster[i].g for i in group if roster[i].flag==f and classify(roster[i].g)==typ]
                if name=='matched' and typ!='H':
                    gs = [roster[i].g for c in cells.values() for i in c[f,typ]]
                js = [lib.decisions(g) for g in gs]
                print('control audit',name, f,typ,'N, any H, all H, views called H / total',
                      len(js),sum(map(any,js)),sum(map(all,js)),sum(map(sum,js)),sum(map(len,js)))
        gg = [roster[i].g for i in ids if roster[i].flag==f]
        show('span min/median/max '+f,(min(map(sum,gg)),median(map(sum,gg)),max(map(sum,gg))))
        for name,m in [('rival',0),('H',1)]:
            ds = [pair[m] for g in gg for pair in lib.distances(g)]
            show(name+' nearest min/median/max '+f,(min(ds),median(ds),max(ds)))


def possibilities(lib, g):
    """Certify the possible all-rank scores in the two matched marked fours.

    A pair of exact witnesses suffices on these inputs. Never infer absence
    from a failed search. Stop and require the full sweep if inconclusive.
    """
    scores = set()
    for j,fraction in ((1,Decimal('0.6')), (2,Decimal('0.5'))):
        first = g[j]*fraction
        restored = (*g[:j],first,g[j]-first,*g[j+1:])
        if min(restored)>=Decimal('.010') and shape(restored):
            scores.add(all(lib.decisions(restored)))
    # Erasing the insertion always restores the original marked four.
    if len(scores)==2 or (scores=={False} and not lib.decisions(g)[0]):
        return scores
    raise ValueError('Witnesses insufficient. Full interval sweep needed.')


def hidden(lib, rows, q=0):
    cells = matched(rows)
    w = weights(cells)
    limits = [[Q(0),Q(0)],[Q(0),Q(0)]]
    for k,c in sorted(cells.items()):
        for f in '01':
            n = len(c[f,'H'])
            h = sum(all(lib.decisions(rows[i].g)) for i in c[f,'H'])
            options = [possibilities(lib,rows[i].g) for i in c[f,'4']]
            F,S = (sum(x in pair for pair in options) for x in (False,True))
            if options:
                print(*k, 'flag,n,h,fours,F,S', f,n,h,len(options),F,S)
            cap = min(q,n-1)
            r,t = min(cap,h), min(cap,n-h)
            limits[int(f)][0] += w[k]*Q(h-r,n-r+F)
            limits[int(f)][1] += w[k]*Q(h+S,n-t+S)
    (a,b),(c,d) = limits
    print('hidden interval exact, damaged sixes per cell capped at', q, c-b, d-a)
    show('limits URN0, URN1, difference',(a,b,c,d,c-b,d-a))


def histories(panel, history):
    common = matched(panel)
    ids = {i for c in common.values() for f in '01' for i in c[f,'H']}
    prior = defaultdict(list)
    for rec in sorted({k[:3] for k in common}):
        rows = sorted(history[rec])
        changes = Counter()
        for (u,_,f),(v,i,g) in pairwise(rows):
            if f in ('0','1') and g in ('0','1'):
                changes[f+g] += 1
            if i in ids:
                prior[g].append(v-u)
        print('all focal starts',rec[2],len(rows),'00 01 10 11',
              *(changes[s] for s in ('00','01','10','11')))
    for f,ts in sorted(prior.items()):
        print('prior focal count, min median max lag s for matched H', f,len(ts),min(ts),median(ts),max(ts))


def synthetic():
    positive = tuple(map(Decimal, ('0.35','0.35','0.20','0.20')))
    negative = tuple(map(Decimal, ('0.15','0.55','0.20','0.20')))
    native = tuple(map(Decimal, ('0.30','0.30','0.40')))
    if not shape(positive) or shape(negative) or views(positive)[0]!=views(negative)[0]:
        raise ValueError('Deletion ambiguity')
    bank = views(positive)+views(negative)+views(native)
    near = Near(bank)
    for i in range(1,20):
        for j in range(i+1,20):
            exact = min(max(abs(Q(i,20)-Q(x,d)),abs(Q(j,20)-Q(y,d))) for x,y,d in bank)
            if exact != near((i,j,20)):
                raise ValueError('Nearest neighbor mismatch')
    r = Call(date(2000,1,1),'sw001a','sw001a',positive,'1',Decimal('0'))
    cases = {1:r}
    for k,x in enumerate(('0.35199999','0.352'),2):
        cases[k] = r._replace(tag='sw001b',g=(Decimal(x),*positive[1:]))
    if credits(cases) != [(1,2)]:
        raise ValueError('2 ms boundary')
    print('Synthetic checks pass')


def robust_view(lib, view):
    """Certify a closed ±.005 square or exhibit a strictly negative point."""
    from math import lcm
    x, y, t = view
    a, b, r = Q(x,t), Q(y,t), Q(1,200)
    if not (r < a and a+2*r < b and b+r < 1):
        raise ValueError('Square touches the timing boundary')
    todo = [(a,b,r)]
    unresolved = False
    while todo:
        a,b,r = todo.pop()
        d = lcm(a.denominator,b.denominator)
        v = int(a*d), int(b*d), d
        gap = lib.tables[False,False](v) - lib.tables[False,True](v)
        if gap < 0:
            return False
        if gap > 2*r:  # Both nearest distances are 1-Lipschitz.
            continue
        if r == Q(1,200*4096):
            unresolved = True
            continue
        h = r/2
        todo.extend((a+i,b+j,h) for i in (-h,h) for j in (-h,h))
    if unresolved:
        raise ValueError('Subdivision inconclusive')
    return True


def posthoc(lib, rows):
    """Descriptive checks on the original common cells and H calls."""
    cells = matched(rows)
    def roster(m):
        return {i for c in m.values() for f in '01' for i in c[f,'H']}

    nominal = {i:all(lib.decisions(rows[i].g)) for i in sorted(roster(cells))}
    views_ok = {i:tuple(robust_view(lib,v) for v in views(rows[i].g)) for i in nominal}
    robust = {i:all(y) for i,y in views_ok.items()}
    print('H, nominal, robust, robust by erased mark 2 3 4',
          len(nominal),sum(nominal.values()),sum(robust.values()),
          *map(sum,zip(*views_ok.values())))
    for flag in '01':
        group = [robust[i] for i in robust if rows[i].flag==flag]
        print('robust H by flag, successes and total',flag,sum(group),len(group))
    show('robust URN0 URN1 gap',comparison(cells,robust))

    def fixed(m):
        if m.keys() != cells.keys() or roster(m) != nominal.keys():
            raise ValueError('Original support changed')
        return comparison(m,nominal)[2]

    print('nominal gap',fixed(cells))
    for sign in (1,-1):
        m = matched(rotate(rows,sign))  # Rotate all eligible labels first.
        print('half rotation, cells before restriction, fixed gap',
              sign,len(m),fixed({k:m[k] for k in cells}))

    rec = 'sw061b001_7223'
    order = sorted((i for i in rows if rows[i].rec == rec),key=lambda i:(rows[i].onset,i))
    (a,b), = [(i,j) for i,j in pairwise(order) if rows[i].flag != rows[j].flag]
    if len(order) != 8 or (rows[a].flag,rows[b].flag) != ('0','1'):
        raise ValueError('Unexpected label sequence')
    print(rec,'boundary spacing s',rows[b].onset-rows[a].onset)
    for label,i,j in [('earlier',a,b),('later',b,a)]:
        shifted = dict(rows)
        shifted[i] = rows[i]._replace(flag=rows[j].flag)
        print('one eligible row',label,'gap',fixed(matched(shifted)))
        hidden(lib,shifted)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Run without optimization')
    synthetic()
    if len(sys.argv)==1:
        sys.exit(0)
    data = Path(sys.argv[1])
    panel, pre, history = audit(data)
    histories(panel,history)
    lookup = donors(data,pre)
    lib = Library(lookup)
    print('PRIMARY')
    field(lib,panel, True)
    hidden(lib,panel)
    hidden(lib,panel,q=1)
    if '--stress' in sys.argv[2:]:
        posthoc(lib,panel)
    print('Without cross-tag exclusions')
    if matched(panel) != matched(pre):
        raise ValueError('Expected unchanged support under cross-tag sensitivity')
    field(lib,pre)
    for direction in (1,-1):
        print('Rotate labels by floor(n/2) times', direction)
        shifted = rotate(panel,direction)
        support(list(shifted.values()))
        field(lib,shifted)
    print('Restrict donors')
    filtered_lib = Library(filtered(lookup,panel))
    field(filtered_lib,panel)
    hidden(filtered_lib,panel)
    if '--split' in sys.argv[2:]:
        corrected = split(data, panel)
        print('Separate recordings')
        field(lib,corrected,True)
        hidden(lib,corrected)
