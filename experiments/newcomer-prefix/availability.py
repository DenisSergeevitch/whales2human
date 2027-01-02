"""Independent recording and time-compatibility counts. No movement fields used.

python3 -IB experiments/newcomer-prefix/availability.py [private-H.csv]
Without H, check only the recording inventory. The local index documents
release membership. It cannot verify the contents of a remote detection file.
"""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
import gzip
from hashlib import sha256
import io
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parents[1]
RECORDERS = dict(ble501='BLE2017-501', ble508='BLE2018-508',
                 ble705='BLE2019-705', sav509='SAV2018-509')
PINS = {
    'newcomer-course/whales.csv': '64e8500100623e70b4159d69671172af22b68cccdb6cd3f719c33e9e25dbd25f',
    'newcomer-course/context.csv': 'e15ca7416baf4566a85cd0c02237771c093d321159ffd5949a31db589446f3f0',
    'dive-starts/recordings.csv': 'a9a69d44b38319fc5532dfd813c3f4357f77772ec9bd398707ddb0f8aafe69af',
    'whale-minutes/recordings/BLE2017-501.csv.gz': 'e31a3860b1fd020433289dcb82b773e83ca926cd85b7fec1ecc375a425f49949',
    'whale-minutes/recordings/BLE2018-508.csv.gz': '74ac7bf7e8d43611ffc377dd409e904f3d1c1fd254fa5f58598e7584d653b518',
    'whale-minutes/recordings/BLE2019-705.csv.gz': '3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627',
    'whale-minutes/recordings/SAV2018-509.csv.gz': 'd60a80d88a271aba925eaa0ba9907e95762e0508076185078e17c355b36df2af',
}


def rows(name):
    data = (BASE/name).read_bytes()
    if sha256(data).hexdigest() != PINS[name]:
        raise ValueError('Unexpected table version ' + name)
    if name.endswith('.gz'):
        data = gzip.decompress(data)
    yield from csv.DictReader(io.StringIO(data.decode('utf-8')))


def integer(text):
    number = Decimal(text)
    if number != int(number):
        raise ValueError('Expected a rounded integer')
    return int(number)


def catalogue():
    # Recover the file's UTC second from the rounded decimal hour. Require
    # agreement with the forward map as well as a single inventory entry.
    out = Counter()
    for r in rows('dive-starts/recordings.csv'):
        site, amar = r['recorder'].split('_')
        dep = site + amar.removeprefix('amar')
        if dep in RECORDERS:
            device, stamp, ext = r['recording'].split('.')
            assert device.lower() == amar and ext == 'flac'
            out[dep,stamp] += 1
    return out


def original():
    files = catalogue()
    starts = {}
    for r in rows('newcomer-course/context.csv'):
        if r['deployment'] == 'ble384':
            continue
        dep, day, hour = r['deployment'], r['day'], r['hour']
        assert dep in RECORDERS
        elapsed = round(Decimal(hour)*3600)
        assert f'{elapsed/3600:.4f}' == hour
        midnight = datetime.strptime(day,'%Y%m%d')
        sec = elapsed-(midnight-datetime(2018,1,1)).days*86400
        assert 0 <= sec < 86400
        stamp = f'{day}T{sec//3600:02d}{sec//60%60:02d}{sec%60:02d}Z'
        if files[dep,stamp] != 1:
            raise ValueError(f'{dep} {stamp} has {files[dep,stamp]} catalogue matches')
        key = dep,day,hour,r['newcomer']
        assert key not in starts
        starts[key] = stamp,integer(r['start'])
    data = []
    for r in rows('newcomer-course/whales.csv'):
        if r['deployment'] != 'ble384':
            key = tuple(r[k] for k in ('deployment','day','hour','newcomer'))
            r['stamp'],r['start'] = starts[key]
            data.append(r)
    cases = group(data, rebuilt=False)
    assert len(cases) == len(starts) == 120
    assert len({k[:2] for k in cases}) == 77
    return cases


def group(data, rebuilt=True):
    # Local IDs separate tracks only inside each source and recording.
    new, hunter = {}, defaultdict(dict)
    slots = defaultdict(list)
    for r in data:
        dep, stamp, b = key = r['deployment'], r['stamp'], r['newcomer']
        a, end = r['whale'], integer(r['heard_on'])
        start = integer(r['start'])
        assert b and a and stamp[:8] == r['day'] and dep in RECORDERS
        if r['role'] == 'new':
            assert b == a and key not in new and end >= 60
            assert not rebuilt or integer(r['k']) == -1
            new[key] = start,end
        else:
            assert r['role'] == 'hunter' and a != b and end >= 30
            assert hunter[key].setdefault(a,end) == end
            slots[key,a].append((start,integer(r['k']) if rebuilt else None))
    assert new.keys() == hunter.keys()
    for (key,a), fits in slots.items():
        assert len(fits) in (1,2) and all(t == new[key][0] for t,_ in fits)
        if rebuilt:
            ks = {k for _,k in fits}
            assert len(ks) == len(fits) and ks <= {0,1}
    return {key:(v,hunter[key]) for key,v in new.items()}


def inventory(cases):
    targets = {k[:2] for k in cases}
    available = set()
    print('deployment targets indexed nonempty')
    for dep, archive in RECORDERS.items():
        wanted = {k for k in targets if k[0] == dep}
        seen = {}
        for r in rows(f'whale-minutes/recordings/{archive}.csv.gz'):
            key = dep,r['recording']
            if key in wanted:
                assert key not in seen
                seen[key] = int(r['clicks'])
        print(dep,len(wanted),len(seen),sum(n>0 for n in seen.values()))
        available.update(seen)
    missing = sorted(targets-available)
    for dep,stamp in missing:
        print('missing',dep,stamp)
    print('targets',len(targets),'indexed',len(available),'missing',len(missing),
          '>=60 indexed',len(available)>=60)
    return available


def buckets(cases):
    out = defaultdict(list)
    for (dep,stamp,_),(b,hunters) in cases.items():
        out[dep,stamp,b].append(Counter(hunters.values()))
    return out


def compare(original, rebuilt):
    old, new = buckets(original), buckets(rebuilt)
    shared = set(old) & set(new)
    both = [k for k in shared if len(old[k]) == len(new[k]) == 1]
    print('B original rebuilt uniquely compatible ambiguous shared keys',
          len(original),len(rebuilt),len(both),len(shared)-len(both))
    counts = Counter()
    for key in both:
        a,b = old[key][0],new[key][0]
        # One hunter per distinct local ID irrespective of the number of slots.
        matches = sum(a[x] == b[x] == 1 for x in a.keys() & b.keys())
        counts.update(original=sum(a.values()),rebuilt=sum(b.values()),matched=matches,
                      with_match=int(matches>0))
    print('hunters within compatible B, original rebuilt uniquely compatible',
          counts['original'],counts['rebuilt'],counts['matched'])
    print('compatible B with at least one compatible hunter',counts['with_match'])


if __name__ == '__main__':
    if len(sys.argv)>2:
        raise SystemExit(__doc__)
    cases = original()
    available = inventory(cases)
    if len(available)<60:
        raise SystemExit('Insufficient recording coverage')
    if len(sys.argv)==2:
        with Path(sys.argv[1]).open(newline='') as f:
            h = group(csv.DictReader(f))
        assert all(key[:2] in available for key in h)
        compare(cases,h)
