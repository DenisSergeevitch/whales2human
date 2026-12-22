"""Rebuild test opportunities from timestamp keys without using the block table."""
import sys
import zipfile
from collections import Counter
from datetime import datetime, timedelta

with zipfile.ZipFile(sys.argv[1]) as z:
    series = []
    for key in 'NSW':
        rows = z.read('Daily_activity_2015_'+key+'.csv').decode().splitlines()
        data = {t: float(v) for v, t in (line.split(',') for line in rows)
                if '20150901' <= t[:8] <= '20151025'}
        assert len(data) == 55*1440
        series.append(data)
counts = Counter()
for day in range(55):
    start = datetime(2015, 9, 1)+timedelta(days=day)
    keys = [(start+timedelta(minutes=j)).strftime('%Y%m%d%H%M') for j in range(1440)]
    n, s, w = [[table[k] for k in keys] for table in series]
    for j in range(30, 1440, 10):
        if max(sum(s[j-20:j-10]), sum(s[j-10:j])) <= 10:
            flag = sum(n[j-10:j]) > max(100, 2*sum(n[j-20:j-10]))
            counts[flag, sum(s[j:j+10]) > 10] += 1
print(counts)
