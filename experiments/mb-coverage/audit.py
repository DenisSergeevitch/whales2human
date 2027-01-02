"""Replay T-5748 from pinned FLAC headers or fetch them again with --live."""
import json
import sys
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
RATE = 96000
BEGIN = datetime(2018, 11, 16)
GRID = range(336)
SITES = ('MB01', 'MB02')


def fetch(path, header=False):
    req = Request(ROOT + path, headers={'Range': 'bytes=0-41'} if header else {})
    with urlopen(req, timeout=45) as r:
        if header and r.status != 206:
            raise ValueError('Range unavailable')
        return r.read(43 if header else -1)


def stamp(key):
    return datetime.strptime(key.split('_')[-1], '%Y%m%dT%H%M%SZ.flac')


def collect(site):
    base = f'sanctsound/audio/{site.lower()}/sanctsound_{site.lower()}_01/'
    meta = fetch(BUCKET + '/' + base + f'metadata/SanctSound_{site}_01.json')
    query = dict(prefix=base+'audio/', fields='nextPageToken,items(name,generation)')
    rows = []
    while True:
        page = json.loads(fetch(f'storage/v1/b/{BUCKET}/o?' + urlencode(query)))
        rows.extend((r['name'], r['generation']) for r in page['items']
                    if r['name'].endswith('.flac'))
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    listing = ''.join(f'{k} {g}\n' for k, g in sorted(rows))
    print(site, len(rows), sha256(meta).hexdigest(), sha256(listing.encode()).hexdigest())
    for k, g in sorted(rows):
        if -1 <= (stamp(k) - BEGIN).days < 7:
            h = fetch(f'{BUCKET}/{k}?generation={g}', True)
            if len(h) != 42 or h[:8] != b'fLaC\x00\x00\x00\x22':
                raise ValueError(k)
            field = int.from_bytes(h[18:26], 'big')
            n = field % (1 << 36)
            if field >> 44 != RATE or (field >> 41) & 7 or not n:
                raise ValueError(k)
            print(k.split('/')[-1], g, n, sha256(h).hexdigest())


def score(intervals, trim, single=False):
    spans = []
    for a, b in sorted(intervals):
        a, b = a + trim*RATE, b - trim*RATE
        if a >= b:
            continue
        if spans and not single and a <= spans[-1][1]:
            spans[-1] = spans[-1][0], max(b, spans[-1][1])
        else:
            spans.append((a, b))
    return {i for i in GRID if any(a <= (1800*i-300)*RATE and
                                   (1800*i+300)*RATE <= b for a, b in spans)}


def check(rows):
    # Independent complement using absolute microseconds scaled by 96
    # (one sample = 1000 units). Require exterior coverage of the grid.
    def ticks(t):
        return ((t.toordinal()*24+t.hour)*3600+t.minute*60+t.second)*96000000

    spans = sorted((ticks(t), ticks(t)+1000*n) for t, n in rows)
    end = spans[0][1]
    assert spans[0][0] <= ticks(BEGIN-timedelta(minutes=5))
    missed = set()
    for start, stop in spans[1:]:
        if start > end:
            for i in GRID:
                left = BEGIN + timedelta(minutes=30*i-5)
                if ticks(left) < start and ticks(left+timedelta(minutes=10)) > end:
                    missed.add(i)
        end = max(end, stop)
    assert end >= ticks(BEGIN+timedelta(days=7, minutes=-25))
    return set(GRID)-missed


def excess(rows):
    # Post hoc. Include joins whose later filename falls in the week.
    rows = sorted(rows)
    first = max(i for i, (t, _) in enumerate(rows) if t < BEGIN)
    chain = rows[first:]
    residuals = [n - RATE*int((b-a).total_seconds())
                 for (a, n), (b, _) in zip(chain, chain[1:])]
    elapsed = int((chain[-1][0]-chain[0][0]).total_seconds())
    total = sum(n for _, n in chain[:-1])
    assert total - RATE*elapsed == sum(residuals)
    print('joins, min/max samples, above 1 s, total samples, elapsed s, excess s',
          len(residuals), min(residuals), max(residuals),
          sum(x > RATE for x in residuals), total, elapsed, sum(residuals)/RATE)


def report(lines):
    for label, trim in [('union', 0), ('single', 0), ('trim', 1), ('expand', -1)]:
        paired = set(GRID)
        for site in SITES:
            rows = [(stamp(k), int(n)) for k, _, n, _ in lines if k.startswith('SanctSound_'+site)]
            spans = []
            for t, n in rows:
                a = int((t-BEGIN).total_seconds())*RATE
                spans.append((a, a+n))
            hits = score(spans, trim, label == 'single')
            if label == 'union':
                assert hits == check(rows)
                excess(rows)
            print(label, site, len(rows), len(hits), 'misses', sorted(set(GRID)-hits))
            paired &= hits
        daily = [sum(i//48 == d for i in paired) for d in range(7)]
        print(label, len(paired), daily, len(paired)-max(daily), len(paired)-min(daily))


if __name__ == '__main__':
    if sys.argv[1:] == ['--live']:
        for station in SITES:
            collect(station)
    else:
        data = Path(__file__).with_name('pins.txt').read_bytes()
        if sha256(data).hexdigest() != '2f7e8a9874344210171758dfe47aad9cb311c03fc2ca7565191b9ee424e7ec96':
            raise ValueError('Changed snapshot')
        report([line.split() for line in data.decode().splitlines()])
