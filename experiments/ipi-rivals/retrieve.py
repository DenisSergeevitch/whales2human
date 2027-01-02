"""One query per direction and track with at least one same-block pace rival."""
from collections import defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
DIGEST = '499a4f8bd112d4b455c8210cc2aeefd728d3b20781237015ccf4fabe52cc596b'
PATHS = [('d1','e2'),('e1','d2')]


def read(path):
    raw = Path(path).read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==DIGEST
    blocks = defaultdict(dict)
    for r in csv.DictReader(raw.decode().splitlines(),delimiter='\t'):
        block = blocks[r['file_name'],int(r['block_idx'])]
        i = int(r['track_idx'])
        assert i not in block
        for key in ['med_ici_s']+[a+s for pair in PATHS for a in pair for s in ('_ipi_ms','_q')]:
            r[key] = D(r[key])
            assert r[key].is_finite()
        block[i] = r
    return blocks


def choose(dist,rule):
    if not dist:
        return None
    limit = min(dist.values()) if rule=='nearest' else D('.15')
    hits = [i for i,d in dist.items() if d<=limit]
    return hits[0] if len(hits)==1 else None


def queries(blocks,rule):
    for key,block in blocks.items():
        assert len({(r['ocean'],r['iso_week']) for r in block.values()})==1
        for i,a in block.items():
            pool = {j:b for j,b in block.items() if abs(a['med_ici_s']-b['med_ici_s'])<=D('.15')}
            if len(pool)<2:
                continue
            for x,y in PATHS:
                dist = {j:abs(a[x+'_ipi_ms']-b[y+'_ipi_ms']) for j,b in pool.items()
                        if rule!='quality' or min(a[x+'_q'],b[y+'_q'])>=2}
                picked = choose(dist,rule)
                missing = choose({j:d for j,d in dist.items() if j!=i},rule)
                yield (a['ocean'],a['iso_week'],key,picked==i,
                       picked is not None,missing is not None)


def summarize(rows):
    n = len(rows)
    weeks = len({r[:2] for r in rows})
    blocks = len({r[2] for r in rows})
    ok,take,false = [sum(r[j] for r in rows) for j in (3,4,5)]
    def ratio(a,b):
        return f'{a/b:.6f}' if b else ''
    return [weeks,blocks,n,ok,take-ok,take,false,ratio(ok,take),ratio(take,n),ratio(false,n)]


def main(path):
    blocks = read(path)
    with (HERE/'counts.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('rule ocean omitted_ordinal weeks blocks queries correct wrong issued removed_issued precision coverage removed_rate'.split())
        for rule in ('unique','quality','nearest'):
            queries_all = list(queries(blocks,rule))
            for ocean in ['all',*sorted({r[0] for r in queries_all})]:
                rows = [r for r in queries_all if ocean in ('all',r[0])]
                weeks = sorted({r[:2] for r in rows})
                for k,omit in enumerate([None]+weeks):
                    out.writerow([rule,ocean,k or 'none',*summarize([r for r in rows if r[:2]!=omit])])


if __name__ == '__main__':
    main(sys.argv[1])
