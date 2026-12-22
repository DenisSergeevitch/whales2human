"""Screen adapted from the earlier local within-turn benchmark, b379d8b."""
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from itertools import combinations, groupby
from statistics import median

S = 10**9
MS = S // 1000
FILES = {
    'retag.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    's01.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'codamd.csv': 'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899',
    'focal.csv': '2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22',
}
ALPHABET = set('1+1+3 1+31 10R 10i 2+3 3D 3R 4D 4R1 4R2 5R1 5R2 5R3 6R 6i 7C 7D1 7D2 7i 8D 8R 9R 9i'.split())
# Suspected tag releases (dive.py) and additional dual credits (#207).
FLAGS = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485, sw106a=30655,
             sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)
EXTRA = {7565, 7656, 7567, 7658, 7568, 7659, 8525, 8619, 8527, 8621}


def read(root, fname):
    file = root / fname
    if hashlib.sha256(file.read_bytes()).hexdigest() != FILES[fname]:
        raise ValueError(f'Unexpected bytes for {fname}')
    with file.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def write(path, rows):
    rows = list(rows)
    if not rows:
        path.write_text('', encoding='utf-8')
        return
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, list(dict.fromkeys(k for r in rows for k in r)),
                                restval=0, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def ns(value):
    return round(float(value or 0) * S)


@dataclass
class Mark:
    row: int
    day: str
    tag: str
    rec: str
    bout: str
    key: int
    who: str
    name: str
    kind: str
    focal: bool
    role: str
    n: int
    t: int
    duration: int
    gaps: tuple
    ipi: float | None
    index01: int | None = None
    reason: str = ''

    @property
    def end(self):
        return self.t + (sum(self.gaps) if self.gaps else 10 * S)


def parse(i, r):
    day = r['Date'].replace('מרץ', '03').replace('מאי', '05')
    dt = datetime.strptime(day, '%d-%m-%Y')
    tag = r['Tag']
    assert dt.strftime('%j') == tag[2:5] and tag == r['REC'][:6]
    n = int(float(r['nClicks']))
    gaps = tuple(ns(r[f'ICI{k}']) for k in range(1, min(41, n)))
    dur = ns(r['Duration'])
    if not 3 <= n <= 41 or min(gaps) <= 0 or abs(sum(gaps) - dur) > MS:
        gaps = ()
    ipis = [float(r[f'IPI{k}'] or 0) for k in range(1, min(40, n)+1)]
    good = [x for x in ipis if 0 < x < 65535]
    return Mark(i, dt.date().isoformat(), tag, r['REC'], r['Bout'], int(r['codaNUM2018']),
                r['IDN'], r['Name'], r['guy_coda_type'], r['Focal'] == '1.0', r['Whale'],
                n, ns(r['TsTo']), dur, gaps, median(good) if len(good) >= 3 else None)


def conflicts(marks):
    """Do not choose a winner from competing tag credits."""
    groups = defaultdict(list)
    for m in marks:
        if m.focal and m.gaps:
            groups[m.day, m.n].append(m)
    pairs = []
    for calls in groups.values():
        for a, b in combinations(calls, 2):
            if a.tag != b.tag and all(abs(x-y) <= 2*MS for x, y in zip(a.gaps, b.gaps)):
                pairs.append((a.key, b.key))
    return pairs


def overlaps(stream):
    bad = set()
    live = []
    for m in stream:
        live = [a for a in live if a.end >= m.t]
        if live:
            bad.add(m.key)
            bad.update(a.key for a in live)
        live.append(m)
    return bad


