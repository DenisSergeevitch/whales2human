"""Small public ranges only. The cache belongs outside this checkout."""

import hashlib
import pathlib
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
BUCKET = 'https://noaa-passive-bioacoustic.storage.googleapis.com/'


def read(key, first, size):
    last = first + size - 1
    req = urllib.request.Request(BUCKET + key, headers={'Range': f'bytes={first}-{last}'})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=40) as response:
                if response.status != 206 or not response.headers.get(
                        'Content-Range', '').startswith(f'bytes {first}-{last}/'):
                    raise ValueError('wrong byte range')
                data = response.read(size + 1)
                if len(data) != size:
                    raise ValueError('short read')
                return data
        except (OSError, ValueError):
            if i == 3:
                raise
            time.sleep(2**i)


def fetch(row, cache):
    path = cache / ('_'.join(row[k] for k in ('date', 'station', 'offset')) + '.bin')
    if not path.exists():
        data = read(row['key'], 0, 65536) + read(row['key'], int(row['start']), 2500001)
        path.write_bytes(data)
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if 'sha256' in row and digest != row['sha256']:
        raise ValueError('input changed: ' + row['key'])
    return data, digest
