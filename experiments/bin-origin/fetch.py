"""Download the manifest's NOAA prefixes into an external directory."""
import csv
import hashlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
BUCKET = 'https://storage.googleapis.com/noaa-passive-bioacoustic/'


def fetch(row):
    key = row['object']
    size = (64 if row['role'] == 'donor' else 16) * 2**20
    target = folder / Path(key).name
    request = Request(BUCKET + key, headers={'Range': f'bytes=0-{size-1}'})
    if not target.exists():
        for attempt in range(5):
            try:
                with urlopen(request, timeout=120) as res:
                    hashes = ','.join(res.headers.get_all('x-goog-hash', []))
                    if (res.headers['Content-Range'] != f"bytes 0-{size-1}/{row['bytes']}"
                            or 'md5=' + row['md5'] not in hashes):
                        raise ValueError(f'Unexpected object version {key}')
                    data = res.read()
                if len(data) != size:
                    raise OSError(f'Short read for {key}')
                break
            except OSError:
                if attempt == 4:
                    raise
                time.sleep(2**attempt)
        target.write_bytes(data)
    data = target.read_bytes()
    if len(data) != size:
        raise ValueError(key)
    return f'{hashlib.sha256(data).hexdigest()}  {target.name}'


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(4) as pool, (HERE / 'files.csv').open() as f:
        for line in pool.map(fetch, csv.DictReader(f)):
            print(line, flush=True)