def load(root, out, expand=True):
    marks = [parse(i, r) for i, r in enumerate(read(root, 'retag.csv'), 2)]
    marks.sort(key=lambda m: (m.day, m.tag, m.t, m.row))
    assert len({m.key for m in marks}) == len(marks)
    assert all(m.kind in ALPHABET for m in marks)
    s01 = defaultdict(list)
    for r in read(root, 's01.csv'):
        tag = r['REC'][:6]
        onset = ns(r['TsTo']) - (ns('7446.3355') if tag == 'sw133a' else 0)
        s01[tag].append((onset, r['REC'], int(float(r['nClicks'])), r['Whale']))
    meta = defaultdict(list)
    for r in read(root, 'codamd.csv'):
        meta[int(r['codanum'])].append(r)
    pairs = defaultdict(list)
    for r in read(root, 'focal.csv'):
        pairs[int(r['prevcodanum']), int(r['codanum']), r['whale']].append(ns(r['deltasec']))
    links = conflicts(marks)
    dual = {k for pair in links for k in pair}
    disputed = dual | EXTRA
    audit = dict(rows=len(marks), advertised_clicks=sum(m.n for m in marks),
                 focal=sum(m.focal for m in marks), dual_links=len(links), dual_rows=len(dual),
                 extra_rows=len(EXTRA-dual), unknown_ends=sum(not m.gaps for m in marks),
                 recordings=len({m.rec for m in marks}), dates=len({m.day for m in marks}),
                 tags=len({m.tag for m in marks}))
    identities = defaultdict(set)
    for m in marks:
        if m.focal:
            identities[m.who].add(m.name)
    for tag, items in groupby(marks, lambda m: m.tag):
        stream = list(items)
        bad = overlaps(stream)
        other = sorted(s01[tag])
        names = {(m.who, m.name) for m in stream if m.focal}
        for m in stream:
            refs = meta[m.key]
            found = [j for j, (start, rec, n, role) in enumerate(other)
                     if abs(start-m.t) <= MS and m.rec == rec and m.n == n and role == '1']
            if expand and m.rec == "sw061b00":
                # Resolve before using the section as a boundary. Never pool files.
                found = [j for j, (start, rec, n, role) in enumerate(other)
                         if abs(start-m.t) <= MS and rec in ("sw061b002", "sw061b003", "sw061b004")
                         and m.n == n and role == "1"]
                if len(found) == 1:
                    m.rec = other[found[0]][1]
            if len(found) == 1:
                m.index01 = found[0]
            if not m.focal or m.role != '1':
                m.reason = 'not_named_focal_role'
            elif m.who in ('0', '9999', '') or m.name in ('UNID', '') or len(names) != 1 or len(identities[m.who]) != 1:
                m.reason = 'identity'
            elif m.day == '2014-04-29':
                m.reason = 'unreliable_day'
            elif m.key in disputed:
                m.reason = 'disputed'
            elif not m.gaps or not m.bout:
                m.reason = 'invalid'
            elif m.end >= (FLAGS.get(tag, 10**8) - 30) * S:
                m.reason = 'release'
            elif m.key in bad:
                m.reason = 'overlap'
            elif len(refs) != 1 or refs[0]['focal'] != 'True' or refs[0]['whale'] != m.name or abs(ns(refs[0]['Duration']) - m.duration) > MS:
                m.reason = 'metadata'
            elif m.index01 is None:
                m.reason = 'dialogue'
            elif m.ipi is None:
                m.reason = 'pulse'
    write(out/'source_screen.csv', (dict(date=day, **Counter(m.reason or 'kept' for m in group))
                             for day, group in groupby(marks, lambda m: m.day)))
    write(out/'private_screen.csv', (dict(row=m.row, key=m.key, status=m.reason or 'kept',
                                          disputed=int(m.key in disputed)) for m in marks))
    return marks, pairs, audit


def boundary(a, b, pairs, strict=False):
    if a is None or a.tag != b.tag:
        return 'tag_start'
    if a.reason:
        return 'after_rejection'
    if (a.day, a.rec, a.bout, a.who) != (b.day, b.rec, b.bout, b.who):
        return 'record_or_bout'
    if a.index01 + 1 != b.index01:
        return 's01_break'
    pause = b.t-a.end
    if not 0 < pause <= 3*S:
        return 'pause'
    if abs(a.ipi-b.ipi) > 0.10 + 1e-10:
        return 'pulse_step'
    if strict and not any(abs(dt-pause) <= 2*MS for dt in pairs.get((a.key, b.key, b.name), [])):
        return 'no_pair_support'
    return ''


def segments(marks, pairs, strict, veto=None):
    runs, breaks = [], Counter()
    last = None
    for m in marks:
        if not m.reason:
            reason = boundary(last, m, pairs, strict)
            if not reason and veto:
                reason = veto(last, m)
            if reason:
                breaks[reason] += 1
                runs.append([])
            runs[-1].append(m)
        last = m  # a missing, disputed or other-voice mark is always a barrier
    return runs, breaks
