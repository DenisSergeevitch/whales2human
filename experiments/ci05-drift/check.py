"""Replay CI05 versus CI04 in memory. Print derived rows with --extract."""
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
TABLE = Path(__file__).with_name('levels.csv')


def fetch(url, *args):
    return subprocess.check_output(['curl', '-fsS', '--retry', '3', '--max-time', '90',
                                    '--max-filesize', '2097152', *args, url])


def inventory(site, digest):
    base = f"sanctsound/audio/{site.lower()}/sanctsound_{site.lower()}_01/"
    url = ROOT + BUCKET + "/" + base
    meta = fetch(url + f'metadata/SanctSound_{site}_01.json')
    assert sha256(meta).hexdigest() == digest
    query = dict(prefix=base + 'audio/', fields='items(name,generation),nextPageToken')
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
    for start in (datetime(2018, 11, 17, 12), datetime(2018, 12, 1, 12),
                  datetime(2018, 12, 22, 12)):
        for day in range(7):
            noon = start + timedelta(days=day)
            stamp = min(files, key=lambda t: (abs(t - noon), t))
            assert abs(stamp - noon) <= timedelta(hours=2)
            selected.append((url, *files[stamp]))
    return selected


def measure(job):
    (url, name, generation), pin = job
    data = fetch(url + 'audio/' + name + '?generation=' + generation, '-r', '0-2097151')
    assert len(data) == 2097152 and data[:4] == b'fLaC'
    digest = sha256(data).hexdigest()
    if pin:
        assert [name, generation, digest] == pin[:3]
    assert int.from_bytes(data[18:26], 'big') >> 36 == (96000 << 8) + 15
    raw = subprocess.check_output(['flac', '-d', '--totally-silent', '--force-raw-format',
                                   '--endian=little', '--sign=signed', '--until=1152000',
                                   '-c', '-'], input=data)
    assert len(raw) == 2304000
    x = np.frombuffer(raw, '<i2')[192000:].reshape(10, 96000) / 32768
    window = np.hanning(96000)
    spectrum = abs(np.fft.rfft((x - x.mean(axis=1, keepdims=True)) * window)) ** 2
    powers = np.stack([spectrum[:, i:i+300].sum(axis=1) for i in (150, 650, 1150)], axis=1)
    assert np.all(powers > 0)
    levels = 10 * np.log10(np.median(powers, axis=0))
    if pin:
        np.testing.assert_allclose(levels, np.array(pin[3:], float), atol=1e-5, rtol=0)
    return [name, generation, digest, *['%.6f' % v for v in levels]]


def score(rows):
    levels = np.array([r[3:] for r in rows], float).reshape(2, 3, 7, 3)
    gap = levels[1] - levels[0]
    changes = np.diff(gap - gap[:, :, 1:2], axis=0)
    tests = np.column_stack((changes[1, :, 0], changes[0, :, 0], changes[1, :, 2]))
    print("D P high", tests.round(3), sep="\n")
    for omit in [None, *range(7)]:
        d, p, h = np.median(tests if omit is None else np.delete(tests, omit, axis=0), axis=0)
        print("omit", omit, *np.round([d, p, h], 4), d <= -3 and d < p and abs(d) > abs(h))


if __name__ == '__main__':
    header = ['file', 'generation', 'sha256', 150, 650, 1150]
    if '--extract' in sys.argv:
        pins = [None] * 42
    else:
        with TABLE.open() as f:
            reader = csv.reader(f)
            assert next(reader) == list(map(str, header))
            pins = list(reader)
        assert len(pins) == 42
    if '--extract' in sys.argv or '--verify' in sys.argv:
        jobs = inventory("CI04", "54ff9bc0dd857541b458e498a656c408146634a85eaf93e1786b6c535fc1cae0")
        jobs += inventory("CI05", "4bed08a4877a0300875fb9f0d81db7eb093efc1e76cb853259de8a80227c8bfa")
        with ThreadPoolExecutor(2) as pool:
            rows = list(pool.map(measure, zip(jobs, pins)))
        if '--extract' in sys.argv:
            csv.writer(sys.stdout, lineterminator='\n').writerows([header, *rows])
            sys.exit()
    score(pins)
