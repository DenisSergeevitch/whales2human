"""Fetch fixed prefixes only. Run with a scratch folder outside this checkout."""
import csv
import hashlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 'https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper'
SIZE = 32 * 1024 * 1024


def fetch(folder, row):
    name, generation = row
    path = folder / name
    if not path.exists():
        dep = name.split('_')[0][-2:]
        url = f'{BASE}/dep{dep}_s6/audio/{name}?generation={generation}'
        temp = path.with_suffix('.part')
        subprocess.run(['curl', '-fsSL', '--retry', '4', '--max-time', '150',
                        '--range', f'0-{SIZE-1}', '--max-filesize', str(SIZE),
                        '-o', str(temp), url], check=True)
        if temp.stat().st_size != SIZE:
            raise ValueError(name)
        temp.rename(path)
    return hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + name


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    if root.is_relative_to(HERE.parents[1]):
        sys.exit('Choose an external folder')
    root.mkdir(parents=True, exist_ok=True)
    with (HERE / 'inputs.csv').open() as f:
        rows = list(csv.reader(f))[1:]
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(lambda row: fetch(root, row), rows):
            print(line, flush=True)
