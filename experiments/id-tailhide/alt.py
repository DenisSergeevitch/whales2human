"""Rebuild the common roster and apply the original naming program."""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import numpy as np
import openpyxl

root = Path(__file__).resolve().parents[1]
old = runpy.run_path(str(root/'tag-names/tag_names.py'))


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Input checksum mismatch')
    return path


def rows(path, digest):
    with checked(path, digest).open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def load(photo, s19a):
    down = defaultdict(lambda: defaultdict(list))
    book = openpyxl.load_workbook(checked(photo, old['SHA']), read_only=True, data_only=True)
    records = book.worksheets[0].iter_rows(values_only=True)
    header = next(records)
    for record in records:
        r = dict(zip(header, record))
        t, w = r['DateTime'], r['IDN']
        if w not in (None, 0, '0') and str(r['Part'] or '').strip().upper() in old['DIVE']:
            down[t.date().isoformat()][str(w)].append(t.hour*3600 + t.minute*60 + t.second)
    book.close()
    votes = defaultdict(Counter)
    for r in rows(s19a, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'):
        if float(r['Focal'] or 0):
            votes[r['Tag'][2:]][str(int(float(r['IDN'])))] += 1
    dives, wear = defaultdict(list), {}
    for r in rows(root/'labels-use/dives.csv',
                  '0b0cc639d2a9dccf965b1536e9c64f4a338645a966128b54476b2ae7e0f00e6a'):
        dives[r['tag']].append((float(r['start_s']), float(r['end_s'])))
    for r in rows(root/'behaviour-labels/deployments.csv',
                  'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'):
        tag = r['tag']
        day = old['DAY'].get(tag[5:8])
        if day and day[2:4] == tag[2:4]:
            wear[tag] = float(r['on_whale_s']), float(r['off_whale_s'])
    return down, votes, {k: np.array(v) for k, v in dives.items()}, wear


class NoClock(Exception):
    pass


def safe_max(values, **kwargs):
    # name uses max(S, key=...) for clock search and max(rest) for competition.
    if not values and 'key' in kwargs:
        raise NoClock
    return max(values, default=0, **kwargs)


def decision(tag, day, photos, dives, wear, proxy):
    if not photos:
        return 'empty'
    try:
        best, _, table, other = old['name'](tag, {day: photos}, dives, wear)
    except NoClock:
        return 'no_clock'
    if not table:
        return 'no_table'
    if table[0][0] >= 3 and table[0][0] > other:
        return 'proxy' if best == proxy else 'other'
    return 'open'


def main(photo, s19a):
    down, votes, dives, wear = load(photo, s19a)
    roster = []
    missing = Counter()
    for tag in sorted(wear):
        day = old['DAY'][tag[5:8]]
        if not votes[tag[5:]]:
            missing['vote'] += 1
            continue
        proxy = votes[tag[5:]].most_common(1)[0][0]
        if proxy not in down[day]:
            missing['photo'] += 1
            continue
        roster.append((tag, day, proxy))
    print('total no_vote no_dive_photo eligible')
    print(len(wear), missing['vote'], missing['photo'], len(roster))
    print('model tag full hidden')
    for mode, cams in [('parent', old['TWO']), ('single', {})]:
        counts = Counter()
        with patch.dict(old['name'].__globals__, TWO=cams, max=safe_max):
            for tag, day, proxy in roster:
                photos = down[day]
                reduced = {w: t for w, t in photos.items() if w != proxy}
                full, hide = [decision(tag, day, p, dives, wear, proxy) for p in (photos, reduced)]
                counts[full, hide] += 1
                print(mode, tag, full, hide)
        for (full, hide), n in sorted(counts.items()):
            print(mode, 'count', full, hide, n)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
