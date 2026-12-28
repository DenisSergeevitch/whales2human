"""Fetch only the frozen ESRF prefixes into an external directory."""
import csv
import hashlib
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = 'https://storage.googleapis.com/noaa-passive-bioacoustic/jasco/audio/jasco-esrf'
FOLDERS = {sensor: f'amar{sensor}.1.8000.' + ('hti-99-hf' if sensor < 500 else 'm36-v35-100')
           for sensor in (373, 508, 383, 505)}
SIZE = 2359296


def get(folder, row):
    site, name, generation = row
    path = folder / name
    if not path.exists():
        url = f'{ROOT}/stn{site}/jasco-esrf_stn{site}_{FOLDERS[int(name[4:7])]}/audio/{name}'
        request = urllib.request.Request(f'{url}?generation={generation}',
                                         headers={'Range': f'bytes=0-{SIZE - 1}'})
        for attempt in range(5):
            try:
                with urllib.request.urlopen(request, timeout=90) as r:
                    data = r.read(SIZE + 1)
                    if r.status != 206 or len(data) != SIZE:
                        raise OSError(f'Bad range for {name}')
                break
            except OSError:
                if attempt == 4:
                    raise
                time.sleep(2 ** attempt)
        path.write_bytes(data)
    return hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + name


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    if root.is_relative_to(HERE.parents[1]):
        sys.exit('Use a directory outside the checkout')
    root.mkdir(exist_ok=True, parents=True)
    manifest = 'extra.csv' if '--extra' in sys.argv else 'inputs.csv'
    with (HERE / manifest).open() as f:
        rows = list(csv.reader(f))[1:]
    with ThreadPoolExecutor(12) as pool:
        for line in pool.map(lambda row: get(root, row), rows):
            print(line, flush=True)
