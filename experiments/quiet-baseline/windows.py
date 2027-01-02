"""Rebuild the T-3274 time grid, then find disjoint control windows."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from math import ceil
from pathlib import Path
import csv
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/'slow-listeners'
# All times except the parent floating-point checks are in hundredths of a second.
WIDTH = 500
PINS = {
    '2022-bouts.csv': '878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4',
    '2022-listeners.csv': '01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4',
    '2022-recordings.csv': '22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0',
    '2023-bouts.csv': '173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b',
    '2023-listeners.csv': '43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919',
    '2023-recordings.csv': 'fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d',
    '2024-bouts.csv': '65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31',
    '2024-listeners.csv': '9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40',
    '2024-recordings.csv': '62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9',
}


def rows(year, kind):
    path = DATA/f'{year}-{kind}.csv'
    if sha256(path.read_bytes()).hexdigest()!=PINS[path.name]:
        raise ValueError(path.name)
    with path.open() as source:
        return list(csv.DictReader(source))


def tick(value):
    whole, part = value.split('.')
    if len(part)!=2 or not part.isdecimal() or not whole.isdecimal():
        raise ValueError(value)
    return 100*int(whole)+int(part)


def week(rec):
    stamp = datetime.strptime(rec.split('.')[1],'%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
    return int(stamp.timestamp())//604800, stamp


def disjoint(a,b,c,d):
    return b<=c or a>=d


def clock(t,gap):
    return t//WIDTH, -(-(t+gap+270)//WIDTH)


def valid(begin, previous, length):
    return 6000<=begin<=length-6000 and (previous is None or begin-previous>9000)


def anchors(t,gap,length,bouts,bins):
    """Candidate j indices, disjoint-partner matrix and original count."""
    j,a = clock(t,gap)
    ahead = a-j
    left,right = (j-8)*WIDTH,(a+4)*WIDTH
    times = []
    for h in range(12, (length-6000)//WIDTH+1):
        if h*WIDTH+t%WIDTH>length-6000 or h+ahead+4>bins:
            continue
        p,q = (h-8)*WIDTH,(h+ahead+4)*WIDTH
        if disjoint(p,q,left,right) and all(disjoint(p,q,s,e+3000) for s,e,_ in bouts):
            times.append(h)
    keep = np.asarray(times,dtype=int)
    apart = abs(keep[:,None]-keep[None,:]) >= ahead+12
    ok = apart.any(axis=1)
    return keep[ok], apart[np.ix_(ok,ok)], len(times)


def integrated(w, length, gap):
    """Continuous uniform mean of L, E, Y by lengths of intersecting time intervals."""
    lo, hi = 6000, length-6000
    start = WIDTH*np.arange(len(w))
    def average(edges):
        span = np.maximum(0,np.minimum(edges+WIDTH,hi)-np.maximum(edges,lo))
        if span.sum()!=hi-lo:
            raise ValueError('Incomplete uniform control window')
        return w@span/(hi-lo)
    return np.array([average(start+4*WIDTH),average(start+8*WIDTH),
                     average(start-WIDTH-gap-270)])


@dataclass
class Case:
    year: int
    name: str
    wk: int
    listener: str
    start: int
    mix: bool
    cue: np.ndarray       # L, E, Y
    uniform: np.ndarray
    parent: tuple         # Y from chance.py, rate.py
    available: int
    controls: np.ndarray  # retained anchors by L, E, Y
    residuals: np.ndarray # each minus all references disjoint from that target

    def state(self):
        if not self.available:
            return 'none'
        if not len(self.controls):
            return 'no-pair'
        return 'keep'


def rebuild(year):
    lengths = {r['recording']:int(r['seconds']) for r in rows(year,'recordings')}
    calls, tracks = defaultdict(list),defaultdict(list)
    for r in rows(year,'bouts'):
        calls[r['recording']].append(tuple(tick(r[k]) for k in ['begin','end','gap']))
    for r in rows(year,'listeners'):
        if r['who']=='listener':
            n = np.array([int(c,36) for c in r['clicks_in_5s']],dtype=int)
            tracks[r['recording']].append((r['bearing'],np.convolve(n,np.ones(4,dtype=int),'valid')))
    cases = []
    missing, diff = 0, [0,0]
    for name, bouts in calls.items():
        length = lengths[name]*100
        wk,_ = week(name)
        bouts.sort(key=lambda v:v[0])
        for i,(t,end,gap) in enumerate(bouts):
            prev = bouts[i-1][0] if i else None
            if not valid(t,prev,length):
                continue
            j,a = clock(t,gap)
            exact = ceil((t/100+(gap/100+2.7))/5)
            rate = ceil((t/100+gap/100+2.7)/5)
            mix = any(h!=i and not disjoint((j-8)*WIDTH,(a+4)*WIDTH,s,z+3000)
                      for h,(s,z,_) in enumerate(bouts))
            for bearing,w in tracks[name]:
                if j<8 or a>=len(w):
                    missing+=1
                    continue
                diff[0]+=exact!=a
                diff[1]+=rate!=a
                indices, apart, available = anchors(t,gap,length,bouts,len(w)+3)
                u = np.column_stack((w[indices-4],w[indices-8],w[indices+a-j]))
                d = u-(apart@u)/apart.sum(1)[:,None]
                cases.append(Case(year,name,wk,bearing,t,mix,np.array([w[j-4],w[j-8],w[a]]),
                                  integrated(w,length,gap),(w[exact],w[rate]),available,u,d))
    dates, weeks = [], []
    for name in sorted({c.name for c in cases}):
        wk,t = week(name)
        end = t+timedelta(seconds=lengths[name]-1)
        if t.date()!=end.date():
            dates.append(name)
        if wk!=int(end.timestamp())//604800:
            weeks.append(name)
    print(year,'absent bins',missing,'files across date / week',len(dates),len(weeks),
          'changed bins chance / rate',*diff)
    return cases


def data():
    seasons = {year:rebuild(year) for year in [2022,2023,2024]}
    if [len(seasons[y]) for y in seasons]!=[591,559,456]:
        raise ValueError('Compare parent eligibility')
    return seasons
