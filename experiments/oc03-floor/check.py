"""Replay OC03 in memory. Print derived rows with --extract."""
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
BASE = 'sanctsound/audio/oc03/sanctsound_oc03_02/'
URL = ROOT + BUCKET + '/' + BASE
TABLE = Path(__file__).with_name('levels.csv')


def fetch(url, *args):
    return subprocess.check_output(['curl', '-fsS', '--retry', '3', '--max-time', '90',
                                    '--max-filesize', '2097152', *args, url])


def inventory():
    meta = fetch(URL + 'metadata/SanctSound_OC03_02.json')
    assert sha256(meta).hexdigest() == '4dc2c459c1e3e0cbfe718e4f5c464d1f195fd68f951a512a4f38f412609ccbee'
    query = dict(prefix=BASE + 'audio/', fields='items(name,generation),nextPageToken')
    files = {}
    while True:
        page = json.loads(fetch(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(query)))
        for item in page['items']:
            name = item['name'].split('/')[-1]
            if name.lower().endswith('.flac'):
                stamp = datetime.strptime(name.split('_')[-1], '%y%m%d%H%M%S.flac')
                assert stamp not in files
                files[stamp] = name, item['generation']
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    selected = []
    for week in range(3):
        for day in range(2, 8):
            for hour in (3, 9, 15, 21):
                target = datetime(2019, 11, day + 7 * week, hour)
                same = [t for t in files if t.date() == target.date()]
                stamp = min(same, key=lambda t: (abs(t - target), t))
                assert abs(stamp - target) <= timedelta(hours=3)
                selected.append(files[stamp])
    assert len(set(selected)) == 72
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
    powers = np.stack([spectrum[:, i:i+400].sum(axis=1) for i in (1600, 400)])
    medians = np.median(powers, axis=1)
    assert np.all(medians > 0)
    levels = 10 * np.log10(medians)
    if pin:
        np.testing.assert_allclose(levels, np.array(pin[3:], float), atol=1e-5, rtol=0)
    return [name, generation, digest, *['%.6f' % v for v in levels]]


def score(rows):
    levels = np.array([r[3:] for r in rows], float)
    levels = np.rint(levels * 1e6).astype(np.int64)
    ordered = np.sort(levels.reshape(3, 6, 4, 2), axis=2)
    for i, label in enumerate(('range', 'middle')):
        spread = ordered[:, :, 3-i] - ordered[:, :, i]
        diff = spread[1:] - spread[0]
        high, low = diff.transpose(2, 0, 1)
        wins = ((high >= 3000000) & (high > low)).all(axis=0)
        print(label, 'later minus first in dB, high then low per week')
        for day, delta, win in zip(range(2, 8), diff.transpose(1, 0, 2), wins):
            print(day, (delta.flatten()/1e6).round(3), int(win))
        print('total', wins.sum(), 'omit one', wins.sum() - wins.astype(int))


if __name__ == '__main__':
    header = ['file', 'generation', 'sha256', 'high_db', 'low_db']
    if '--extract' in sys.argv:
        pins = [None] * 72
    else:
        with TABLE.open() as f:
            reader = csv.reader(f)
            assert next(reader) == list(map(str, header))
            pins = list(reader)
        assert len(pins) == 72
    if '--extract' in sys.argv or '--verify' in sys.argv:
        with ThreadPoolExecutor(2) as pool:
            rows = list(pool.map(measure, zip(inventory(), pins)))
        if '--extract' in sys.argv:
            csv.writer(sys.stdout, lineterminator='\n').writerows([header, *rows])
            sys.exit()
    score(pins)
