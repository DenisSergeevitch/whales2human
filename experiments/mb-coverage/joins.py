"""Decode only the edge frames of the T-5748 objects, keeping audio in memory."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen

import soundfile as sf

RATE = 96000
EDGE = 2 * RATE
BLOCK = 8192
CHUNK = 512 * 1024


def stamp(row):
    return datetime.strptime(row[0].split('_')[-1], '%Y%m%dT%H%M%SZ.flac')


def fetch(url, tail):
    span = f'-{CHUNK}' if tail else f'0-{CHUNK-1}'
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers={'Range': 'bytes='+span}), timeout=45) as r:
                size = int(r.headers['Content-Range'].split('/')[-1])
                start = size-CHUNK if tail else 0
                assert r.status == 206 and r.headers['Content-Range'] == (
                    f'bytes {start}-{start+CHUNK-1}/{size}')
                data = r.read(CHUNK+1)
                assert len(data) == CHUNK
                return data
        except OSError:
            if attempt == 3:
                raise
            sleep(2**attempt)


def edges(row):
    name, generation, total, digest = row
    site = name.split('_')[1].lower()
    url = ('https://storage.googleapis.com/noaa-passive-bioacoustic/'
           f'sanctsound/audio/{site}/sanctsound_{site}_01/audio/{name}?generation={generation}')
    first = fetch(url, False)
    assert sha256(first[:42]).hexdigest() == digest
    assert first[8:12] == bytes.fromhex('20002000')
    with sf.SoundFile(BytesIO(first)) as f:
        assert (f.frames, f.channels, f.samplerate, f.subtype) == (
            int(total), 1, RATE, 'PCM_16')
        head = bytes(f.buffer_read(EDGE, dtype='int16'))
    last = fetch(url, True)
    tail = decode(first, last, int(total), 24)
    assert tail == decode(first, last, int(total), 25)
    assert len(head) == 2*EDGE
    return head, tail


def decode(first, last, total, blocks):
    # Fixed block numbers in FLAC use UTF-8 integer encoding.
    index = int(total)//BLOCK - blocks
    mark = chr(index).encode()
    pos = last.index(mark)-4
    assert pos >= 0 and last[pos:pos+2] == b'\xff\xf8'
    assert last.count(mark) == 1
    remaining = int(total)-index*BLOCK
    header = bytearray(first[:42])
    header[4] = 128  # STREAMINFO only
    header[21:26] = ((15 << 36) | remaining).to_bytes(5, 'big')
    header[26:] = bytes(16)
    with sf.SoundFile(BytesIO(header+last[pos:])) as f:
        pcm = bytes(f.buffer_read(remaining, dtype='int16'))
    assert len(pcm) == 2*remaining
    return pcm[-2*EDGE:]


def rows(site):
    data = Path(__file__).with_name('pins.txt').read_bytes()
    assert sha256(data).hexdigest() == '2f7e8a9874344210171758dfe47aad9cb311c03fc2ca7565191b9ee424e7ec96'
    return [line.split() for line in data.decode().splitlines()
            if line.startswith('SanctSound_'+site)][-57:]


def overlap(a, b, reverse=False):
    # Every match contains both the initial and the final ten milliseconds.
    width = 1920
    data, key = (b, a[-width:]) if reverse else (a, b[:width])
    best = 0
    pos = data.find(key)
    while pos >= 0:
        n = pos+width if reverse else len(a)-pos
        if n % 2 == 0 and a[-n:] == b[:n] and b[:n] != b[:2]*(n//2):
            best = max(best, n//2)
        pos = data.find(key, pos+1)
    return best


def check(site):
    files = rows(site)
    assert [stamp(r).day for r in files] == [15]+[16+i//8 for i in range(56)]
    with ThreadPoolExecutor(3) as pool:
        audio = list(pool.map(edges, files))
    for i, (prev, curr) in enumerate(zip(files, files[1:])):
        e = int(prev[2])-int((stamp(curr)-stamp(prev)).total_seconds())*RATE
        assert 960 <= e <= EDGE
        a, b = audio[i][1], audio[i+1][0]
        controls = [audio[1+(i+8)%56][0], a[-2*e:]+b[2*e:]]
        scores = [overlap(a, x) for x in [b]+controls]
        assert scores == [overlap(a, x, True) for x in [b]+controls]
        assert scores[2] >= e
        print(site, stamp(curr).isoformat(), e, *scores, flush=True)


if __name__ == '__main__':
    for station in ('MB01', 'MB02'):
        check(station)
