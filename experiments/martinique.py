"""Reproduce the companion pace rule on the ICI worksheet of Laurent et al."""
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
import hashlib
from pathlib import Path
from statistics import median
import sys
import numpy as np
import openpyxl


@dataclass
class Track:
    row: int
    name: str
    seconds: int
    date: str
    observation: int
    size: int
    ipi: float
    match: bool
    time: list = field(default_factory=list)
    lines: list = field(default_factory=list)
    formula: list = field(default_factory=list)

    def key(self):
        return self.name, self.seconds, self.date, self.observation, self.size


def load(root):
    path = root/'peerj-13-19614-s011.xlsx'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        'c9c05d45a5942838c5317c60002eb5a9da7392ccb6b1b793a41e412d2c286fd2')
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    reference = defaultdict(list)
    for name, _, _, _, _, _, mean, *_ in list(book['IPI'].values)[1:]:
        if mean is not None:
            reference[name].append(mean)
    tracks = []
    for line, row in enumerate(book['ICI'].values, 1):
        if line == 1:
            continue
        name, duration, date, obs, size, ipi, _, click, gap = row[:9]
        if ipi is not None:
            seconds = duration.minute*60+duration.second if duration else None
            if duration:
                assert duration.hour==0
            ok = any(abs(ipi-v)<=.010000001 for v in reference[name])
            tracks.append(Track(line, name, seconds, date.strftime('%Y%m%d'), obs, size, ipi, ok))
        if click is not None:
            g = tracks[-1]
            t = round(click*1e6)
            if g.time:
                assert g.time[-1] < t
                assert gap is None or abs(gap*1e6-(t-g.time[-1]))<=10
            g.time.append(t)
            g.lines.append(line)
            g.formula.append(gap is not None)
    book.close()
    return tracks


def inventory(tracks):
    names = defaultdict(set)
    over = set()
    for g in tracks:
        names[g.name].add(g.key())
        count = sum(x>g.seconds*10**6 for x in g.time) if g.seconds else None
        print('track', g.row, *g.key(), g.ipi, int(g.match), len(g.time), sum(g.formula), count)
        if count:
            over.add(g.name)
    conflicts = {k for k in names if k and len(names[k])>1}
    print('conflicts', sorted(conflicts), 'over', sorted(over))
    return conflicts | over


def typical(t):
    gaps = [b-a for a,b in zip(t,t[1:])]
    m = median(gaps)
    if 350000<=min(gaps) and max(gaps)<=1300000 and all(5*abs(x-m)<=m for x in gaps):
        return m


def cue(a, b, count):
    t = b[-1]
    k = bisect_right(a.time,t)
    if k<5:
        return
    u = a.time[k-5:k]
    scale = typical(u[:4])
    gap = u[4]-u[3]
    if not scale or not 350000<=gap<=1300000 or not 10000<=t-u[-1]<scale:
        return
    diffs = sorted(x-y for x in u for y in b)
    if min(map(abs,diffs))<=2000:
        count['shared histories'] += 1
        return
    if any(v-w<=5000 for w,v in zip(diffs,diffs[2:])):
        count['fixed copy'] += 1
        return
    return u[-1], a, k, gap/scale-1


@dataclass
class Case:
    a: int
    b: int
    name: str
    day: str
    key: tuple
    line_a: int
    line_b: int
    time_b: int
    target: int
    state: str
    base: int
    last: int
    change: float
    strict: bool
    spaced: bool
    published: bool
    marked: bool
    age: int
    actual: int

    def scores(self):
        x = self.base
        move = .1*self.change
        own = .1*max(-.2,min(.2,self.last/x-1))
        values = [x, x*(1+move), x*(1-move), x*(1+own), self.last, self.last*(1+move)]
        return np.abs(np.array(values)-self.actual)/1000


