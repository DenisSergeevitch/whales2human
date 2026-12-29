"""Second selection and earlier eligibility gates. Performed by: @weals-theater with OpenAI Codex."""
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
from statistics import median
import csv
import math
import re
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import inputs
import windows

SEC = 1000000


def records(path,tag,integer):
    key = tag[:2]+tag[-4:]
    def value(x):
        return Decimal(x or 'NaN') if integer else float(x or 'nan')
    calls = []
    with path.open(encoding='utf-8-sig',newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            if r['Tag']!=key:
                continue
            n = int(float(r['nClicks']))
            if not 2<=n<=41:
                continue
            rhythm = tuple(value(r['ICI'+str(j)]) for j in range(1,n))
            if not all(math.isfinite(x) and x>0 for x in rhythm):
                continue
            s = value(r['TsTo'])
            dur = value(r['Duration'])
            if not math.isfinite(s):
                continue
            if not math.isfinite(dur) or dur<=0:
                dur = sum(rhythm)
            if integer:
                s,dur = round(s*SEC),round(dur*SEC)
                rhythm = tuple(round(v*SEC) for v in rhythm)
            calls.append((s,s+dur,rhythm,value(r['Focal'])==1,i))
    return calls


def match(a,b,tol):
    return len(a)==len(b) and max(abs(x-y) for x,y in zip(a,b))<=tol


def difference(a,b,integer):
    tol = 2000 if integer else .002
    unit = SEC if integer else 1
    diffs = [y-x for x,_,u,*_ in a for y,_,v,*_ in b if len(u)>=2 and match(u,v,tol)]
    bins = Counter(round(F(d,unit)) if integer else round(d) for d in diffs)
    peak = min(j for j in bins if bins[j]==max(bins.values()))
    v = median(d for d in diffs if abs(d-peak*unit)<=2*unit)
    return round(v) if integer else v


def tags(root,folder,names):
    import s06
    metadata = inputs.source(root,'experiments/behaviour-labels/deployments.csv')
    wear = {r['tag']:(int(r['on_whale_s']),int(r['off_whale_s']))
            for r in csv.DictReader(StringIO(metadata))}
    out = []
    for name in names:
        z = s06.loadmat(str(folder/(name+'prh10.mat')),variable_names=['p','fs'],repair=s06.ALL)
        p = z['p'].flatten().astype(float)
        skip = s06.STAYS.get(name,'')
        second = None
        if 'skips' in skip:
            second = int(re.findall(r'at ([\d,]+) s',skip)[0].replace(',',''))
        out.append((p,*wear[name],second,' to ' in skip))
    return out


def earlier(data,rows,delta,sound):
    count = Counter()
    retained = set()
    for arm in (0,1):
        gap = delta*(-1)**arm
        receiver = data[1-arm][0]
        for s,e,r,f,line in rows[arm]:
            if not f:
                continue
            count['focal'] += 1
            if any(ok and abs(x-s-gap)<=2 and match(r,a,.002)
                   for x,y,a,ok,j in rows[1-arm]):
                count['double'] += 1
                continue
            if not sound and not (0<=s+gap<=e+gap<=(len(receiver)-1)/10):
                count['mapped out'] += 1
                continue
            paired = [(data[arm],e),(data[1-arm],e+gap)]
            if not all(on<=t<off for (p,on,off,*_),t in paired):
                count['wear'] += 1
                continue
            vals = []
            for (p,on,off,second,unknown), t in paired:
                if t-90<0:
                    break
                if sound:
                    if round((t+60)*10)>=len(p):
                        break
                    if second is not None:
                        if unknown and t+60>second:
                            break
                        if not unknown and t+60>=second-12 and t-90<=second+18:
                            break
                elif t+60>(len(p)-1)/10:
                    break
                times = [t-30,t,t+60,*range(math.ceil(t-30),math.floor(t+60)+1)]
                if not all(math.isfinite(p[round(x*10)]) for x in times):
                    break
                vals.append(p[round(t*10)])
            if len(vals)!=2:
                count['coverage'] += 1
            elif min(vals)<5:
                count['shallow'] += 1
            elif abs(vals[1]-vals[0])<10:
                count['gap'] += 1
            else:
                count['eligible'] += 1
                retained.add(line)
    return count,retained


def current(data,rows,delta):
    removed = {}
    out = [[],[]]
    for arm in (0,1):
        def read(k,start,end):
            p,on,off,second,_ = data[k]
            if start-66*SEC<max(on,0)*SEC or end+66*SEC>=off*SEC:
                return None,'wear'
            if second is not None and end+66*SEC>=second*SEC:
                return None,'skipped suffix'
            if end+66*SEC>(len(p)-1)*100000:
                return None,'coverage'
            a,b = round(F(start,100000)),round(F(end,100000))
            if not np.all(np.isfinite(p[a-660:b+661])):
                return None,'coverage'
            return [round(float(p[j])*1000) for j in
                    (a-660,a-360,a-60,b,b+60,b+660,a-600,a,b+600)],None
        gap = delta*(-1)**arm
        for s,e,r,f,line in rows[arm]:
            if not f:
                continue
            if any(ok and abs(x-s-gap)<=2000000 and match(r,a,2000)
                   for x,y,a,ok,j in rows[1-arm]):
                removed[line] = 'double'
                continue
            c,why = read(arm,s,e)
            z,why2 = read(1-arm,s+gap,e+gap)
            if why or why2:
                removed[line] = why or why2
            elif min(c[3],z[3])<5000 or abs(c[3]-z[3])<10000:
                removed[line] = 'depth'
            else:
                out[arm].append(windows.Window(line,s,e,c[3],z[3],c[2]-c[1],z[2]-z[1],
                                               (z[0],z[2]),(z[4],z[5]),(z[6],z[7],z[3],z[8])))
    return tuple(map(tuple,out)),removed


def rebuild(path,folder,root):
    control = [Counter(),Counter()]
    diff = Counter()
    result = []
    for day,loaded in zip(inputs.pairs(root),inputs.load(path,folder,root),strict=True):
        a,b,off,sound = day
        views,nominal,_ = loaded
        samples = tags(root,folder,[a,b])
        old = [records(path,k,False) for k in (a,b)]
        new = [records(path,k,True) for k in (a,b)]
        raw = difference(*old,False) if sound else off/SEC
        check = difference(*new,True) if sound else off
        assert check==nominal
        n,retained = earlier(samples,old,raw,sound)
        control[int(sound)].update(n)
        blocks,removed = current(samples,new,check)
        assert blocks==windows.fixed(windows.groups(views,nominal))
        now = {w.line for arm in blocks for w in arm}
        diff.update(removed.get(i,'other') for i in retained-now)
        diff['added'] += len(now-retained)
        result.append(blocks)
    print('earlier camera eligibility',sorted(control[0].items()))
    print('earlier sound eligibility',sorted(control[1].items()))
    print('change to current, added or removed by rule',sorted(diff.items()))
    return result


if __name__ == '__main__':
    report = rebuild(*map(Path,sys.argv[1:]))
    print('independent agreement on guarded windows',sum(len(r) for b in report for r in b))
