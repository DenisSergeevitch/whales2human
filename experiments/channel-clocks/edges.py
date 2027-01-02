"""CI01 local splice controls. Linux, Python 3.11, flac and curl."""
import csv
import json
import os
import struct
import subprocess
import sys
from bisect import bisect_left, bisect_right
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

BUCKET = 'noaa-passive-bioacoustic'
ROOT = 'https://storage.googleapis.com/'
BASE = 'sanctsound/audio/ci01/sanctsound_ci01_01/'
TABLE = Path(__file__).with_name('edges.csv')
BLOCK = 2**21
WIDTH = 100000


def fetch(url, *args):
    return subprocess.check_output(['curl', '-fsS', '--retry', '3', '--max-time', '90',
                                    '--max-filesize', str(BLOCK), *args, url])


def inventory():
    query = dict(prefix=BASE + 'audio/', fields='nextPageToken,items(name,generation,size)')
    rows = []
    while True:
        page = json.loads(fetch(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(query)))
        for item in page['items']:
            name = item['name']
            stamp = name.split('_')[-1]
            if name.endswith('.flac') and '20181101' <= stamp < '20181130':
                rows.append((stamp, name, item['generation'], int(item['size'])))
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    assert len(rows) == len(set(r[0] for r in rows)) == 232
    return sorted(rows)


def decode(row, tail, pins):
    stamp, name, version, size = row
    url = ROOT + BUCKET + '/' + name + '?generation=' + version
    fd = os.memfd_create('edge')
    try:
        os.ftruncate(fd, size)
        for start in ([0, size - BLOCK] if tail else [0]):
            data = fetch(url, '-r', f'{start}-{start+BLOCK-1}')
            assert len(data) == BLOCK
            key = (stamp, version, str(start))
            digest = sha256(data).hexdigest()
            if pins is not None:
                assert pins[key] == digest
            else:
                print(*key, digest, sep=',', flush=True)
            if start == 0:
                assert data[:8] == b'fLaC\x00\x00\x00\x22'
                word = int.from_bytes(data[18:26], 'big')
                assert word >> 36 == (96000 << 8) + 15
                length = word % 2**36
            assert os.pwrite(fd, data, start) == BLOCK
        skip = length - WIDTH if tail else 0
        raw = subprocess.check_output([
            'flac', '-d', '-s', '-c', '--force-raw-format', '--endian=little',
            '--sign=signed', f'--skip={skip}', f'--until={skip+WIDTH}',
            f'/proc/self/fd/{fd}'], pass_fds=(fd,))
        return struct.unpack(f'<{WIDTH}h', raw)
    finally:
        os.close(fd)


def score(left, right):
    jump = abs(left[-1] - right[0])
    intact, deleted = ([abs(x[i+d] - x[i-1]) for x in (left, right)
                        for i in range(1000, WIDTH, 1000)] for d in (0, 425))
    cutoff = sorted(intact)[196]
    result = (sum(v < jump for v in intact), sum(v < jump for v in deleted),
              sum(v > cutoff for v in deleted))
    # Independent recount with strided slices and insertion positions.
    before = left[999::1000][:-1] + right[999::1000][:-1]
    checks = []
    for start in (1000, 1425):
        after = left[start::1000] + right[start::1000]
        checks.append(sorted(abs(a-b) for a, b in zip(before, after, strict=True)))
    assert cutoff == checks[0][-2]
    assert result[:2] == tuple(bisect_left(a, jump) for a in checks)
    assert result[2] == 198 - bisect_right(checks[1], cutoff)
    assert (jump > cutoff) == (result[0] >= 197)
    return jump, cutoff, *result


def main():
    extract = sys.argv[1:] == ['--extract']
    pins = None
    if not extract:
        pins = {tuple(r[:3]): r[3] for r in csv.reader(TABLE.read_text().splitlines())}
    rows = inventory()
    for center in (16, 73, 122):
        for j in (center, center+1):
            left = decode(rows[j-1], True, pins)
            right = decode(rows[j], False, pins)
            print(j, rows[j][0], *score(left, right), file=sys.stderr, flush=True)


if __name__ == '__main__':
    main()
