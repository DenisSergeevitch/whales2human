"""Download the survey annotations and NOAA recordings outside the repository."""
from concurrent.futures import ThreadPoolExecutor
import base64
import csv
import hashlib
from pathlib import Path
import sys
import time
from urllib.parse import quote
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
MARKS = ('https://raw.githubusercontent.com/SAEL-SWFSC/Adrift/'
         'b2a26508f8e19e3606fb503770e9b51c05ca07d9/data/AllDetections_wGPS.csv')
BUCKET = 'https://storage.googleapis.com/noaa-passive-bioacoustic/'


def get(row):
    key = row['object'] if row else 'marks.csv'
    url = BUCKET + quote(key) if row else MARKS
    path = folder / Path(key).name
    if path.exists():
        data = path.read_bytes()
    else:
        for attempt in range(5):
            try:
                with urlopen(url, timeout=150) as response:
                    data = response.read()
                break
            except OSError:
                if attempt == 4:
                    raise
                time.sleep(2**attempt)
    digest = hashlib.sha256(data).hexdigest()
    if row:
        md5 = base64.b64encode(hashlib.md5(data).digest()).decode()
        if md5 != row['md5'] or len(data) != int(row['bytes']):
            raise ValueError(key)
    elif digest != '4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386':
        raise ValueError(key)
    if not path.exists():
        path.write_bytes(data)
    return f'{digest}  {path.name}'


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    print(get(None), flush=True)
    with (HERE / 'files.csv').open() as f, ThreadPoolExecutor(5) as pool:
        for line in pool.map(get, csv.DictReader(f)):
            print(line, flush=True)