def issues(tracks, exclude, broken=False):
    for b in tracks:
        count = Counter()
        if not all(b.key()):
            print('excluded', broken, b.row, len(b.time))
            continue
        others = [a for a in tracks if a is not b and all(a.key()) and
                  (a.name==b.name if broken else a.key()==b.key())]
        for j,t in enumerate(b.time):
            if t+1500000>b.seconds*10**6:
                count['edge'] += 1
                continue
            h = b.time[j-3:j+1]
            m = typical(h) if j>=3 else None
            if not m:
                count['history'] += 1
                continue
            options = [v for a in others if (v:=cue(a,h,count))]
            if not options:
                count['no A'] += 1
                continue
            options.sort(key=lambda x:-x[0])
            z,a,k,c = options[0]
            if len(options)>1 and z==options[1][0]:
                count['tie'] += 1
                continue
            f = b.time[j+1] if j+1<len(b.time) else None
            state = 'scored'
            if f is None or f-t>1500000:
                state = 'missing'
            elif f-t<=10000:
                state = 'underway'
            elif any(bisect_right(o.time,f+2000)>bisect_right(o.time,f-2001) for o in others):
                state = 'disputed'
            count[state] += 1
            r = Case(a.row,b.row,b.name,b.date,b.key(),a.lines[k-1],b.lines[j],t,
                     b.lines[j+1] if f else -1,state,m,h[-1]-h[-2],max(-.2,min(.2,c)),
                     b.name not in exclude and a.match and b.match,
                     min(a.ipi,b.ipi)>=2 and abs(a.ipi-b.ipi)>=.5-1e-10,
                     all(b.formula[j-2:j+1]+a.formula[k-4:k]),
                     bool(f and b.formula[j+1]),t-z,f-t if f else -1)
            print('trial',int(broken),a.row,b.row,r.line_a,r.line_b,r.target,state,
                  m,r.last,r.change,r.actual,r.age,*map(int,(r.strict,r.spaced,r.published,r.marked)))
            if state!='underway':
                yield r
        print('counts',int(broken),b.row,dict(count))


def report(rows,label):
    print('test',label,len(rows))
    group = defaultdict(list)
    for r in rows:
        group[r.day].append(r)
    rng = np.random.default_rng(23)
    means, nulls, bounds = [], [], []
    for date, day in sorted(group.items()):
        valid = [r for r in day if r.state=='scored']
        errors = [r.scores() for r in valid]
        total = sum(v[0]-v[1] for v in errors)
        risk = sum(.0001*r.base*abs(r.change) for r in day if r.state!='scored')
        bounds.append([(total-risk)/len(day),(total+risk)/len(day)])
        if not valid:
            print('empty',date,len(day))
            continue
        daily = np.mean(errors,axis=0)
        means.append(daily)
        shuffled = np.zeros(999)
        for key in sorted({r.key for r in valid}):
            s = sorted([r for r in valid if r.key==key],key=lambda r:(r.time_b,r.line_b))
            indices = (np.arange(len(s))[None,:]-rng.integers(len(s), size=(999,1))) % len(s)
            alt = np.array([r.change for r in s])[indices]
            y,x = np.array([[r.actual,r.base] for r in s]).T
            shuffled += np.sum(abs(x-y)-abs(x*(1+.1*alt)-y),axis=1)/1000
            print('record',key[0],key[1],key[3],key[4],len(s),
                  *np.mean([r.scores() for r in s],axis=0).round(5))
        nulls.append(shuffled/len(valid))
        print('date', date, len(valid), len(day)-len(valid), sum(r.marked for r in valid),
              sum(v[0]>v[1] for v in errors),sum(v[0]<v[1] for v in errors),*daily.round(6))
    if not means:
        return
    gain = np.array([v[0]-v[1] for v in means])
    nulls = np.mean(nulls,axis=0)
    print('mean',label,len(means),sum(r.state=='scored' for r in rows),*np.mean(means,axis=0).round(6),
          'gain',round(np.mean(gain),6),'tail',(1+sum(nulls>=np.mean(gain)-1e-9))/1000,
          'bounds',*np.mean(bounds,axis=0).round(6))
    if len(means)>1:
        print('omit',label,*np.round((sum(gain)-gain)/(len(gain)-1),6))


def run(root,split):
    selected = [g for g in load(root) if (g.date<'20240401')==(split=='early')]
    exclude = inventory(selected)
    rows = list(issues(selected,exclude))
    for label,check in [('all',lambda r:True),('strict',lambda r:r.strict),
                        ('spaced',lambda r:r.spaced),('both',lambda r:r.spaced and r.strict),
                        ('published',lambda r:r.published)]:
        report([r for r in rows if check(r)],label)
    report(list(issues(selected,exclude,True)),'name-only')


if __name__ == '__main__':
    assert sys.argv[2] in ('early','april')
    run(Path(sys.argv[1]),sys.argv[2])
