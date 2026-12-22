"""Pinned, annotation-only inputs for T-1239. Time is in microseconds."""

import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from itertools import accumulate, combinations, pairwise
from pathlib import Path

import xlrd

S = 1_000_000
MANIFESTS = Path(__file__).resolve().parents[1]


@dataclass
class Mark:
    day: str
    tag: str
    rec: str
    line: int
    role: int | None
    t: int
    end: int
    gaps: tuple
    bad: bool


def checked(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f'Unexpected version of {path.name}')
    return path


def manifest(name):
    lines = (MANIFESTS / name).read_text('utf-8').splitlines()
    return {path: sha for sha, path in (line.split() for line in lines if line.strip())}


def day_of(year, tag):
    return (date(year, 1, 1) + timedelta(days=int(tag[2:5])-1)).isoformat()


def click_times(start, intervals):
    # Round the marks before testing gaps, including sub-microsecond ties.
    ts = [round(t*S) for t in accumulate(intervals, initial=start)]
    return ts, tuple(b-a for a, b in pairwise(ts))


def tag_rows(root):
    h = manifest('inputs.sha256')['S01/sperm-whale-dialogues.csv']
    sections = defaultdict(set)
    with checked(root / 'S01.csv', h).open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            sections[r['REC'][:6], Decimal(r['TsTo'])].add(r['REC'])
    h = manifest('wearer-join.sha256')['S19A/dswp-2014-2016-retagged-maor-2025.csv']
    moved = Counter()
    with checked(root / 'retag.csv', h).open(encoding='utf-8-sig', newline='') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag, rec, start = r['Tag'], r['REC'], Decimal(r['TsTo'])
            if rec == 'sw061b00':
                rec, = sections[tag, start]
                moved[rec] += 1
            role = {'1.0': 1, '0.0': 0, '': None}[r['Focal'].strip()]
            n = int(r['nClicks'])
            ts, gaps = click_times(start, (Decimal(r[f'ICI{i}']) for i in range(1, min(n, 41))))
            bad = role is None or n > 40 or any(g <= 0 for g in gaps)
            yield Mark(day_of(int(r['Date'][-4:]), tag), tag, rec, line, role,
                       ts[0], ts[-1], gaps, bad)
    if moved != {'sw061b002': 74, 'sw061b003': 724, 'sw061b004': 40}:
        raise ValueError(f'Unexpected S01 sections {moved}')


def may_rows(root, selected):
    files = {Path(p).name: h for p, h in manifest('inputs.sha256').items()
             if p.startswith('S04/')}
    launch = set(files)
    files.update({p: h for p, h in manifest('sensor-shape.sha256').items()
                  if p.endswith('.xls')})
    for name, h in sorted(files.items()):
        path = checked(root / 'S04' / name, h)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rec = path.stem
        tag = rec.split('_')[0]
        if (name in launch and rec not in {'sw140b_Coda_27', 'sw143a_Coda_8'}
                and all(x in (0, 1) for x in sheet.col_values(1)[1:])):
            selected.add(rec)
        for i in range(1, sheet.nrows):
            v = sheet.row_values(i)
            role = int(v[1]) if v[1] in (0, 1) else None
            ts = [round(Decimal.from_float(x)*S) for x in v[4:] if x != '']
            gaps = tuple(b-a for a, b in zip(ts, ts[1:]))
            bad = role is None or v[0] != len(ts) or any(g <= 0 for g in gaps)
            yield Mark(day_of(2018, tag), tag, rec, i+1, role, ts[0], ts[-1], gaps, bad)


def streams(root, inventory=False):
    rows = list(tag_rows(root))
    volumes = Counter((m.day, m.tag) for m in rows if m.role is not None)
    chosen = {d: min((t for day, t in volumes if d == day), key=lambda t: (-volumes[d, t], t))
              for d in {day for day, _ in volumes}}
    sheets = set()
    rows.extend(may_rows(root, sheets))
    # Check disputed identity even against tags or sheets omitted from scoring.
    claims = defaultdict(list)
    groups = defaultdict(list)
    for m in rows:
        if m.role == 1 and not m.bad:
            claims[m.day, len(m.gaps)].append(m)
        groups[m.day, m.tag, m.rec].append(m)
    for group in claims.values():
        for x, y in combinations(group, 2):
            if x.tag != y.tag and all(abs(a-b) <= 2000 for a, b in zip(x.gaps, y.gaps)):
                x.bad = y.bad = True

    for (day, tag, rec), marks in sorted(groups.items()):
        use = tag == chosen.get(day) or rec in sheets
        marks.sort(key=lambda m: (m.t, m.line))
        repeats = Counter(m.t for m in marks)
        for m in marks:
            m.bad |= repeats[m.t] > 1
        # A piece boundary is a retrospective censor, not a prediction feature.
        cuts = [0] + [i for i in range(1, len(marks)) if marks[i].t-marks[i-1].t > 15*S]
        for i, j in zip(cuts, cuts[1:]+[len(marks)]):
            part = marks[i:j]
            if inventory:
                print('VIEW', day, tag, rec, part[0].t, part[-1].t, len(part),
                      'flagged', sum(m.bad for m in part), 'score' if use else 'screen')
            if use:
                yield part
