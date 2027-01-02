"""Recount issued names with raw tolerances, no rounded join or #1275 imports."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from math import log
from pathlib import Path
from statistics import mean
import sys
import openpyxl

root = Path(sys.argv[1])
with (root/'S01/DominicaCodas.csv').open(encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))
by_day = defaultdict(list)
for r in rows:
    d = datetime.strptime(r['Date'].replace('-', '/'), '%d/%m/%Y')
    if d.year <= 2010:
        g = tuple(float(r[f'ICI{i}']) for i in range(1,int(r['nClicks'])))
        by_day[d,g].append(r)
panel = []
for (day,g), batch in by_day.items():
    if len(batch)==1 and 2<=len(g)<=9 and min(g)>0:
        r = batch[0]
        if len(r['Unit'])==1 and r['Unit'].isalpha() and float(r['Duration'])>0:
            panel.append((day, g, r))


def center(v):
    return tuple(map(mean,zip(*v)))


book = openpyxl.load_workbook(root/'S24G/gero2016_identity_cues_ici.xlsx',
                              read_only=True,data_only=True)
totals = Counter()
for row in book.active.values:
    if row[-2]!='6070/6068':
        continue
    d = datetime(1899,12,30)+timedelta(days=int(row[-1]))
    n = row[1]
    matches = [(g,r) for day,g,r in panel if day==d and len(g)==n-1 and
               abs(float(r['Duration'])-row[2])<1e-12 and
               all(abs(a-b)<1e-12 for a,b in zip(g,row[3:]))]
    (query,r), = matches
    totals[r['IDN']] += 1
    if r['IDN']!='0' or 'NOISE' in r['CodaType']:
        continue
    history = defaultdict(lambda:defaultdict(list))
    for day,g,s in panel:
        w = s['IDN']
        if (day < d and s['CodaType']==r['CodaType'] and len(g)==len(query) and
                len(w)==4 and w.isdigit() and 0<int(w)<9999):
            history[w][day].append(tuple(map(log,g)))
    scores = {}
    frequency = {}
    for w,days in history.items():
        if len(days)<2:
            continue
        vector = center([center(v) for v in days.values()])
        scores[w] = sum((log(a)-b)**2 for a,b in zip(query,vector))**0.5
        frequency[w] = -sum(map(len,days.values()))
    if len(scores)<2:
        continue
    totals['issued']+=1
    for label,metric in [('rhythm',scores),('majority',frequency)]:
        winner, = [w for w,s in metric.items() if s-min(metric.values())<=1e-10]
        assert winner not in ('6068','6070')
        totals[label] += winner not in ('5727','5703','6035')
book.close()
print(totals)
assert totals==Counter({'0':146,'6070/6068':14,'issued':81,'rhythm':63,'majority':73})
