"""Look for two consecutive marked roles completing a single earlier rhythm."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from functools import lru_cache
from itertools import accumulate, combinations, pairwise
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import may_join as may

TAGS = '106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a'.split()
ECHO = {899, 900, 901, 902, 3783, 3784, 3785, 3786, 3798, 3799}


class Row(NamedTuple):
    block: tuple
    group: str
    line: int
    role: int
    times: tuple
    valid: bool

    @property
    def gaps(self):
        return tuple(y-x for x, y in pairwise(self.times))

    @property
    def start(self):
        return self.times[0]


def read(root, rel, cols):
    path = root/rel
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if [digest, rel] not in [s.split() for s in (HERE/'inputs.sha256').read_text().splitlines()]:
        raise ValueError(rel)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            day = r['Date'].replace('-', '/').replace('מרץ', '03').replace('מאי', '05')
            day = datetime.strptime(day, '%d/%m/%Y').date()
            n = int(r['nClicks'])
            raw = [round(Decimal(r['ICI'+str(j)] or 0)*10**6) for j in range(1, cols+1)]
            ok = 2<=n<=cols+1 and min(raw[:n-1])>=10000 and not any(raw[n-1:])
            yield i, r, day, tuple(g for g in raw if g>0), ok


def dominica(root):
    ref, seen, days = [], set(), set()
    for i, r, day, gaps, ok in read(root, 'S01/DominicaCodas.csv', 9):
        if 2005<=day.year<=2012:
            seen.add(r['codaNUM2018'])
            days.add(day)
            if ok and len(gaps)>=3:
                ref.append((day, gaps))
    print('S01', len(seen), len(days), len(ref), len({d for d, g in ref}),
          Counter(len(g)+1 for d, g in ref))
    blocks = defaultdict(list)
    for i, r, day, gaps, ok in read(root, 'S19A/dswp-2014-2016-retagged-maor-2025.csv', 40):
        assert day not in days and r['codaNUM2018'] not in seen
        tag = r['Tag'][2:]
        if tag in TAGS:
            key = tag, r['REC'], r['Bout']
            group = {'091b': '090b', '134a': '133a'}.get(tag, tag)
            t = round(Decimal(r['TsTo'])*10**6)
            blocks[key].append(Row(key, group, i, int(r['Whale']), tuple(accumulate(gaps, initial=t)), ok))
    return ref, blocks


def worksheets(root):
    sheets = may.load_s04(root)
    views = may.screen_views(sheets | may.load_s04(root, screen_only=True))
    blocks, flags = defaultdict(list), set()
    for name, sheet in sorted(sheets.items()):
        raw = sheet['rows']
        if any(r['focal'] not in (0, 1) for r in raw):
            print('no roles', name, len(raw))
            continue
        other = [r['times'] for v in views.values() if v['date']==sheet['date']
                 and v['tag']!=sheet['tag'] for r in v['wearer']]
        times = {}
        for r in raw:
            ts = sorted(r['times'])
            ticks = tuple(round(v*10**6) for v in ts)
            ok = len(ts)==r['size'] and len(ts)>=2 and all(y-x>=10000 for x, y in pairwise(ticks))
            row = Row((name,), sheet['date'], r['line'], int(r['focal']), ticks, ok)
            blocks[row.block].append(row)
            times[row] = ts
            if row.role and any(may.same_coda(ts, v) for v in other):
                flags.add(row)
        for a, b in combinations(times, 2):
            if a.role!=b.role and abs(a.start-b.start)<=10**6 and may.same_coda(times[a], times[b]):
                flags.update((a, b))
    return blocks, flags


def screen(blocks, flags=None):
    primary = flags is None
    suspect = set() if primary else set(flags)
    invalid = set()
    for rows in blocks.values():
        rows.sort(key=lambda r: (r.start, r.line))
        counts = Counter(r.start for r in rows)
        for r in rows:
            if not r.valid or counts[r.start]>1:
                invalid.add(r)
            if primary and r.line-2 in ECHO:
                suspect.add(r)
        for a, b in combinations(rows, 2):
            if a.role!=b.role and b.start-a.times[-1]<1000:
                if any(abs(x-y)<1000 for x in a.times for y in b.times):
                    suspect.update((a, b))
    return invalid | suspect, invalid


class Match(NamedTuple):
    dates: int
    prefix: int
    bridge: int
    free: int
    scaled: int
    full: int


def library(ref):
    indexed = defaultdict(list)
    for group, gaps in ref:
        indexed[len(gaps)].append((str(group), gaps))
    arrays = {n: (np.array([d for d, g in rows]), np.array([g for d, g in rows], dtype=np.int64))
              for n, rows in indexed.items()}

    @lru_cache(None)
    def score(gaps, cut, exclude=''):
        if len(gaps) not in arrays:
            return Match(0, 0, 0, 0, 0, 0)
        dates, matrix = arrays[len(gaps)]
        use = dates!=exclude
        x = np.array(gaps, dtype=np.int64)
        ok = (4*x>=3*matrix) & (4*x<=5*matrix)
        prefix = ok[:, :cut].all(axis=1)
        ratio = x/matrix
        lo, hi = ratio.argmin(axis=1), ratio.argmax(axis=1)
        ix = np.arange(len(matrix))
        scale = 3*x[hi]*matrix[ix, lo] <= 5*x[lo]*matrix[ix, hi]
        tests = (use, prefix, prefix & ok[:, cut], prefix & ok[:, cut+1:].all(axis=1),
                 scale, ok.all(axis=1))
        return Match(*(len(set(dates[use & v])) for v in tests))
    return score


def summary(label, data):
    counts = [sum(z[j]>=2 for z in data) for j in range(6)]
    print(label, len(data), counts, 'single or more', sum(z.full>=1 for z in data))


def contrast(pairs, past):
    by = defaultdict(list)
    for a, b, m, donors in pairs:
        outcomes = [int(hit) for r, hit in donors if not past or r.times[-1]<a.start]
        if outcomes:
            by[a.group].append((int(m.full>=2), mean(outcomes)))
    gains = [mean(x-y for x, y in rows) for rows in by.values()]
    omit = [mean(gains[:i]+gains[i+1:]) for i in range(len(by)) if len(by)>1]
    obs = [v for rows in by.values() for v in rows]
    print('donors', past, len(obs), len(by), sum(x for x, y in obs), sum(y for x, y in obs),
          mean(gains) if gains else '-', (min(omit), max(omit)) if omit else '-')


def run(name, blocks, bad, book, internal, omit=(), detail=False):
    flow, intact = Counter(), defaultdict(list)
    same, pairs, uncapped, isolated, delayed = [], [], [], [], []
    for key, rows in blocks.items():
        if key[0] in omit:
            continue
        flow['blocks'] += 1
        flow['rows'] += len(rows)
        clean = [r for r in rows if r not in bad]
        flow['clean'] += len(clean)
        for r in clean:
            n = len(r.times)
            if 4<=n<=10:
                intact[n].append(book(r.gaps, n//2-1))
        for a, b in pairwise(rows):
            switch = a.role!=b.role
            if switch:
                flow['switches'] += 1
            if a in bad or b in bad:
                flow['flag'] += switch
                continue
            bridge = b.start-a.times[-1]
            if not 10000<=bridge<=10**6:
                flow['overlap' if bridge<=0 else 'short' if bridge<10000 else 'long'] += switch
                continue
            cut = len(a.gaps)
            head = a.gaps+(bridge,)
            gaps = head+b.gaps
            n = len(gaps)+1
            if not switch:
                if n<=10:
                    same.append(book(gaps, cut))
                continue
            other = internal(gaps, cut, a.group)
            uncapped.append(other)
            if detail:
                print('case', key[0], a.line, b.line, len(a.times), len(b.times), bridge,
                      book(gaps, cut), other)
            if n>10:
                flow['over cap'] += 1
                continue
            m = book(gaps, cut)
            donors = [(r, book(head+r.gaps, cut).full>=2) for r in clean if r!=b
                      and r.role==b.role and len(r.times)==len(b.times)]
            pairs.append((a, b, m, donors))
            if bridge>150000:
                delayed.append(m)
            if not any(r!=a and r!=b and r.start<=b.times[-1] and r.times[-1]>=a.start for r in rows):
                isolated.append(m)
    print(name, flow)
    summary('primary', [m for a, b, m, ds in pairs])
    summary('longer library', uncapped)
    if detail:
        summary('isolated', isolated)
        summary('over 150ms', delayed)
        summary('below cap', [m for a, b, m, ds in pairs if len(a.times)+len(b.times)<10])
        summary('same', same)
        for n in sorted(intact.keys() | {len(a.times)+len(b.times) for a,b,_,_ in pairs}):
            summary('intact '+str(n), intact[n])
            summary('joined '+str(n), [m for a,b,m,_ in pairs if len(a.times)+len(b.times)==n])
        for g in sorted({a.group for a,b,m,_ in pairs}):
            summary('group '+g, [m for a,b,m,_ in pairs if a.group==g])
        contrast(pairs, False)
        contrast(pairs, True)


if __name__ == '__main__':
    root = Path(sys.argv[1])
    ref, blocks = dominica(root)
    bad, light = screen(blocks)
    book = library(ref)
    internal = library([(r.group, r.gaps) for rows in blocks.values() for r in rows
                        if r not in bad and len(r.times)>=4])
    run('S19A', blocks, bad, book, internal, detail=True)
    run('S19A-light', blocks, light, book, internal)
    run('without-061b', blocks, bad, book, internal, ('061b',))
    run('without-conflicts', blocks, bad, book, internal, ('119b', '090b', '091b'))
    sheets, flags = worksheets(root)
    bad, light = screen(sheets, flags)
    run('S04', sheets, bad, book, internal, may.DISPUTED, True)
    run('S04-light', sheets, light, book, internal, may.DISPUTED)
    run('S04-disputed-included', sheets, bad, book, internal)
