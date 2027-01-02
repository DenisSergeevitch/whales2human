"""T-5718. Replay the contrasts or fetch the next-day AS01 prefixes."""
import csv
import hashlib
import json
import statistics
import sys
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).parent
ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
SHIFTS = (0, -128, 128, 222, 444, 666)
SIZE = 8388608


def select():
    pilot = HERE.parent / 'samoa-onms-intake/manifest.csv'
    if hashlib.sha256(pilot.read_bytes()).hexdigest() != (
            '037c5929ef9878ad4e824b4fdb05828dad751abf7f1a2d77dde9c284bf263411'):
        raise ValueError('pilot changed')
    catalogs = {}
    for row in csv.DictReader(pilot.read_text().splitlines()):
        folder = row['gcs_object'].rsplit('/', 1)[0] + '/'
        if folder not in catalogs:
            query = urlencode(dict(prefix=folder, fields='nextPageToken,items(name,generation)'))
            with urlopen(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + query, timeout=60) as r:
                page = json.load(r)
            if 'nextPageToken' in page:
                raise ValueError('incomplete inventory')
            fmt, length = (('ONMS_AS01_6600_%Y%m%d_%H%M%S', 30) if '20230317' in folder
                           else ('6600.%y%m%d%H%M%S', 17))
            # Some deployment endpoints have a label after the timestamp.
            catalogs[folder] = [
                (datetime.strptime(Path(o['name']).name[:length], fmt),
                 o['name'], o['generation'])
                for o in page['items'] if o['name'].endswith('.flac')
            ]
        target = datetime.fromisoformat(row['utc_date']+'T'+row['utc_start']) + timedelta(days=1)
        _, start, key, gen = min((abs(t-target), t, k, g) for t, k, g in catalogs[folder]
                                 if t.date() == target.date())
        yield start.date().isoformat(), key, gen


def levels(raw):
    import ctypes as c
    import os
    import numpy as np

    # Read only the first minute through libsndfile's sf_open_fd.
    class Info(c.Structure):
        _fields_ = [('frames', c.c_int64)] + [(k, c.c_int) for k in
                                              'rate channels format sections seekable'.split()]

    lib = c.CDLL('libsndfile.so.1')
    lib.sf_open_fd.restype = c.c_void_p
    lib.sf_readf_short.restype = c.c_int64
    info = Info()
    x = np.empty(2880000, dtype=np.int16)
    with os.fdopen(os.memfd_create('prefix'), 'wb+') as f:
        f.write(raw)
        f.seek(0)
        handle = c.c_void_p(lib.sf_open_fd(f.fileno(), 0x10, c.byref(info), 0))
        if not handle:
            raise ValueError('FLAC open failed')
        try:
            if (info.rate, info.channels, info.format) != (48000, 1, 0x170002):
                raise ValueError('unexpected PCM format')
            if lib.sf_readf_short(handle, c.c_void_p(x.ctypes.data), c.c_int64(x.size)) != x.size:
                raise ValueError('short read')
        finally:
            lib.sf_close(handle)
    frames = x.reshape(120, 24000)[:, :4096] / 32768.
    frames -= frames.mean(axis=1, keepdims=True)
    spectrum = np.fft.rfft(frames * np.hanning(4097)[:-1])
    power = (abs(spectrum)**2).mean(axis=0) * 2 / (1536*48000)
    return [10*np.log10(max(power[a+s:b+s].mean(), 1e-24))
            for s in SHIFTS for a, b in [(154, 210), (210, 320), (320, 376)]]


def pinned():
    data = (HERE/'bands.txt').read_bytes()
    if hashlib.sha256(data).hexdigest() != (
            'e70912bf82d272b4ee870bce82ee425e74e9b8269b53aa4a970d12680189df60'):
        raise ValueError('band table changed')
    return [line.split() for line in data.decode().splitlines()]


def live():
    for item, row in zip(select(), pinned(), strict=True):
        if list(item) != row[:3]:
            raise ValueError('inventory changed')
        date, key, gen = item
        req = Request(ROOT+BUCKET+'/'+key+'?generation='+gen,
                      headers={'Range': f'bytes=0-{SIZE-1}'})
        with urlopen(req, timeout=90) as r:
            if r.status != 206 or not r.headers['Content-Range'].startswith(f'bytes 0-{SIZE-1}/'):
                raise ValueError(key)
            raw = r.read(SIZE+1)
        if len(raw) != SIZE or raw[:4] != b'fLaC':
            raise ValueError(key)
        if hashlib.sha256(raw).hexdigest() != row[3]:
            raise ValueError('prefix changed')
        print(date, key, gen, row[3],
              *(f'{v:.12f}' for v in levels(raw)), flush=True)
        del raw


def replay():
    rows = pinned()
    print('UTC date, target dB, difference dB, deepest control shift (bins)')
    for year in ('2023', '2024'):
        scores = []
        for date, _, _, _, *values in rows:
            if not date.startswith(year):
                continue
            it = iter(map(float, values))
            dips = [mid-(lo+hi)/2 for lo, mid, hi in zip(it, it, it, strict=True)]
            d = dips[0]
            delta = d-min(dips[1:])
            scores.append((d, delta, d < min(0, *dips[1:]), d < min(0, *dips[3:])))
            print(date, round(d, 3), round(delta, 3), SHIFTS[1+dips[1:].index(min(dips[1:]))])
        target, diff, wins, far = zip(*scores)
        print(year, 'dates', len(wins), 'wins', sum(wins), 'disjoint wins', sum(far),
              'median target and difference', statistics.median(target),
              statistics.median(diff), 'negative', sum(d < 0 for d in target))


if __name__ == '__main__':
    live() if sys.argv[1:] == ['--live'] else replay()
