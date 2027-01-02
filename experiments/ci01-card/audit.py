"""Read CI01 deployment 02 STREAMINFO without downloading the recordings."""
import hashlib
import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
BASE = 'sanctsound/audio/ci01/sanctsound_ci01_02/'
META = BASE + 'metadata/SanctSound_CI01_02.json'


def read(url, generation=None):
    headers = {'Range': 'bytes=0-41'} if generation else {}
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=headers), timeout=40) as r:
                if generation is None:
                    return r.read()
                data = r.read(43)
                if (r.status != 206 or len(data) != 42 or
                        r.headers['x-goog-generation'] != generation):
                    raise ValueError(url)
                return data
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def header(item):
    name, version = item
    data = read(ROOT + BUCKET + '/' + name, version)
    bits = int.from_bytes(data[18:26], 'big')
    count = bits % 2**36
    if (data[:4] != b'fLaC' or data[4] & 127 or data[5:8] != bytes([0, 0, 34])
            or bits >> 36 != (48000 << 8 | 15) or not count):
        raise ValueError(name)
    stamp = datetime.strptime('20' + name.split('_')[-1][:-5], '%Y%m%d%H%M%S')
    return stamp, count, name, version, data.hex()


def inventory():
    query = dict(prefix=BASE + 'audio/', fields='nextPageToken,items(name,generation)')
    items = []
    while True:
        page = json.loads(read(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(query)))
        items.extend((o['name'], o['generation']) for o in page['items']
                     if o['name'].endswith('.flac'))
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    with ThreadPoolExecutor(4) as pool:
        return sorted(pool.map(header, items))


def score(rows):
    dates = Counter(r[0].date() for r in rows)
    print(len(rows), len(dates), Counter(dates.values()))
    print('edges', rows[0][:2], rows[-1][:2])
    matches = []
    exceptional = Counter()
    for a, b in zip(rows, rows[1:]):
        if a[0] == b[0]:
            raise ValueError(a[0])
        gap = int((b[0] - a[0]).total_seconds()) * 48000 - a[1]
        if abs(gap) > 48000:
            exceptional[b[0].date()] += 1
            print(a[0], a[1], b[0], gap / 48000)
        if abs(gap - 21960 * 48000) <= 180 * 48000:
            matches.append(b[0])
    print('exceptional joins', sum(exceptional.values()), len(exceptional))
    if len(matches) != 1:
        print('inconclusive', len(matches))
        return
    offsets = [(datetime(2019, 3, 25, 23, 0, 9) - rows[0][0]).total_seconds(),
               (datetime(2019, 5, 31, 2, 54, 16) - matches[0]).total_seconds(),
               (datetime(2019, 8, 4, 2, 0, 9) - rows[-1][0]).total_seconds()
               - rows[-1][1] / 48000]
    print('offsets', offsets)
    for i in (None, 0, 1, 2):
        x = [t for j, t in enumerate(offsets) if j != i]
        print('omit', i, 'zero', max(map(abs, x)), 'best', (max(x)-min(x))/2)


if __name__ == '__main__':
    meta = read(ROOT + BUCKET + '/' + META)
    rows = inventory()
    digest = hashlib.sha256(meta)
    for row in rows:
        digest.update((' '.join(row[2:]) + '\n').encode())
    if digest.hexdigest() != '8ffe2ecfac0e3c89d4b5a65ed17aec0d22a2ffeb43fa8b9814df0795ced51993':
        raise ValueError('Changed inventory or metadata: ' + digest.hexdigest())
    print(digest.hexdigest())
    score(rows)
