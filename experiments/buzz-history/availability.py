"""T-1230 follow-up. Check time support and source inventories, never score outcomes."""

import argparse
import csv
import hashlib
import itertools
import json
import math
import re
import runpy
import warnings
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import rdata

SOURCE = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'buzz-direction/score.py'))


def checked(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Check release of {path.name}')
    return path


def norway(folder):
    used = {tuple(sorted(pair)) for members in (SOURCE['EARLY'] | SOURCE['LATE']).values()
            for pair in itertools.combinations(members, 2)}
    doubles = {('248a', '248b'), ('250a', '250b')}  # S164F
    for (file, sha), (who, clock) in zip(SOURCE['FILES'], [('Tag_ID', 'Start_UTC'), ('ind', 'datetime')]):
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore', 'Missing constructor for R class "POSIX')
            m = rdata.read_rda(checked(folder / file, sha))['mtab']
        spans = {}
        for label, g in m.groupby(who, observed=True):
            t = np.sort(g[clock].to_numpy(float))
            if not np.isfinite(t).all() or not np.allclose(np.diff(t), 60, rtol=0, atol=1e-5):
                raise ValueError(f'Check minute grid for {label}')
            spans[label] = t[0], t[-1] + 60
        print(file, 'rows / tags', len(m), len(spans))
        counts = Counter()
        for a, b in itertools.combinations(sorted(spans), 2):
            seconds = min(spans[a][1], spans[b][1]) - max(spans[a][0], spans[b][0])
            if seconds <= 0:
                continue
            pair = a[-4:], b[-4:]
            if pair in used:
                reason = 'used'
            elif pair in doubles:
                reason = 'same animal'
            elif {a, b} <= {'sw19_254a', 'sw19_255b', 'sw19_255c', 'sw19_255d'}:
                reason = 'shared Sep 12'
            else:
                raise ValueError(f'Investigate {a} {b}')
            counts[reason] += 1
            print(a, b, 'overlap min', round(seconds/60, 3), reason)
        print('pairs', sum(counts.values()), dict(counts))


def inventories(folder):
    inv = checked(folder/'inventory.txt', '4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6')
    groups = defaultdict(list)
    with inv.open(encoding='utf-8') as f:
        reader = csv.reader(f, delimiter=' ')
        next(reader)  # Extra R row number in the body.
        for _, tag, area, year, *_ in reader:
            groups[area, year, tag[5:8]].append(tag)
    print('S300T entries / region-year-day groups with multiple labels',
          sum(map(len, groups.values())), sum(len(g) > 1 for g in groups.values()))

    files = json.loads((folder/'s06.json').read_text('utf-8'))
    # Ignore changing download links. Bind the list to names and provider digests.
    lines = sorted(r['filename']+' '+r['content_details']['sha256_hash']+'\n' for r in files)
    if hashlib.sha256(''.join(lines).encode()).hexdigest() != (
            '769e16d8c193a5ab82d3004b9a880777e56e1402488bd10e760ad606040b0c6d'):
        raise ValueError('Check S06 version 2 inventory')
    sensors = {r['filename'].split('prh')[0] for r in files if r['filename'].endswith('.mat')}
    wav = Counter(re.search(r'__(\d{8})_', r['filename'])[1] for r in files if r['filename'].endswith('.wav'))
    print('S06 sensor files / WAVs by date', len(sensors), dict(wav))
    for (area, year, day), tags in sorted(groups.items()):
        if area == 'Dominica' and len(tags) > 1:
            print('Dominica', year, day, 'exact PRH names / labels', len(sensors.intersection(tags)), len(tags))

    manifest = checked(folder/'manifest.csv', 'd261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d')
    with manifest.open(encoding='utf-8') as f:
        index = {r['path']: r for r in csv.DictReader(f)}
    for rel, key in [('dswp/buzz_events.csv', 'deployment_id'), ('ceti2024/buzz_features.csv', 'unit_id')]:
        record = index['data/'+rel]
        with checked(folder/Path(rel).name, record['sha256']).open(encoding='utf-8') as f:
            reader = csv.DictReader(f)
            ids = [r[key] for r in reader]
            print(rel, 'rows / distinct', key, len(ids), len(set(ids)), 'fields', *reader.fieldnames)


def field_times():
    # Mathias (2012), III.10.1.b-h. HHMM, with 24 hours added after midnight.
    records = [(18, '97', 1200, 1600), (18, '33', 1300, 1815),
               (20, '26', 1115, 1345), (20, '97', 1150, 1345), (20, '47', 1240, 1930),
               (20, '08', 1500, 3400), (20, '26', 1504, 3350)]

    def minutes(t):
        return 60*(t//100) + t%100

    for (day, a, start, end), (other, b, begin, stop) in itertools.combinations(records, 2):
        overlap = minutes(min(end, stop)) - minutes(max(start, begin))
        if day == other and a != b and overlap > 0:
            print('Alaska July', day, a, b, 'nominal overlap min', overlap)
    # S174G Table 3.2.2. Grant the shorter tag 54 whole bins for 0.89 h.
    n = math.ceil(0.89 * 60)
    print('Gulf 239b as B / as A / combined upper bound', n-5, n-4, (n-5)+(n-4))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('minutes', type=Path, help='S148M and S160W directory')
    parser.add_argument('inventory', type=Path, help='external catalogue and release files')
    args = parser.parse_args()
    norway(args.minutes)
    inventories(args.inventory)
    field_times()
