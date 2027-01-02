"""Five-receiver precision diagnostic using #3251 public tables only."""
from collections import Counter
import copy
from hashlib import sha256
from pathlib import Path
import runpy
from types import SimpleNamespace
import numpy as np

HERE = Path(__file__).resolve().parent
D = HERE/'measured-whales'
METHODS = ('both','surface','nearest','support')


def rebuild(loc, judge):
    points, delay = loc.grid()
    times = list(judge.A.values())
    rng = np.random.default_rng(0)
    chance = []
    for _ in range(4):
        shifted = [np.sort((t+s)%1200) for t,s in zip(times,rng.uniform(30,1100,5))]
        chance.extend(v for v,_ in loc.chains(loc.peaks(shifted,points,delay),3))
    real = loc.chains(loc.peaks(times,points,delay),8)
    parts = [loc.segment(times,p) for v,p in real if v>=2*max(chance)]
    tracks = loc.join([p for p in parts if len(p)])
    print('chance',max(chance),'real',[v for v,p in real],'segments',len(parts))
    return {i:p[:,:4]*np.array([1,1,1,-1]) for i,p in enumerate(tracks)}


def geometry(original, rebuilt):
    ref = np.concatenate(list(original.values()))
    replay = np.concatenate(list(rebuilt.values()))
    distances = [np.linalg.norm(ref[ref[:,0]==t,1:]-xyz,axis=1).min()
                 for t,*xyz in replay if np.any(ref[:,0]==t)]
    shared = Counter(map(tuple,ref)) & Counter(map(tuple,replay))
    return dict(tracks=len(rebuilt),fixes=len(replay),exact=sum(shared.values()),
                common_time=len(distances),median_m=f'{np.median(distances):.3f}',
                max_m=f'{max(distances):.3f}')


def evaluate(c, select, judge):
    minutes,clicks,sequences = [c.table(D/name) for name in ('minutes.csv','clicks.csv','every_whale.csv')]
    out = []
    for w in sequences:
        m = w['microphone']
        def same(r):
            return r['microphone']==m and r['whale']==w['whale']
        lines = list(filter(same,minutes))
        times = [float(r['s']) for r in clicks if same(r)]
        label = c.one(w,judge,c.TEST,lines,times)
        eligible = len(lines)>=4 and float(w['score'])>=4
        s,echo,ground = [np.array([float(r[k]) for r in lines]) for k in ('s','echo','copy')]
        depth = c.TEST[m][4]
        est = c.both(echo,ground,depth)[0]
        guess = c.guess(echo,depth,700)
        options = {}
        for k in judge.P:
            dist,_,ok = judge.far(k,m,s)
            if eligible and ok.sum()>=2:
                options[k] = dict(support=int(ok.sum()),both=c.off(est[ok],dist[ok]),
                                  surface=c.off(guess[ok],dist[ok]))
        ref = label['likest'] if label['counts'] else None
        if ref is not None:
            assert ref in options
        other = {k:v for k,v in options.items() if k!=ref}
        row = dict(mic=m,known=label['known'],eligible=eligible,n=len(options),ref=ref,
                   published=int(w['likest']) if int(w['counts']) else None)
        for method in METHODS:
            choice = select.decide(options,method)
            row[method] = ('hold' if choice is None else 'correct' if choice==ref else 'wrong',
                           select.decide(other,method) is not None)
        out.append(row)
    return out


def main():
    for path,pin in [('adeon/bahamas.py','0968c9f7f3a060f4d5313565aeaede642122193fe323d9a75e713d6f9aaf7126'),
                     ('id_rangeselect.py','e976f5096ea74e30a27e0f6d8fa8f196be7a6cf00a67a1efeefc79e4f9f2b7cf')]:
        assert sha256((HERE/path).read_bytes()).hexdigest()==pin
    select = SimpleNamespace(**runpy.run_path(str(HERE/'id_rangeselect.py')))
    select.verify()
    c = SimpleNamespace(**runpy.run_path(str(D/'count.py')))
    loc = SimpleNamespace(**runpy.run_path(str(HERE/'adeon/bahamas.py')))
    base = c.Judge(D,c.TEST)
    assert list(base.A)==list('ABCEF')
    full = rebuild(loc,base)
    rounded = {k:np.round(v,1) for k,v in full.items()}
    support, results = [], []
    for version, tracks in [('published',base.P),('full',full),('rounded',rounded)]:
        judge = copy.copy(base)
        judge.P = tracks
        rows = evaluate(c,select,judge)
        if version=='published':
            assert all(r['ref']==r['published'] for r in rows)
            original = rows
        support.append(dict(version=version,**geometry(base.P,tracks),
                            sequences=len(rows),eligible=sum(r['eligible'] for r in rows),
                            supported=sum(r['n']>0 for r in rows),
                            competing=sum(r['n']>=2 for r in rows),
                            candidates=sum(r['n'] for r in rows),known=sum(r['known'] for r in rows),
                            lost=sum(r['published'] is not None and r['ref'] is None for r in rows),
                            new=sum(r['published'] is None and r['ref'] is not None for r in rows)))
        for common in (False,True):
            for competing in (False,True):
                panel = [(r,o) for r,o in zip(rows,original) if r['ref'] is not None
                         and (not common or r['published'] is not None) and (not competing or r['n']>=2)]
                for method in METHODS:
                    stats = Counter(r[method][0] for r,o in panel)
                    results.append(dict(version=version,common=int(common),competing=int(competing),
                                        method=method,n=len(panel),units=len({(r['mic'],r['ref']) for r,o in panel}),
                                        correct=stats['correct'],wrong=stats['wrong'],hold=stats['hold'],
                                        absent=sum(r[method][1] for r,o in panel),
                                        change=sum(r[method][0]!=o[method][0] for r,o in panel) if common else '',
                                        absent_change=sum(r[method][1]!=o[method][1] for r,o in panel) if common else ''))
    select.write('five-support',support)
    select.write('five',results)


if __name__ == '__main__':
    main()
