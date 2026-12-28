"""Recount decisions and deletion transitions via exact candidate sets."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sys

PIN = '499a4f8bd112d4b455c8210cc2aeefd728d3b20781237015ccf4fabe52cc596b'
LIMIT = F(3,20)


def decisions(early, pool):
    d,e = early
    dd,ee,de,ed = [{i for i,v in pool.items() if abs(x-v[k])<=LIMIT}
                   for x,k in ((d,0),(e,1),(d,1),(e,0))]
    yield 'cross',de & ed,False
    yield 'strict',de & ed,len(de)>1 or len(ed)>1
    yield 'same',dd & ee,False
    yield 'separate',de,False
    yield 'separate',ed,False


def label(matches,blocked,ref):
    if not matches:
        return 'empty'
    if len(matches)>1:
        return 'multiple'
    if blocked:
        return 'blocked'
    return 'correct' if ref in matches else 'wrong'


def replay(path):
    raw = path.read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==PIN
    groups = defaultdict(dict)
    for row in DictReader(raw.decode().splitlines(),delimiter='\t'):
        key = row['file_name'],int(row['block_idx'])
        i = int(row['track_idx'])
        assert i not in groups[key]
        groups[key][i] = ((row['ocean'],row['iso_week']),F(row['med_ici_s']),
                          tuple(F(row[k+'_ipi_ms']) for k in ('d1','e1','d2','e2')))
    results = defaultdict(Counter)
    for block in groups.values():
        for i,(week,pace,peaks) in block.items():
            pool = {j:v[2:] for j,(_,p,v) in block.items() if abs(p-pace)<=LIMIT}
            if len(pool)<2:
                continue
            full = list(decisions(peaks[:2],pool))
            del pool[i]
            for (method,a,x),(other,b,y) in zip(full,decisions(peaks[:2],pool),strict=True):
                assert method==other and b==a-{i}
                prev,post = label(a,x,i),label(b,y,i)
                assert post!='correct'
                if prev=='wrong':
                    assert post=='wrong' and a==b
                elif post=='wrong':
                    assert prev in ('multiple','blocked')
                results[week,method][prev,post] += 1
    return results


def rates(c):
    n = sum(c.values())
    right = sum(v for (s,_),v in c.items() if s=='correct')
    issues = right+c['wrong','wrong']
    removal = sum(v for (_,t),v in c.items() if t=='wrong')
    return n,right,issues-right,removal,right/issues if issues else None,issues/n,removal/n


if __name__ == '__main__':
    data = replay(Path(sys.argv[1]))
    for scope in ('Atlantic','Pacific','all'):
        for method in ('cross','strict','same','separate'):
            weeks = [c for ((o,w),m),c in data.items() if m==method and scope in ('all',o)]
            total = sum(weeks,Counter())
            print(scope,method,'queries exact wrong removal precision coverage removal_rate',*rates(total))
            print(dict(sorted(total.items())))
            for metric,vals in zip(('precision','coverage','removal'),
                                   zip(*(rates(total-c)[-3:] for c in weeks))):
                defined = [v for v in vals if v is not None]
                print('omit',metric,min(defined),max(defined),'undefined',vals.count(None))
