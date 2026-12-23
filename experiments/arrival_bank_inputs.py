"""Download only T-912 inputs, with the #162 manifests and hash checks."""
from pathlib import Path
from runpy import run_path
import sys
import hashlib
import struct
import zlib

here = Path(__file__).resolve().parent
fetch = run_path(str(here/'lead-runs/fetch.py'))
root = Path(sys.argv[1]).resolve()
if root.is_relative_to(here.parent):
    raise ValueError('Use an external data directory')


def sensor(path, digest, span):
    # Individual links can expire and large ranges may time out.
    size, start, end = map(int, span)
    piece = bytearray()
    for i in range(start, end+1, 4_000_000):
        j = min(end, i+3_999_999)
        chunk = fetch['download'](fetch['MEND'], j-i+1, ('--range', f'{i}-{j}'))
        if len(chunk) != j-i+1:
            raise ValueError('Incomplete range')
        piece.extend(chunk)
    n, m = struct.unpack_from('<HH', piece, 26)
    data = zlib.decompressobj(-15).decompress(piece[30+n+m:], size+1)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path.name)
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open('xb') as out:
        out.write(data)
    print('verified', path.name)


for path, digest, url, span in fetch['jobs'](root, ['tables','audio','sensors']):
    if path.parent.name == 'S19A':
        path = root/'dswp-2014-2016-retagged-maor-2025.csv'
    elif path.parent.name == 'S06':
        if path.name[5:9] not in ('106a','114b','061b','085a','103a'):
            continue
    elif path.parent.name == 'S07':
        if not 1414 <= int(path.stem) <= 1418:
            continue
    elif path.parent.name != 'S01':
        continue
    if span and not path.exists():
        sensor(path, digest, span)
    else:
        fetch['obtain']((path, digest, url, span))
