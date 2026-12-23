"""Fetch only the 27 S06 MAT entries. Reuse the repository's range downloader."""
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
obtain = run_path(str(HERE.parent/'lead-runs'/'fetch.py'))['obtain']


def jobs(folder):
    for name, digest, size, start, end, url in csv.reader(
            (HERE/'files.tsv').read_text().splitlines(), delimiter='\t'):
        if not (re.fullmatch(r'sw1[456]_\d{3}[abc]prh1[03]\.mat', name) and
                re.fullmatch(r'https://data\.mendeley\.com/public-files/datasets/msvscjgtfp/files/[a-f0-9-]+/file_downloaded', url)):
            raise ValueError(name)
        yield folder/name, digest, url, (size, start, end)


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(obtain, jobs(Path(sys.argv[1]))))
