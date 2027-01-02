"""Recount retrieval outcomes by directed query and deletion, no audio."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from itertools import combinations
import sys

PIN = '499a4f8bd112d4b455c8210cc2aeefd728d3b20781237015ccf4fabe52cc596b'
PATHS = (('d1','e2'),('e1','d2'))


def blocks(path):
    raw = path.read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==PIN
    files, hashes, groups = {}, {}, defaultdict(dict)
    profiles = Counter()
    for r in DictReader(raw.decode().splitlines(),delimiter='\t'):
        name,digest = r['file_name'],r['file_sha256']
        assert files.setdefault(name,digest)==digest and hashes.setdefault(digest,name)==name
        key = name,int(r['block_idx'])
        i = int(r['track_idx'])
        assert i not in groups[key]
        groups[key][i] = r
        for col in ['med_ici_s']+[k+s for pair in PATHS for k in pair for s in ('_ipi_ms','_q')]:
            r[col] = D(r[col])
            assert r[col].is_finite()
        profiles[tuple(r[k+'_ipi_ms'] for pair in PATHS for k in pair)] += 1
    within = competing = 0
    for g in groups.values():
        within += len(g)-len({tuple(r[k+"_ipi_ms"] for pair in PATHS for k in pair) for r in g.values()})
        competing += sum(abs(a['med_ici_s']-b['med_ici_s'])<=D('.15') and
                         all(a[k+'_ipi_ms']==b[k+'_ipi_ms'] for pair in PATHS for k in pair)
                         for a,b in combinations(g.values(),2))
        for k in ('ocean','deployment','date_utc','iso_week','block_utc'):
            assert len({r[k] for r in g.values()})==1
    print('excess profiles within blocks',within,'competing pairs',competing)
    print('files blocks excess_peak_profiles',len(files),len(groups),profiles.total()-len(profiles))
    return groups.values()


def pick(query,candidates,a,b,rule):
    quality = rule=='quality'
    if quality and query[a+'_q']<2:
        return None
    diff = {i:abs(query[a+'_ipi_ms']-r[b+'_ipi_ms']) for i,r in candidates.items()
            if not quality or r[b+'_q']>=2}
    if not diff:
        return None
    limit = min(diff.values()) if rule=='nearest' else D('.15')
    accepted = [i for i,v in diff.items() if v<=limit]
    return accepted[0] if len(accepted)==1 else None


def audit(path):
    by_week = defaultdict(Counter)
    totals = Counter()
    for group in blocks(path):
        for i,r in group.items():
            totals[r['ocean']] += 1
            pool = {j:s for j,s in group.items() if abs(s['med_ici_s']-r['med_ici_s'])<=D('.15')}
            if len(pool)<2:
                continue
            absent = {j:s for j,s in pool.items() if j!=i}
            c = by_week[r['ocean'],r['iso_week']]
            for a,b in PATHS:
                c['queries'] += 1
                for rule in ('gate','nearest','quality'):
                    chosen = pick(r,pool,a,b,rule)
                    c[rule,'right'] += chosen==i
                    c[rule,'wrong'] += chosen is not None and chosen!=i
                    c[rule,'removed'] += pick(r,absent,a,b,rule) is not None

    print('tracks',dict(totals))
    print('scope weeks rule queries exact wrong removal precision coverage removal_rate')
    for scope in [*sorted(totals),'all']:
        rows = [c for (o,w),c in by_week.items() if scope in (o,'all')]
        full = sum(rows,Counter())
        for rule in ('gate','nearest','quality'):
            def metrics(c):
                n = c['queries']
                a,b,h = (c[rule,key] for key in ('right','wrong','removed'))
                return n,a,b,h,a/(a+b) if a+b else float('nan'),(a+b)/n,h/n
            print(scope,len(rows),rule,*metrics(full))
            for metric,vals in zip(('precision','coverage','removal'),
                                   zip(*(metrics(full-c)[-3:] for c in rows))):
                print('omit-one',metric,min(vals),max(vals))


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
