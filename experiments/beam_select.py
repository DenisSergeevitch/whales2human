"""Recheck nominal minute-one activity and exclusion of all #279 files on these drifts."""
from bisect import bisect_left
from collections import defaultdict
import csv
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request


TABLE = '4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386'
USED = {'SM3-3_0_1_2018'+s+'00.flac' for s in (
    '0801_0036', '0802_0416', '0809_2236', '0810_0232', '0812_1704',
    '0813_2008', '0816_0428', '0818_0156', '1107_1720', '1109_0728',
    '1110_0700', '1113_0000', '1114_0424', '1116_0508', '1120_0116')}


def check(root):
    table = root/'AllDetections_wGPS.csv'
    assert hashlib.sha256(table.read_bytes()).hexdigest() == TABLE
    rows = defaultdict(list)
    with table.open() as fp:
        for r in csv.DictReader(fp):
            if r['species'] == 'Pm' and r['DriftName'] in ('CCES_004', 'CCES_017'):
                rows[int(r['DriftName'][-2:])].append(datetime.fromisoformat(r['UTC']))
    endpoint = 'https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'
    files, higher = set(), set()
    for d in (4, 17):
        ts = sorted(rows[d])
        params = dict(prefix=f'swfsc/audio/cces/swfsc-cces_{d}/', maxResults=1000,
                      fields='items(name),nextPageToken')
        while True:
            with urllib.request.urlopen(endpoint+urllib.parse.urlencode(params), timeout=90) as fp:
                data = json.load(fp)
            for obj in data['items']:
                name = Path(obj['name']).name
                if name.endswith('.flac') and name not in USED:
                    t = datetime.strptime(name[-20:-5], '%Y%m%d_%H%M%S')
                    n = bisect_left(ts, t+timedelta(minutes=1))-bisect_left(ts, t)
                    if n >= 50:
                        higher.add(name)
                    elif n >= 25:
                        files.add((d, name))
            if 'nextPageToken' not in data:
                break
            params['pageToken'] = data['nextPageToken']
    print('selection', len(files), len(higher), flush=True)
    records = Path(__file__).with_name('beam-cces.sha256').read_text().splitlines()
    assert len(records) == len(files) == 102
    assert files == {(int(s.split()[0]), s.split()[1]) for s in records}
    dates = {n[10:18] for d, n in files}
    overlap = dates & {n[10:18] for n in higher}
    assert sorted(t[4:] for t in dates-overlap) == ['0731','0811','0815','0817','1003','1008','1111','1115']
    print('dates', len(dates), 'also in #415', len(overlap), 'other', sorted(dates-overlap))


if __name__ == '__main__':
    check(Path(sys.argv[1]))
