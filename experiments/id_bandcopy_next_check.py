"""Backward reconstruction in integer units from the archived voice table."""
from collections import defaultdict
import csv
import gzip
from pathlib import Path

raw = (Path(__file__).parent/'who-clicks'/'voices.csv.gz').read_bytes()
t = defaultdict(list)
angle,voice = {},{}
for i,r in enumerate(csv.DictReader(gzip.decompress(raw).decode().splitlines()),2):
    if float(r['share'])>=.3:
        continue
    second = int(r['time'])
    assert second%60==30
    t[r['site'],second].append(i)
    angle[i] = round(1000*float(r['way']))
    if float(r['quality'])>=2 and float(r['voice'])>5.75:
        voice[i] = round(1000*float(r['voice']))


def dist(i,j):
    return abs((angle[i]-angle[j]+180000)%360000-180000)


def near(q,pool):
    return [i for i in pool if dist(q,i)<=2000]


base = Path(__file__).parent
records = list(csv.DictReader((base/'id-bandcopy-next-choices.csv').read_text().splitlines()))
lookup = {int(r['query']):r for r in records}
assert len(lookup)==len(records)
for (site,time),current in t.items():
    if time%120!=90:
        continue
    prev = t.get((site,time-60),[])
    clear = [i for i in prev if i in voice]
    if len(clear)!=2:
        continue
    a,b = clear
    if dist(a,b)<5000 or abs(voice[a]-voice[b])<100:
        continue
    for q in set(current)&voice.keys():
        r = lookup.pop(q)
        assert [int(r['first']),int(r['second'])]==clear
        p = near(q,prev)
        label = 'unresolved'
        if len(p)==1 and p[0] in clear and near(p[0],current)==[q]:
            label = 'present'
        elif all(dist(q,i)>=3000 for i in clear):
            label = 'outside_unreadable' if p else 'outside_border' if any(dist(q,i)<3000 for i in prev) else 'outside_all'
        within = sorted((abs(voice[q]-voice[i]),str(i)) for i in clear if abs(voice[q]-voice[i])<=100)
        choice = 'hold' if not within else 'tie' if len({v for v,i in within})<len(within) else within[0][1]
        assert (r['status'],r['action'])==(label,choice)
assert not lookup
print('verified all',len(records),'query rows')
