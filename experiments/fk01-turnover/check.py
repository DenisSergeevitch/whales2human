"""Replay FK01 in memory. Print derived rows with --extract."""
import csv
import re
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
BASE = 'sanctsound/audio/{0}/sanctsound_{0}_01/'
PINS = ['e59dbf88ed29671cdd35a50123d6a5687e107113740606e86d7a6752f12c1dcf',
        'e64d72daa6f63729a30a938a9c61af118f42be3e945e5abc5a7ab0fa82febb11']
TABLE = Path(__file__).with_name('levels.csv')


def fetch(url, *args):
    return subprocess.check_output(['curl', '-fsS', '--retry', '3', '--max-time', '90',
                                    '--max-filesize', '2097152', *args, url])


def station(site, pin):
    base = BASE.format(site.lower())
    meta = fetch(ROOT + BUCKET + '/' + base + f'metadata/SanctSound_{site}_01.json')
    assert sha256(meta).hexdigest() == pin
    query = dict(prefix=base + 'audio/', fields='items(name,generation),nextPageToken')
    files = []
    while True:
        page = json.loads(fetch(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(query)))
        for item in page['items']:
            name = item['name'].split('/')[-1]
            if name.lower().endswith('.flac'):
                stamp, = re.findall(r'[0-9]{8}T[0-9]{6}Z', name)
                files.append((datetime.strptime(stamp, '%Y%m%dT%H%M%SZ'), name, item['generation']))
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    for day in ('20181219', '20181221', '20190327', '20190325'):  # upright first
        starts = sorted(row for row in files if row[0].strftime('%Y%m%d') == day)
        assert [t.hour // 6 for t, _, _ in starts] == list(range(4))
        for t, name, generation in starts:
            yield name, generation


def inventory():
    jobs = [job for site, pin in zip(('FK01', 'FK02'), PINS) for job in station(site, pin)]
    assert len(set(jobs)) == 32
    return jobs


def measure(job):
    (name, generation), pin = job
    url = ROOT + BUCKET + '/' + BASE.format(name.split('_')[1].lower())
    data = fetch(url + 'audio/' + name + '?generation=' + generation, '-r', '0-2097151')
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
    powers = np.column_stack([spectrum[:, a:b].sum(axis=1) for a, b in [(10, 100), (800, 2000)]])
    powers *= 2 / (4800 * sum(window ** 2))
    assert np.all(powers > 0)
    levels = 10 * np.log10(np.r_[np.sort(powers, axis=0)[9], np.median(powers, axis=0)])
    if pin:
        np.testing.assert_allclose(levels, np.array(pin[3:], float), atol=1e-5, rtol=0)
    return [name, generation, digest, *['%.6f' % v for v in levels]]


def report(rows):
    levels = np.array([r[3:] for r in rows], float).reshape(2, 2, 2, 4, 4)
    times = [datetime.strptime(re.search(r'[0-9]{8}T[0-9]{6}Z', r[0])[0], '%Y%m%dT%H%M%SZ')
             for r in rows]
    for j in range(0, 32, 4):
        starts = times[j:j+4]
        targets = [starts[0].replace(hour=h, minute=0, second=0) for h in range(1, 24, 3)]
        gaps = [min(abs(t-target) for t in starts) for target in targets]
        print(rows[j][0].split('_')[1], starts[0].date(), 'original misses',
              sum(g > timedelta(hours=1) for g in gaps))
    change = levels[:, :, 0] - levels[:, :, 1]
    for i, month in enumerate(('December', 'March')):
        diff = change[0, i] - change[1, i]
        print(month, 'low, high, median low, median high')
        print('station medians', np.median(change[:, i], axis=1))
        print(diff)
        print('paired medians', np.median(diff, axis=0))
        print('next block', np.median(change[0, i, :, 1] - np.roll(change[1, i, :, 1], -1)))
        loo = [np.median(np.delete(diff[:, 1], j)) for j in range(4)]
        print('omit one', min(loo), max(loo))


if __name__ == '__main__':
    if sys.argv[1:] == ['--extract']:
        writer = csv.writer(sys.stdout, lineterminator='\n')
        writer.writerow(['file', 'generation', 'sha256', 'low', 'high', 'median_low', 'median_high'])
        with ThreadPoolExecutor(3) as pool:
            writer.writerows(pool.map(measure, [(f, None) for f in inventory()]))
    else:
        with TABLE.open() as stream:
            rows = list(csv.reader(stream))[1:]
        if sys.argv[1:] != ['--offline']:
            with ThreadPoolExecutor(3) as pool:
                rows = list(pool.map(measure, zip(inventory(), rows, strict=True)))
        assert len(rows) == 32
        report(rows)
