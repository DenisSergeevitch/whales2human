"""T-1348. Do larger changes in interchannel delay predict larger turns?"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stereo_caller_label as stereo

TAG = 'S06/sw15_061bprh10.mat'


def motion(root):
    pins = {name:h for h,name in (s.split() for s in
            Path(__file__).with_name('inputs.sha256').read_text().splitlines() if s and not s.startswith('#'))}
    assert sha256((root/TAG).read_bytes()).hexdigest()==pins[TAG]
    m = loadmat(root/TAG,squeeze_me=True,variable_names=['p','pitch','head','fs'])
    assert m['fs']==10
    q,h = m['pitch'],m['head']
    return np.column_stack((np.cos(q)*np.cos(h),np.cos(q)*np.sin(h),np.sin(q),m['p']))


def swing(x,k):
    return np.degrees(np.arccos(np.clip(x[k,:3]@x[k-20,:3],-1,1)))


def history(x,k):
    return (swing(x,k)+swing(x,k-20))/2


def pairs(calls):
    prev = {}
    by_issue = []
    counts = Counter()
    for c in sorted(calls,key=lambda c:c['start']):
        if c['line']>219 or c['role']!='O':
            continue
        a = prev.get(c['rec'])
        prev[c['rec']] = c
        if not a or c['start']-a['start']>10:
            counts['no prior'] += 1
        elif not a['complete'] or not c['complete'] or a['end']>=c['start']:
            counts['incomplete or overlapping'] += 1
        elif a['delay'] is None or c['delay'] is None:
            counts['unmeasured'] += 1
        else:
            assert max(v['duration']-(v['end']-v['start']) for v in (a,c))<.1
            by_issue.append((a,c))
    print('selection',counts,len(by_issue))
    return sorted(by_issue,key=lambda ac:ac[1]['end'])


def cases(x,links,shift):
    rows,counts = [],Counter()
    last = -np.inf
    for a,c in links:
        issue = c['end']+.6
        i = int(10*(issue+shift))
        k = int(np.ceil(10*(c['start']+shift)))-1
        gap = abs(c['delay']-a['delay'])
        flag = int(gap>4)
        if k<60 or i+20>=268000 or not np.isfinite(x[k-60:i+1]).all():
            counts['history or release'] += 1
            continue
        if issue-last<2:
            counts['overlap'] += 1
            continue
        last = issue
        base = history(x,i)
        assert history(x[:i+1],i)==base
        if i+20>=len(x) or not np.isfinite(x[i+1:i+21]).all():
            counts['lost',flag] += 1
            continue
        counts['kept',flag] += 1
        rows.append(dict(rec=c['rec'],a=a['line'],b=c['line'],i=i,k=k,gap=gap,flag=flag,
                         prev=history(x,k-20),pre=swing(x,k),base=base,
                         added=min(180,base+2*flag),target=swing(x,i+20)))
    print(shift,counts)
    return rows


def report(label,rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['rec']].append(r)
    for group in groups.values():
        for j,r in enumerate(group):
            r['rotated'] = min(180,r['base']+2*group[j-1]['flag'])
    def stats(name,g):
        v = np.array([[abs(r['target']-r[key]) for key in ('base','added','rotated')]+
                      [abs(r['pre']-r['prev']),abs(r['pre']-min(180,r['prev']+2*r['flag']))]
                      for r in g])
        print(name,len(g),sum(r['flag'] for r in g),*v.mean(axis=0).round(6))
    stats(label,rows)
    if label=='main':
        for name,g in groups.items():
            stats(name,g)
            stats('omit '+name,[r for r in rows if r['rec']!=name])
        for f in (0,1):
            print(f,'pre, base, target',np.mean([[r[k] for k in ('pre','base','target')]
                                                for r in rows if r['flag']==f],axis=0))


if __name__=='__main__':
    root = Path(sys.argv[1])
    stereo.verify(root)
    calls = stereo.load_rows(root/stereo.S19A_NAME)
    stats = Counter()
    stereo.measure(calls,root/'S07',stats)
    print('audio',stats)
    links = pairs(calls)
    x = motion(root)
    for s in (0,-.5,.5,-1,1):
        rows = cases(x,links,s)
        report(str(s) if s else 'main',rows)
        if not s:
            with open(sys.argv[2],'w',newline='') as f:
                writer = csv.DictWriter(f,fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            report('strict',[r for r in rows if r['gap']<=2 or r['flag']])
    # Shift the expected audio position within each crop, preserving gaps.
    for c in calls:
        c['start'] -= .025
    stats = Counter()
    stereo.measure(calls,root/'S07',stats)
    print('25 ms decoy',stats,sum(c['delay'] is not None for c in calls))
