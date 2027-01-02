"""Fresh-list selection and unmodified interleaving baseline."""
from array import array
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import re
import runpy
import sys
import numpy as np


def day(tag):
    year = 2000 + int(tag[2:4])
    result = date(year,1,1) + timedelta(days=int(tag[5:8])-1)
    return result if result.year == year else None


def select(path, excluded):
    avoid = {day(tag)+timedelta(days=k) for tag in excluded for k in (-1,0,1)}
    by_tag = defaultdict(lambda:array('d'))
    with path.open('rb') as f:
        next(f)
        for line in f:
            _, seconds, name, _ = line.split()
            by_tag[name.strip(b'"')].append(float(seconds))
    winners = {}
    seen = set()
    duplicates = qualifying = 0
    for name in sorted(by_tag):
        if not re.fullmatch(rb'(pm|sw)[0-9]{2}_[0-9]{3}[a-z]',name):
            continue
        d = day(name)
        if d is None or d in avoid:
            continue
        values = np.unique(np.frombuffer(by_tag[name], dtype=np.float64))
        if len(values)<3000:
            continue
        qualifying += 1
        key = sha256(values.astype('<f8').tobytes()).digest()
        duplicates += key in seen
        seen.add(key)
        winners.setdefault(d,(name,values))
    kept = []
    last = date.min
    for d in sorted(winners):
        if (d-last).days>=2:
            kept.append(winners[d])
            last = d
    kept.sort(key=lambda t:sha256(t[0]).digest())
    print('qualifying tags, duplicates, dates, spaced, unused',
          qualifying,duplicates,len(winners),len(kept),len(kept)%2,flush=True)
    paired = kept[:2*(len(kept)//2)]
    print('ordered paired tags, LF separated without trailing LF',
          sha256(b'\n'.join(tag for tag,_ in paired)).hexdigest(),flush=True)
    return [v for _,v in paired]


def evaluate(i,x,y):
    draw = api.plant(old,x,y,363990+i,minimum=3)
    cases = dict(blank=y, original=None, joint=None, two=None, endpoint=None)
    if draw is not None:
        offset, _, cases['original'], starts, copies = draw
        cases['two'] = np.union1d(y,copies[:2])
        source = np.stack([x[k:k+8] for k in starts])
        drifted = copies + .0005*(source-source[:, :1])
        for condition,ordinal in [('joint',3),('endpoint',0)]:
            cases[condition] = np.union1d(y,np.delete(drifted,[ordinal,8+ordinal]))
    results = []
    for condition,z in cases.items():
        if z is None:
            results.append((i,condition,'',0,0))
            continue
        scores = api.score(old,x,z)
        minutes,edge = scores[-1]
        if condition in ('blank','two'):
            hit,wrong = int(minutes>=3),0
        else:
            hit = api.recover(scores,offset)[-1]
            wrong = int(minutes>=3 and abs(edge-offset)>2)
            assert hit+wrong==int(minutes>=3)
        results.append((i,condition,minutes,hit,wrong))
    return results


if __name__ == '__main__':
    root = Path(sys.argv[1])
    helper = Path(__file__).with_name('id_clockloss.py')
    if sha256(helper.read_bytes()).hexdigest() != 'b405410700bec6a27ad29a53a48e51b6537e36b99beade4aa9588fabf0cd1196':
        raise ValueError('Check loader version')
    old,api,_ = runpy.run_path(str(helper))['load'](root)
    tags = select(root/'clall.txt',old.DAYS+['sw03_253','sw14_119'])
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(evaluate,i,x,y) for i,(x,y) in enumerate(zip(tags[::2],tags[1::2]))]
        data = []
        for f in jobs:
            data.extend(f.result())
            print('pairs scored',len(data)//5,flush=True)
    with Path(__file__).with_name('id-clockbaseout.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['pair','condition','minutes','hit','wrong'])
        out.writerows(data)
