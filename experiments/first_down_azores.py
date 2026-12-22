"""Pérez-Jorge et al., PANGAEA.964726, CC BY 4.0. Inventory only."""
import csv
from collections import defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re
import sys


SHA = '48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54'
PATTERN = r'(Pmacrocephalus_\d+_\d+) .*?DATE/TIME START: (\S+) .*?DATE/TIME END: (\S+)'


def check(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != SHA:
        raise ValueError('Expected PANGAEA.964726 tab-delimited UTF-8 release')
    header, data = raw.decode('utf-8').split('*/\n', 1)
    spans = {name: (datetime.fromisoformat(a), datetime.fromisoformat(b))
             for name, a, b in re.findall(PATTERN, header)}
    records = list(csv.DictReader(data.splitlines(), delimiter='\t'))
    interval = defaultdict(lambda: defaultdict(list))
    people = defaultdict(set)
    for row in records:
        event, specimen = row['Event'], row['Spec ID']
        people[event].add(specimen)
        t = datetime.fromisoformat(row['Date/Time'])
        interval[int(row['DDU [s]'])][specimen].append(t)
    if set(people) != set(spans) or any(len(s) != 1 for s in people.values()):
        raise ValueError('Unmatched event or non-unique ID')
    if len(set.union(*people.values())) != len(spans):
        raise ValueError('Repeated specimen')
    print('specimens',len(spans),'rows',len(records),
          'segments',sorted(interval),'phases',sorted(set(r['Dive phase'] for r in records)))
    crossed = sum(a.date() != b.date() for a, b in spans.values())
    pairs = list(combinations(sorted(spans.values()), 2))
    gap, left, right = min((a[0] - b[1], b[1], a[0]) for b, a in pairs)
    print('midnight', crossed, 'metadata overlaps',
          sum(a[0] <= b[1] for b, a in pairs), '/', len(pairs),
          'min gap', gap, 'between', left, right)
    for length in (60,30,180,300):
        by_id = interval[length]
        padding = timedelta(seconds=length+60)
        hours = sorted((min(ts),max(ts)) for ts in by_id.values())
        pairs = list(combinations(hours, 2))
        print('seconds',length,'rows',sum(map(len,by_id.values())),
              'specimens',len(by_id),'same-ID repeated times',
              sum(len(ts)-len(set(ts)) for ts in by_id.values()),
              'overlaps including segment+60s both sides',
              sum(a[0] - padding <= b[1] + padding for b,a in pairs), '/',len(pairs))
    days = defaultdict(set)
    for byid in interval.values():
        for specimen,times in byid.items():
            for t in times:
                days[t.date()].add(specimen)
    print('distinct dates',len(days),'dates with a pair',
          sum(len(ids)>1 for ids in days.values()),'dates with a trio',
          sum(len(ids)>2 for ids in days.values()))


if __name__ == '__main__':
    check(sys.argv[1])
