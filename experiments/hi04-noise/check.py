"""Audit January HI04 and HI05 eligibility without downloading audio frames."""
import threading
import xml.etree.ElementTree as ET
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256
from urllib.parse import urlencode

import requests
from requests.adapters import HTTPAdapter

ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
PINS = {
    'HI04': '7411944a762d6ea41ea348dd397f03a02abf833a3d13cae50549411fbc1eda90',
    'HI05': '4884c4e301751e8500306c5c69d1654d43a99b1f9102a956315d6a75d7dc0b47',
}
LOCAL = threading.local()


def fetch(url, *args):
    return subprocess.check_output(['curl', '-fsS', '--retry', '3', '--max-time', '90',
                                    '--max-filesize', '2097152', *args, url])


def inventory(station):
    base = f'sanctsound/audio/{station.lower()}/sanctsound_{station.lower()}_01/'
    url = ROOT + BUCKET + '/' + base
    meta = fetch(url + f'metadata/SanctSound_{station}_01.json')
    assert sha256(meta).hexdigest() == PINS[station]
    query = dict(prefix=base + 'audio/', fields='items(name,generation),nextPageToken')
    files = {}
    while True:
        page = json.loads(fetch(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(query)))
        for item in page['items']:
            name = item['name'].split('/')[-1]
            if name.lower().endswith('.flac'):
                stamp = datetime.strptime(name.split("_")[4][:16], '%Y%m%dT%H%M%SZ')
                assert stamp not in files
                files[stamp] = name, item['generation']
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    checksum = sha256()
    eligible = []
    for stamp, (name, generation) in sorted(files.items()):
        checksum.update(f'{name} {generation}\n'.encode())
    for day in range(1, 22):
        noon = datetime(2019, 1, day, 12)
        stamp = min(files, key=lambda t: (abs(t - noon), t))
        if abs(stamp - noon) <= timedelta(hours=4):
            if day == 14:
                assert stamp + timedelta(seconds=12) < datetime(2019, 1, 14, 15, 52, 33)
            eligible.append(day)
    print(station, len(files), checksum.hexdigest(), eligible, flush=True)
    return url, files


def header(job):
    url, stamp, name, generation = job
    if not hasattr(LOCAL, 'session'):
        LOCAL.session = requests.Session()
        LOCAL.session.mount('https://', HTTPAdapter(max_retries=3))
    with LOCAL.session.get(url + 'audio/' + name, params={'generation': generation},
                           headers={'Range': 'bytes=0-41'}, stream=True, timeout=30) as r:
        assert r.status_code == 206, (name, r.status_code)
        data = r.raw.read(42)
    assert len(data) == 42 and data[:4] == b'fLaC' and data[4] & 127 == 0
    assert data[5:8] == b'\x00\x00\x22'
    bits = int.from_bytes(data[18:26], 'big')
    rate, samples = bits >> 44, bits % (1 << 36)
    assert rate and samples
    return data, stamp + timedelta(seconds=samples/rate), rate, samples


if __name__ == '__main__':
    inventory('HI04')
    url, files = inventory('HI05')
    prefix = url.split(BUCKET + '/')[1] + 'audio/SanctSound_HI05_01_671399971_201901'
    root = ET.fromstring(fetch(ROOT + BUCKET + '?prefix=' + prefix))
    assert root.findtext('{*}IsTruncated') == 'false'
    keys = sorted(k.text.split('/')[-1] for k in root.findall('.//{*}Key'))
    assert keys == sorted(n for t, (n, _) in files.items() if t.year == 2019 and t.month == 1)
    print('XML', len(keys), keys[-1], flush=True)
    jobs = [(url, t, *files[t]) for t in sorted(files)]
    with ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(header, jobs))
    print('headers', sha256(b''.join(row[0] for row in rows)).hexdigest())
    last = max(rows, key=lambda row: row[1])
    print(jobs[rows.index(last)][2:], last[1:])
    print('shortfall', datetime(2019, 2, 22, 16, 59, 38) - last[1])
