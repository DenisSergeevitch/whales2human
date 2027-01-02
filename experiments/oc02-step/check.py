"""Replay OC02 in memory. Print derived rows with --extract."""
import csv
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

import numpy as np

ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
BASE = 'sanctsound/audio/oc02/sanctsound_oc02_01/'
URL = ROOT + BUCKET + '/' + BASE
TABLE = Path(__file__).with_name('levels.csv')


def fetch(url, *args):
    return subprocess.check_output(['curl', '-fsS', '--retry', '3', '--max-time', '90',
                                    '--max-filesize', '2097152', *args, url])


def inventory():
    meta = fetch(URL + 'metadata/SanctSound_OC02_01.json')
    assert sha256(meta).hexdigest() == '247e8d9fa6c2ee84540021ce3df1b4ee086dd2af854aa5a82a417ad04c7b455a'
    query = dict(prefix=BASE + 'audio/', fields='items(name,generation),nextPageToken')
    files = {}
    while True:
        page = json.loads(fetch(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(query)))
        for item in page['items']:
            name = item['name'].split('/')[-1]
            if name.lower().endswith('.flac'):
                stamp = datetime.strptime(name.split('_')[-1], '%Y%m%dT%H%M%SZ.flac')
                assert stamp not in files
                files[stamp] = name, item['generation']
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    selected = []
    for start in (datetime(2019, 3, 10, 12), datetime(2019, 4, 9, 12)):
        for day in range(14):
            noon = start + timedelta(days=day)
            stamp = min(files, key=lambda t: (abs(t - noon), t))
            assert abs(stamp - noon) <= timedelta(hours=2)
            selected.append(files[stamp])
    return selected


def measure(job):
    (name, generation), pin = job
    data = fetch(URL + 'audio/' + name + '?generation=' + generation, '-r', '0-2097151')
    assert len(data) == 2097152 and data[:4] == b'fLaC'
    digest = sha256(data).hexdigest()
    if pin:
        assert [name, generation, digest] == pin[:3]
    assert int.from_bytes(data[18:26], 'big') >> 36 == (48000 << 8) + 15
    raw = subprocess.check_output(['flac', '-d', '--totally-silent', '--force-raw-format',
                                   '--endian=little', '--sign=signed', '--until=576000',
                                   '-c', '-'], input=data)
    assert len(raw) == 1152000
    x = np.frombuffer(raw, '<i2')[96000:].reshape(100, 4800) / 32768
    window = np.hanning(4800)
    spectrum = abs(np.fft.rfft((x - x.mean(axis=1, keepdims=True)) * window)) ** 2
    powers = spectrum[:, 70:430].reshape(100, 36, 10).sum(axis=2)
    assert np.all(powers > 0)
    levels = 10 * np.log10(np.median(powers, axis=0))
    if pin:
        np.testing.assert_allclose(levels, np.array(pin[3:], float), atol=1e-5, rtol=0)
    return [name, generation, digest, *['%.6f' % v for v in levels]]


def score(rows):
    levels = np.array([r[3:] for r in rows], float)
    assert levels.shape == (28, 36)
    # Third difference starts at the 900 Hz boundary.
    edges = -0.5 * np.diff(levels, n=3, axis=1)
    oriented = []
    for first in (1, 11, 21):
        med = np.median(edges[:14, first:first+11], axis=0)
        j = np.argmax(abs(med))
        print(900 + (first+j)*100, round(float(med[j]), 4))
        oriented.append(edges[14:, first+j] * (-1 if med[j] < 0 else 1))
    low, middle, high = oriented
    wins = (middle >= 3) & (middle > low) & (middle > high)
    for row, values, win in zip(rows[14:], np.array(oriented).T, wins):
        print(row[0].split('_')[-1][:8], *values.round(3), int(win))
    print('weeks', wins[:7].sum(), wins[7:].sum(), 'total', wins.sum())


if __name__ == '__main__':
    header = ['file', 'generation', 'sha256', *range(700, 4300, 100)]
    if '--extract' in sys.argv:
        pins = [None] * 28
    else:
        with TABLE.open() as f:
            reader = csv.reader(f)
            assert next(reader) == list(map(str, header))
            pins = list(reader)
        assert len(pins) == 28
    if '--extract' in sys.argv or '--verify' in sys.argv:
        with ThreadPoolExecutor(2) as pool:
            rows = list(pool.map(measure, zip(inventory(), pins)))
        if '--extract' in sys.argv:
            csv.writer(sys.stdout, lineterminator='\n').writerows([header, *rows])
            sys.exit()
    score(pins)
