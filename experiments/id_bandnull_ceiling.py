"""Upper bound from reference labels alone, no partner records."""
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import subprocess

base = Path(__file__).parent
raw = (base / 'id-bandnull-buoy.csv').read_bytes()
assert sha256(raw).hexdigest() == 'af539d29ae7b9588a62bb287713af256cd3e49deecf760927d21303968541780'
blocks = defaultdict(Counter)
for row in csv.DictReader(raw.decode().splitlines()):
    if row['status'] in {'insufficient late clicks','edge loss','eligible'}:
        blocks[row['date'], int(row['start_s'])][row['status']] += 1
assert sum(sum(c.values()) for c in blocks.values()) == 50

records = defaultdict(lambda: defaultdict(set))
for shard,digest in [
    ('2023a','31a40d56b32a11ebc5ddd476d45c10b73e4ae3c680e6e603ec7c4f770f1a5189'),
    ('2023b','4bb052023f6b64ec977fb8b0777435b62c541fde84ab25afa52dbb1a3b8d1d93'),
    ('2023c','9a1e52806febf5c70108b9288beb9cb9df9509664abb495e1dc3bff181ec2800'),
    ('2024','42aa383c59bb7dc1d8413824da18145d08c9ee5bf7e52dc33800495c1268ed93'),
]:
    data = subprocess.check_output(['git','show',
        f'134c8a46e:experiments/s09-wideband-rows/sw_clicks_{shard}.csv.gz'])
    assert sha256(data).hexdigest() == digest
    for r in csv.DictReader(gzip.decompress(data).decode().splitlines()):
        records[r['date']][r['whale']].add(int(r['c']))

with (base/'id-bandnull-ceiling.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow('date start_s failures edges eligible early_labels absent sparse sufficient pairs0 pairs1 pairs2'.split())
    for (date,sec),status in sorted(blocks.items()):
        def count(series,offset):
            low = (sec+offset)*100000
            return sum(low <= t < low+1000000 for t in series)
        late = [count(v,30) for v in records[date].values() if count(v,0)>=5]
        pairs = Counter(int(i>=5)+int(j>=5) for i,j in combinations(late,2))
        assert len(late)>=2
        if status['eligible'] or status['edge loss']:
            assert pairs[2]
        if status['insufficient late clicks']:
            assert pairs[0]+pairs[1]
        w.writerow([date,sec,status['insufficient late clicks'],status['edge loss'],status['eligible'],
                    len(late),late.count(0),sum(0<i<5 for i in late),sum(i>=5 for i in late),
                    pairs[0],pairs[1],pairs[2]])
