"""T-1196. Independent grid scan with GMT, decimal times and rational bounds."""
import csv
import hashlib
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from math import isfinite
from pathlib import Path


def tracks(path):
    with path.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
    data = defaultdict(dict)
    with path.open(newline='', encoding='utf-8') as source:
        for row in csv.DictReader(source):
            name = row['ind']
            if name not in ('sw17_182a', 'sw17_182b', 'sw17_186a', 'sw17_186b'):
                continue
            width = round(Decimal(row['duration'])*1000)
            if width < 1:
                continue
            day = datetime(2017, 7, 1 if name.startswith('sw17_182') else 5)
            stamp = datetime.fromisoformat(row['GMTtime']) - day
            start = int(stamp.total_seconds())*1000 + round(Decimal(row['sfromtot'])*1000)%1000
            fields = [float(row[k]) if row[k] not in ('NA','') else float('nan')
                      for k in ('depth_first', 'pitch_first')]
            data[name[-4:]].setdefault(start, (start, start+width, row['label'], int(row['']), *fields))
    return {k:sorted(v.values()) for k,v in data.items()}


def scan(data, day, shift):
    begin, end, wait = {'182':(62236000,108052000,45000),
                        '186':(83338000,128792000,53000)}[day]
    rows = []
    for recipient in ('a', 'b'):
        tag = day+recipient
        other = day+('a' if recipient=='b' else 'b')
        x, y = data[other], data[tag]
        dx = 1000*shift if other.endswith('b') else 0
        dy = 1000*shift if tag.endswith('b') else 0
        a = [r[0]+dx for r in x]
        b = [r[0]+dy for r in y]
        for s in range(begin+(-begin)%15000, end-14999, 15000):
            i = bisect_right(a, s)-1
            j = bisect_right(b, s)-1
            if min(i,j)<0 or x[i][2]!='RC' or y[j][2]!='RC':
                continue
            if min(a[i],b[j])<begin or max(a[i],b[j])>s-5000:
                continue
            if not all(map(isfinite, (*x[i][4:], *y[j][4:]))):
                continue
            stop = y[j][1]+dy
            if not (s < x[i][1]+dx <= s+15000 and stop > s):
                continue
            t = s+wait
            status = 'kept'
            if t+91000>end:
                status = 'censored'
            if stop<=t:
                status = 'early'
            if t>end:
                status = 'outside'
            nxt = b[j+1] if j+1<len(b) else float('inf')
            is_buzz = nxt<=stop+1000 and y[j+1][2]=='BUZZ'
            event = int(is_buzz and stop<=t+90000)
            if min(nxt,stop+1000)>end and (stop<=t+90000 or end<t+90000):
                event = -1
            direct = event if stop>t else 0
            full = int(is_buzz and t < stop <= t+90000)
            pitch = y[j][5]
            fixed = []
            for cut in (s+15000, s+53000):
                if stop <= cut or (stop > cut+90000 and cut+90000 <= end):
                    fixed.append(0)
                elif stop > end or min(nxt, stop+1000)>end:
                    fixed.append(-1)
                else:
                    fixed.append(int(is_buzz))
            rows.append((tag, s, y[j][3], s-b[j], (pitch>0)-(pitch<0), status, direct, full, event,
                         *fixed, int(event==1 and stop <= x[i][1]+dx)))
    return rows


def interval(rows, index, weights=None):
    groups = defaultdict(list)
    for r in rows:
        k = bisect_right([15000,30000],r[3]) if weights else 0
        groups[k].append(r[index])
    bounds = [Fraction(), Fraction()]
    for k, values in groups.items():
        w = Fraction(weights[k],sum(weights)) if weights else Fraction(1)
        for i in (0,1):
            bounds[i] += w*Fraction(sum(i if v<0 else v for v in values),len(values))
    return bounds


def run(path):
    data = tracks(path)
    for shift in (0,-2,2):
        groups = [scan(data,day,shift) for day in ('182','186')]
        for group in groups:
            for row in group:
                print('case',shift,*row)
        if shift==0:
            weights = [0,0,0]
            for group in groups:
                for r in group:
                    weights[bisect_right([15000,30000],r[3])] += 1
        for name in ('all','first'):
            for i,label in [(9,'from15'),(10,'from53')]:
                a,b = [interval(rows,i) for rows in groups]
                print('fixed',name+str(shift),label,
                      *(f'{100*float(x):.6f}' for x in (a[0]-b[1],a[1]-b[0])))
            for adjusted in (False,True):
                bounds = []
                for i in (6,8):
                    a,b = [interval(rows,i,weights if adjusted else None) for rows in groups]
                    bounds += [a[0]-b[1],a[1]-b[0]]
                print('check',name+('-age' if adjusted else '')+str(shift),
                      *(f'{100*float(x):.6f}' for x in bounds))
            groups = [sorted({(r[0],r[2]):r for r in reversed(group)}.values()) for group in groups]


if __name__ == '__main__':
    run(Path(sys.argv[1]))
