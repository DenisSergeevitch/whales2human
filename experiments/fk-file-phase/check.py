"""Compare file starts with FLAC durations. --fetch verifies the frozen inventory."""
import csv
import re
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
TABLE = Path(__file__).with_name('headers.csv')
RATE = 48000


def read(url, *args):
    return subprocess.check_output(['curl', '-fsS', '--retry', '4', '--max-time', '45',
                                    *args, url])


def stamp(name):
    value, = re.findall(r'[0-9]{8}T[0-9]{6}Z', name)
    return datetime.strptime(value, '%Y%m%dT%H%M%SZ')


def inventory(site):
    prefix = f'sanctsound/audio/{site}/sanctsound_{site}_01/audio/'
    query = dict(prefix=prefix, fields='items(name,generation),nextPageToken')
    rows = []
    while True:
        page = json.loads(read(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(query)))
        rows.extend((i['name'], i['generation']) for i in page['items']
                    if i['name'].lower().endswith('.flac'))
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    rows.sort(key=lambda r: stamp(r[0]))
    dates = [stamp(r[0]).strftime('%Y%m%d') for r in rows]
    return rows[dates.index('20181219'):dates.index('20190327') + 1]


def header(item):
    path, generation = item
    data = read(ROOT + BUCKET + '/' + path + '?generation=' + generation,
                '-r', '0-41', '--max-filesize', '42')
    assert len(data) == 42 and data[:4] == b'fLaC' and data[4] & 127 == 0
    assert int.from_bytes(data[5:8], 'big') == 34
    info = int.from_bytes(data[18:26], 'big')
    assert info >> 36 == (RATE << 8) + 15
    return [path.split('/')[-1], generation, sha256(data).hexdigest(), str(info % 2**36)]


def report(site, rows):
    starts = [stamp(r[0]) for r in rows]
    samples = [int(r[3]) for r in rows]
    gaps = [int((b-a).total_seconds()) for a, b in zip(starts, starts[1:])]
    assert min(gaps) > 0 and min(samples) > 0
    lengths = samples[:-1]
    print(site, len(gaps), 'joins')
    for label, model in [('six hours', [21600*RATE]*len(gaps)), ('duration', lengths),
                         ('rotated', lengths[1:] + lengths[:1])]:
        errors = [(d*RATE-n)/RATE for d, n in zip(gaps, model)]
        worst = max(range(len(errors)), key=lambda i: abs(errors[i]))
        day = starts[worst].date()
        print(label, 'sum', sum(errors), 'misses at 2s, 1s',
              *[sum(abs(e) > t for e in errors) for t in (2, 1)],
              'worst', starts[worst], errors[worst], 'without date',
              max(abs(e) for t, e in zip(starts, errors) if t.date() != day))
        if label == 'duration':
            for t, d, e in zip(starts, gaps, errors):
                if abs(e) > 2 or abs(d-21600) > 60:
                    print(t, d, d-e, e)
    return sum(gaps), sum(lengths)/RATE, len(gaps)*21600


def main():
    sites = ['fk01', 'fk02']
    if sys.argv[1:] in (['--fetch'], ['--extract']):
        jobs = [item for site in sites for item in inventory(site)]
        with ThreadPoolExecutor(6) as pool:
            actual = list(pool.map(header, jobs))
        if '--extract' in sys.argv:
            writer = csv.writer(sys.stdout, lineterminator='\n')
            writer.writerow(['file', 'generation', 'sha256_42', 'samples'])
            writer.writerows(actual)
            return
    assert sha256(TABLE.read_bytes()).hexdigest() == (
        "d0639292bc3cb20320f3afd9130f6108764ad5f5c59e9ef8826b9efd2f682fa6")
    with TABLE.open() as f:
        rows = list(csv.reader(f))[1:]
    if '--fetch' in sys.argv:
        assert actual == rows
    a, b = [report(s, [r for r in rows if r[0].split('_')[1].lower() == s]) for s in sites]
    print('FK01 minus FK02 elapsed, duration, grid', [x-y for x, y in zip(a, b)])


if __name__ == '__main__':
    main()
