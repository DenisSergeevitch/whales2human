"""Recount anonymous coverage in the original file. Python standard library only."""
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from sys import argv
from xml.etree import ElementTree as XML
from zipfile import ZipFile

DIGEST = '0168ccd1aefaeb639f349be4db977dc1b4322ef0dc93e7b3e86efcb92a59fbf9'


def rows(path):
    source = Path(path).read_bytes()
    if sha256(source).hexdigest() != DIGEST:
        raise ValueError('Use the unmodified published file')
    with ZipFile(BytesIO(source)) as z:
        shared = [''.join(i.itertext()) for i in
                  XML.fromstring(z.read('xl/sharedStrings.xml')).findall('{*}si')]
        sheet = XML.fromstring(z.read('xl/worksheets/sheet1.xml'))
    records = iter(sheet.iterfind('.//{*}row'))
    next(records)  # fixed header of the digest-pinned sheet
    for row in records:
        cells = {}
        for cell in row.findall('{*}c'):
            value = cell.findtext('{*}v', '')
            if not value:
                continue
            col = cell.attrib['r'].rstrip('0123456789')
            if col not in tuple('ABCDEFGHIJ') or col in cells:
                raise ValueError('Unexpected worksheet structure')
            if cell.get('t') == 's':
                value = shared[int(value)]
            if value.strip().lower() in {'', 'na', 'n/a', '#n/a', 'nan'}:
                continue
            number = Decimal(value)
            if number.is_finite():
                cells[col] = number
        if not cells:
            continue
        if 'E' not in cells:
            raise ValueError('Missing clock')
        # Retain only timing, encounter membership and availability flags.
        yield (cells['E'], cells.get('F'), set('ABG') <= cells.keys(),
               set('HIJ') <= cells.keys(), set('CD') <= cells.keys(),
               not set('HIJ').isdisjoint(cells))


def groups(path):
    runs = []
    seen = set()
    for entry in rows(path):
        if entry[0] in seen:
            raise ValueError('Duplicate time')
        seen.add(entry[0])
        if not runs or abs(entry[0]-runs[-1][-1][0]-2) > Decimal('0.001'):
            runs.append([])
        runs[-1].append(entry)
    labels = [{v[1] for v in group if v[1] is not None} for group in runs]
    if len(runs) != 4 or any(len(s) != 1 for s in labels) or len(set.union(*labels)) != 4:
        raise ValueError('Cannot establish four distinct encounters')
    return runs


def count(group):
    n = len(group)
    a = {i for i,v in enumerate(group) if v[2]}
    b = {i for i,v in enumerate(group) if v[3]}
    m = {i for i,v in enumerate(group) if v[4]}
    u = a & b
    now = m & u
    prior = now & {i+1 for i in u}
    usable = prior & {i-1 for i in u}
    # Check with a direct sliding window. No wrapping across encounters.
    actual = [i for i in range(1,n-1) if group[i][4]
              and all(r[2] and r[3] for r in group[i-1:i+2])]
    if actual != sorted(usable):
        raise ArithmeticError('Different centre counts')
    return (n, len(a), sum(v[5] for v in group), len(b), len(u), len(m),
            len(m-now), len(now-prior), len(prior-usable), len(usable))


def main(path):
    table = [count(group) for group in groups(path)]
    print('SHA-256', DIGEST)
    print('run rows first any-second second paired acoustic lost-now lost-before lost-after usable')
    for i, row in enumerate(table):
        print(chr(65+i), *row)
    print('all', *map(sum,zip(*table)))
    print('encounters with at least six usable centres',sum(r[-1]>=6 for r in table),'of 4')
    print('primary coverage', 'sufficient' if min(r[-1] for r in table)>=6 else 'insufficient')


if __name__ == '__main__':
    main(argv[1])
