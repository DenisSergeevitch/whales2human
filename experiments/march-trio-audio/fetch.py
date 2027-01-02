"""Get the pinned DSWP release into an external input directory."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys
import time
import urllib.request

REV = 'a2e5d6dd02fc60343e1288c33314e14e8b7aa5be'
DIGEST = '69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea'
BASE = 'https://huggingface.co/datasets/orrp/DSWP/resolve/'


def get(path):
    if path.exists():
        return
    for attempt in range(4):
        try:
            url = BASE + REV + '/' + path.name
            with urllib.request.urlopen(url, timeout=60) as response:
                data = response.read()
            if data[:4] != b'RIFF' or data[8:12] != b'WAVE':
                raise ValueError(path.name)
            path.write_bytes(data)
            return
        except (OSError, ValueError) as error:
            if attempt == 3:
                print(path.name, str(error)[:60], flush=True)
                return
            time.sleep(2**attempt)


def verify(folder):
    digest = sha256()
    for i in range(1, 1502):
        digest.update(sha256((folder / f'{i}.wav').read_bytes()).digest())
    if digest.hexdigest() != DIGEST:
        raise ValueError('S07 inventory mismatch')
    print('S07 verified', DIGEST)


if __name__ == '__main__':
    folder = Path(sys.argv[1]) / 'S07'
    folder.mkdir(parents=True, exist_ok=True)
    order = [*range(1204, 1423), *range(1423, 1502), *range(1, 1204)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        for i, _ in enumerate(pool.map(get, (folder / f'{n}.wav' for n in order)), 1):
            if i % 100 == 0:
                print(i, flush=True)
    verify(folder)
