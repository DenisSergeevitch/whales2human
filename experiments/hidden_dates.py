"""T-1022. Frozen transfers, adapted from T-983, T-994 and T-1008."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise, accumulate, product
from pathlib import Path

import numpy as np
import xlrd

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
}
TIMES = ['split-2-gap','split-4-shares','split-5-all','split-5-shares','split-6-all']
SLOTS = ['hide-share-bend-abs','hide-share-bend-max','hide-log-bend-abs',
         'hide-log-bend-sq','hide-log-bend-max']


def read(key,path):
    fmt,pin = FILES[key]
    assert sha256(path.read_bytes()).hexdigest()==pin
    rows,days,omit,tally = [],set(),set(),Counter()
    with path.open(encoding='utf-8-sig',newline='') as stream:
        for line,r in enumerate(csv.DictReader(stream),2):
            tally['total']+=1
            try:
                s = r['Date'].replace('-','/') if key=='S01' else r['date']
                day = datetime.strptime(s.strip(),fmt).date().isoformat()
            except ValueError:
                tally['invalid']+=1
                continue
            days.add(day)
            if key=='S02' and r['loc'].strip() in ('','GAL'):
                omit.add(day)
            if int(r['nClicks' if key=='S01' else 'nclicks'])<7:
                tally['short']+=1
                continue
            try:
                g = tuple(Fraction(r[f'ICI{i}']) for i in range(1,7))
                if min(g)<=0:
                    raise ValueError
            except (ValueError,ZeroDivisionError):
                tally['bad']+=1
                continue
            rows.append((day,line,g))
    return rows,days,omit,tally


def data(paths):
    raw = {k:read(k,p) for k,p in zip(FILES,paths,strict=True)}
    blocked = raw['S01'][1]&raw['S02'][1]
    print('shared',sorted(blocked))
    table = {}
    for name in ('S01','S02','noGAL'):
        rows,_,omit,tally = raw['S02' if name=='noGAL' else name]
        t = tally.copy()
        seen,eligible = set(),[]
        for day,line,g in rows:
            if day in blocked or (name=='noGAL' and day in omit):
                t['excluded']+=1
            elif (day,g) in seen:
                t['copy']+=1
            else:
                seen.add((day,g))
                eligible.append((day,line,g))
        freq = Counter(day for day,_,_ in eligible)
        keep = [row for row in eligible if freq[row[0]]>=2]
        t['singleton'] = len(eligible)-len(keep)
        d,i,g = zip(*keep)
        print('panel',name,dict(t),len(keep),len(set(d)))
        assert len(keep)>=30 and len(set(d))>=5
        table[name] = np.array(d),np.array(i),g
    return table


def visible(gaps,j):
    joined = [g[j]+g[j+1] for g in gaps]
    d = np.array(joined,float)
    y = np.array([float(g[j]/x) for g,x in zip(gaps,joined)])
    v = [g[:j]+(x,)+g[j+2:] for g,x in zip(gaps,joined)]
    return y,d,np.array(v,float)


def features(v,j,rule):
    if rule=='gap':
        return np.log(v[:,j:j+1])
    if rule=='all':
        return np.log(v)
    if rule=='shares':
        return np.log(v/v.sum(1,keepdims=True))
    assert rule=='ratio' and j in (0,4)
    return np.log(v[:,j:j+1]/v[:,1:2] if j==0 else v[:,4:5]/v[:,3:4])


def predict(train,test,key):
    _,slot,rule = key.split('-')
    j = int(slot)-2
    day,_,g = train
    y,_,v = visible(g,j)
    truth,d,u = visible(test[2],j)
    x,z = features(v,j,rule),features(u,j,rule)
    votes,decoys,priors = [],[],[]
    for k in sorted(set(day)):
        group = np.flatnonzero(day==k)
        loss = np.zeros((len(z),len(group)))
        for col in range(x.shape[1]):
            loss += (z[:,col,None]-x[group,col])**2
        # Compare at double-precision resolution before file-order ties.
        best = loss.min(1,keepdims=True)
        pick = (loss<=best+1e-14*np.maximum(np.sqrt(best),1e-12)).argmax(1)
        votes.append(y[group[pick]])
        decoys.append(np.roll(y[group],1)[pick])
        priors.append(np.median(y[group]))
    ans = np.c_[np.median(votes,axis=0),np.full(len(z),.5),
                np.full(len(z),np.median(priors)),np.median(decoys,axis=0)]
    return ans,truth,d


HERE = Path(__file__).resolve().parent
IPI = '8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e'


def may_rows(manifest):
    # Only these 27 named recordings belong to the study.
    clips = {
        'sw140a': (2, 3, 15, 16),
        'sw140b': (7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38),
        'sw143a': range(1, 10),
    }
    wanted = {f'S04/{tag}_Coda_{i}.xls' for tag in clips for i in clips[tag]}
    expected = '95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c'
    rows = []
    for line in manifest.read_text(encoding='utf-8').splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] in wanted:
            rows.append((parts[1], parts[0]))
    rows.sort()
    canonical = ''.join(f'{h}  {path}\n' for path, h in rows)
    if sha256(canonical.encode()).hexdigest() != expected:
        raise ValueError(f'Changed or missing entries in {manifest.name}')
    return [(h, path) for path, h in rows]


def worksheets(root, source):
    if source == 'S04':
        rows = may_rows(HERE/'inputs.sha256')
    else:
        assert source == 'S62R'
        manifest = HERE/'coda-sonar.sha256'
        assert sha256(manifest.read_bytes()).hexdigest() == PREVIOUS
        rows = [line.split() for line in manifest.read_text().splitlines()]
    files = []
    for digest, key in rows:
        if key.endswith('.xls'):
            path = root/Path(key).name
            assert sha256(path.read_bytes()).hexdigest()==digest
            files.append(path)
    assert len(files)==(27 if source=='S04' else 12)
    return sorted(files)


def remote_days(ipi, files):
    assert sha256(ipi.read_bytes()).hexdigest()==IPI
    days = {p.stem:set() for p in files}
    with ZipFile(ipi) as book:
        strings = [''.join(el.itertext()).strip() for el in
                   ET.fromstring(book.read('xl/sharedStrings.xml'))]
        for j in range(1,8):
            for _,row in ET.iterparse(book.open(f'xl/worksheets/sheet{j}.xml')):
                if not row.tag.endswith('}row'):
                    continue
                labels = [c.findtext('{*}v') for c in row[:4]]
                if len(row)>=4 and row[3].get('t')=='s':
                    name = strings[int(labels[3])]
                    if name in days:
                        assert [c.get('r')[0] for c in row[:4]]==list('ABCD')
                        assert labels[0]=='2023' and strings[int(labels[1])]=='1st clicks'
                        d = date(1899,12,30)+timedelta(days=int(labels[2]))
                        assert (d.year,d.month)==(2023,3)
                        days[name].add(d.isoformat())
                row.clear()
    assert all(len(s)==1 for s in days.values())
    return {n:next(iter(s)) for n,s in days.items()}


def annotated(files, dates, blocked, strict):
    prior, counts, kept = defaultdict(list),Counter(),[]
    for file in files:
        day = dates[file.stem]
        sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
        rows = {}
        for i in range(int(file.stem.startswith('sw')),sheet.nrows):
            r = sheet.row_values(i)
            offset = 4 if file.stem.startswith('sw') else 0
            t = [Fraction(str(v)) for v in r[offset:] if v!='']
            if offset:
                assert len(t)==int(r[0])
            rows[i+1] = t
        for i,t in rows.items():
            counts['total'] += 1
            g = [b-a for a,b in pairwise(t)]
            if day in blocked:
                counts['overlap'] += 1
            elif len(g)<6 or min(g[:6])<=0:
                counts['short_or_invalid'] += 1
            elif any(p!=file and len(g)==len(z) and all(
                    abs(a-b)<Fraction(2,1000) for a,b in zip(z,g)) for p,z in prior[day]):
                counts['copy'] += 1
            else:
                prior[day].append((file,g))
                if strict and any(abs(x-y)<=Fraction(2,1000) for k,u in rows.items()
                                  if k!=i for x,y in product(t[:7],u)):
                    counts['competitor'] += 1
                else:
                    kept.append((day,f'{file.stem}/{i}',tuple(g[:6])))
    freq = Counter(r[0] for r in kept)
    selected = [r for r in kept if freq[r[0]]>=2]
    counts['singleton'] = len(kept)-len(selected)
    print('annotated',strict,dict(counts),'kept',len(selected))
    return selected


BIRTH = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
SHEETS = "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a"
PREVIOUS = "b8602b645191ec6ba4e144e53002d84f91c0eab565dc659f308a61a7a120b3ce"


def inventory(paths):
    birth, *folders = paths
    assert sha256(birth.read_bytes()).hexdigest() == BIRTH
    def manifest(name, pin):
        m = HERE / (name + ".sha256")
        assert sha256(m.read_bytes()).hexdigest() == pin
        return {Path(p).name: h for line in m.read_text().splitlines()
                for h, p in [line.split()] if p.endswith(".xls")}
    sheets = manifest("paired-opening", SHEETS)
    prev = manifest("coda-sonar", PREVIOUS)
    assert len(sheets) == 33 and len(prev) == 12 and prev.items() <= sheets.items()
    result = []
    for name in sorted(sheets, key=lambda n: (n not in prev, n)):
        path = next(root / name for root in folders if (root / name).is_file())
        assert sha256(path.read_bytes()).hexdigest() == sheets[name]
        result.append((name in prev, path))
    return result


def load(paths):
    groups, prior = defaultdict(list), defaultdict(list)
    for old,path in inventory(paths):
        s = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i,row in enumerate(s.get_rows(),1):
            times = [Fraction(str(c.value)) for c in row if c.ctype==2]
            v = [b-a for a,b in pairwise(times)]
            if len(v)<6 or min(v[:6])<=0:
                continue
            if not old:
                if any(k!=path and all(abs(a-b)<Fraction(".002") for a,b in zip(v,u))
                       for k,u in prior[len(v)]):
                    continue
                groups[path.stem[:6]].append((path.stem,i,times[:7]))
            prior[len(v)].append((path,v))
    with paths[0].open(encoding="utf-8-sig") as stream:
        for i,row in enumerate(csv.DictReader(stream),2):
            g = [Fraction(row[f"ICI{j}"]) for j in range(1,7)]
            if min(g)>0:
                groups["S05"].append((row["Recording"],i,
                    list(accumulate(g,initial=Fraction(row["TfS"])))))
    assert {name:len(calls) for name,calls in groups.items()}=={
        "S05":386,"CETI22":1,"CETI23":146}
    for label,n in (("S05",379),("CETI23",136)):
        marks,adjacent = {},set()
        for name,line,t in groups[label]:
            for time in t:
                other = marks.setdefault((name,time),line)
                if other!=line:
                    adjacent.add((name,other,line))
        # The shared-mark components are all disjoint pairs here.
        assert len({(s,k) for s,i,j in adjacent for k in (i,j)})==2*len(adjacent)
        discard = {(s,j) for s,i,j in adjacent}
        kept = [(s,f"{s}/{i}",tuple(b-a for a,b in pairwise(t)))
                for s,i,t in groups[label] if (s,i) not in discard]
        assert len(kept)==n
        print('block',label,len(groups[label]),n,len(set(s for s,_,_ in kept)))
        yield label,kept


def panels(paths):
    train = data(paths[:2])
    days = set.union(*(read(k,p)[1] for k,p in zip(FILES,paths[:2])))
    old = set(train["S01"][2]) | set(train["S02"][2])
    panels = {}
    for key,root in zip(('S04','S62R'),paths[2:4]):
        files = worksheets(root,key)
        dates = (remote_days(paths[4],files) if key=='S62R' else {
            p.stem:'2018-05-'+('23' if p.stem.startswith('sw143') else '20') for p in files})
        assert set(dates.values()).isdisjoint(days)
        for suffix in ('','-strict'):
            panels[key+suffix] = annotated(files,dates,days,bool(suffix))
        days.update(dates.values())
    panels.update(load([paths[5],paths[6],paths[3]]))
    for suffix in ('','-strict'):
        panels['mixed'+suffix] = panels['S04'+suffix]+panels['S62R'+suffix]
    table = {}
    for key,rows in panels.items():
        d,i,g = zip(*rows)
        print('panel',key,len(d),len(set(d)),'training matches',sum(x in old for x in g))
        table[key] = np.array(d),np.array(i),g
    return train,table


def erase(g, j):
    return np.c_[g[:,:j], g[:,j]+g[:,j+1], g[:,j+2:]]


def roughness(v):
    a = abs(np.diff(v,n=2))
    b = abs(np.diff(np.log(v),n=2))
    return np.c_[a.sum(1),a.max(1),b.sum(1),(b*b).sum(1),b.max(1)]


def choose(visible):
    """Return probability assigned to each position with uniform tie breaking."""
    v = visible/visible.sum(1,keepdims=True)
    scores = []
    for j in range(5):
        half = v[:,j]*.5
        candidate = np.c_[v[:,:j], half, half, v[:,j+1:]]
        scores.append(np.c_[-v[:,j],roughness(candidate)])
    cost = np.stack(scores,axis=1)
    best = cost.min(1,keepdims=True)
    picks = abs(cost-best)<=np.maximum(1e-14,1e-12*abs(best))
    return picks/picks.sum(1,keepdims=True)


def score(g):
    return np.stack([choose(erase(g,j))[:,j,:] for j in range(5)],axis=1)


def summary(d,values,block):
    labels = sorted(set(d))
    per = np.stack([values[d==day].mean(0) for day in labels])
    if block:
        full = values.mean(0)
        omit = np.stack([values[d!=k].mean(0) for k in labels])
    else:
        full = per.mean(0)
        omit = (per.sum(0)-per)/(len(labels)-1)
    return full,omit,per


def stats(gain,label,omitted,by_day):
    items = [gain,omitted.min(0)]
    if label=='mixed':
        assert len(by_day)>=5
        idx = np.random.default_rng(4821).integers(len(by_day),size=(19999,len(by_day)))
        items.append(np.quantile(by_day[idx].mean(1),.05/50,axis=0))
    return np.atleast_1d(np.concatenate([np.atleast_1d(x) for x in items]))


def evaluate(train,panels,detail):
    for dst,(days,lines,g) in panels.items():
        block = dst in ('CETI23','S05')
        if dst=='mixed':
            assert len(g)>=30 and len(set(days))>=5
        if not block:
            correct = score(np.asarray(g,float))
            full,omit,per = summary(days,correct,False)
            for j,key in enumerate(SLOTS,1):
                position = full[:,j]-full[:,0]
                delta = stats(position.mean(),dst,(omit[:,:,j]-omit[:,:,0]).mean(1),
                              (per[:,:,j]-per[:,:,0]).mean(1))
                print('slot',dst,key,*np.round(np.r_[full[:,j].mean(),full[:,0].mean(),
                      delta,position],9))
                misses = np.argwhere(correct[:,:,j]<correct[:,:,0])
                if len(misses):
                    n,p = misses[0]
                    print('miss',dst,key,lines[n],p+2,*correct[n,p,[j,0]])
                if detail:
                    for d,row in zip(sorted(set(days)),per):
                        print('date',dst,key,d,*np.round(row[:,[j,0]].mean(0),9))
        for src,library in train.items():
            for key in TIMES:
                pred,true,duration = predict(library,panels[dst],key)
                err = abs(pred-true[:,None])
                full,omit,per = summary(days,err,block)
                ms = summary(days,err*duration[:,None]*1000,block)[0]
                delta = stats(full[1:]-full[0],dst,omit[:,1:]-omit[:,:1],per[:,1:]-per[:,:1])
                print('time',src,dst,key,*np.round(np.r_[full,delta,ms],9))
                n = (err[:,0]-err[:,1]).argmax()
                print('example',src,dst,key,lines[n],round(true[n],9),*np.round(pred[n],9))
                if detail:
                    for d,row in zip(sorted(set(days)),per):
                        print('group',src,dst,key,d,*np.round(row,9))


def arguments():
    p = argparse.ArgumentParser()
    p.add_argument('paths',nargs=7,type=Path)
    p.add_argument('--dates',action='store_true')
    return p.parse_args()


if __name__=='__main__':
    args = arguments()
    evaluate(*panels(args.paths),args.dates)
