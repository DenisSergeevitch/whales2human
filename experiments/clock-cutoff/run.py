"""Paired calibration on different dates. No query about real pair scores."""
from collections import Counter, defaultdict
from copy import copy, deepcopy
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import argparse
import csv
import gzip
import sys
import zlib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import Clock, fitted, prefix, pushed, reader, terminal

TOLD = 2.06 / 2.2
OLD = 351400
NAMES = ('completed', 'beats', 'kept', 'marks')


def caps():
    path = Path(__file__).resolve().parents[1]/'heard-click/results/pairs.csv.gz'
    if sha256(path.read_bytes()).hexdigest() != '6cabc2de88b0f0ba42f14802b22ccfe6a77bcaa160528d4260650989b58ef188':
        raise ValueError('Check pair inventory')
    with gzip.open(path, 'rt') as f:
        ids = [(r['recorder'], r['recording'], r['whale_b'], r['minute']) for r in csv.DictReader(f)]
    out = {who: Counter(t[:2] for t in data) for who, data in [('all',ids), ('nearest',set(ids))]}
    assert [sum(x.values()) for x in out.values()] == [10981,6489]
    return out


def thin(sample, rows, seed, quota):
    # #3811 keeps Python int recording indices and NumPy int64 whale keys.
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    def order(r):
        return zlib.crc32(f"{seed} {r[0]} {r[1]} {r[2]} {r[3]}".encode())
    return [r for i,block in by.items() for r in sorted(block,key=order)[:quota[sample[i][:2]]]]


def paired_rows(h, sample, rho, donors, rng, who, clocks, ms, verify=False):
    rows = []
    for i,(station, rec, tracks) in enumerate(sample):
        if not donors[i]:
            continue
        if any(sample[j][1][:8] == rec[:8] for j,_ in donors[i]):
            raise ValueError('A and B share a date')
        other = list(donors[i].values())
        for n,b in tracks.items():
            if not b.minutes:
                continue
            response = copy(b)
            if ms:
                if verify:
                    check = [SimpleNamespace(beats=clocks[a].anchor,beat=clocks[a].period,
                                             at=a.at,age=a.age) for a in other]
                    expected = h.pushed(b,check,ms*TOLD,who,False,deepcopy(rng))
                moved = pushed(h,b,other,ms*TOLD,who,rng,clocks)
                if verify:
                    np.testing.assert_allclose(moved,expected,atol=1e-12,rtol=0)
                response.set(moved,b.n)
            for key,a in donors[i].items():
                rows.extend((i,n,key,*v) for v in h.pair(a,response,rho[station]))
    return h.nearest(rows) if who == 'nearest' else rows


def score(h, rows, seed):
    e, sd, p, n, _ = h.total(rows,np.random.default_rng(seed+1000000),4000)
    if not n or not np.isfinite([e,sd,p]).all():
        raise ValueError((seed,n,e,sd,p))
    return n,e,sd,p


def setup(h, sample, rho, quotas):
    seed = OLD
    rng = np.random.default_rng(seed)
    donors = h.strangers(sample, rng)
    expected = [(3.0366,2.78), (2.7145,2.43), (2.0271,1.70), (1.4128,1.15)]
    for name, (all_e, selected_e) in zip(NAMES,expected):
        clocks = {a: fitted(a,name) for _,_,w in sample for a in w.values()}
        rows = paired_rows(h,sample,rho,donors,deepcopy(rng),'all',clocks,2.2,verify=(name=='kept'))
        reduced = thin(sample,rows,seed,quotas['all'])
        full,selected = (score(h,x,seed) for x in (rows,reduced))
        print(seed,name,full[0],f'{full[1]:.6f}',selected[0],f'{selected[1]:.6f}',flush=True)
        if (round(full[1],4),round(selected[1],2)) != (all_e,selected_e):
            raise ValueError('Compare #3811 setup before proceeding')


def cached(h, t, folder):
    if folder is None:
        return prefix(h,t)
    path = folder/(sha256(t.tobytes()).hexdigest()+'.npy')
    if not path.exists():
        model = prefix(h,t)
        np.save(path,np.column_stack((model.anchor,model.period)),allow_pickle=False)
    val = np.load(path,allow_pickle=False)
    if val.shape != (len(t),2):
        raise ValueError('Bad local prefix cache')
    for j in (len(t)//3, 2*len(t)//3, len(t)-1):
        np.testing.assert_allclose(val[j],terminal(h,t[:j+1]),rtol=0,atol=1e-12,equal_nan=True)
    return Clock(t,val[:,0],val[:,1])


def omit(sample, rows, h):
    labels = h.encounter(sample,rows)
    mask = np.array([sample[r[0]][1][:8] == '20180909' for r in rows])
    group, = set(labels[mask])
    return [r for r,g in zip(rows,labels) if g != group]


def pair_scores(h, sample, rho, seeds, quotas, models):
    """Uniform paired random draws. Match the same ordered row keys for the extra comparison."""
    for seed in seeds:
        rng = np.random.default_rng(seed)
        donors = h.strangers(sample, rng)
        for who in ('all','nearest'):
            sizes = [2.2]
            if seed < 381264:
                sizes += [1.3 if who == 'all' else 1.7, 0.]
            for size in sizes:
                sets = {}
                for label in (('kept','prefix') if size else ('none',)):
                    rows = paired_rows(h,sample,rho,donors,deepcopy(rng),who,
                                       models.get(label),size)
                    short = thin(sample,rows,seed,quotas[who])
                    index = {r[:4]: r for r in short}
                    if len(index) != len(short):
                        raise ValueError('Duplicate key')
                    sets[label] = score(h,rows,seed), short, index
                first = next(iter(sets.values()))[2]
                common = [k for k in first if all(k in z[2] for z in sets.values())]
                for label,(full,short,index) in sets.items():
                    matched = [index[k] for k in common]
                    n,e,sd,p = score(h,short,seed)
                    saved = score(h,matched,seed)
                    without = score(h,omit(sample,short,h),seed)
                    yield [seed,who,label,size,full[0],full[1],n,e,sd,p,saved[0],saved[1],without[0],without[1]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--setup',action='store_true')
    parser.add_argument('--cache',type=Path,help='optional private directory for locally derived prefix states')
    parser.add_argument('--first',type=int,default=381200)
    parser.add_argument('--last',type=int,default=381327)
    args = parser.parse_args()
    if not 381200 <= args.first <= args.last <= 381327:
        parser.error('Use the planned seeds')
    h, raw = reader().inputs(args.folder)
    # Match the key type in heard.load for reproducible CRC32 ordering.
    sample = [(n,r,{np.int64(k): a for k,a in w.items()}) for n,r,w in raw]
    rho, quotas = h.hang(sample), caps()
    if args.setup:
        setup(h,sample,rho,quotas)
        return
    if args.cache:
        args.cache.mkdir(parents=True,exist_ok=True)
    sources = [a for _,_,w in sample for a in w.values()]
    models = {'kept': {a:fitted(a,'kept') for a in sources},
              'prefix': {a:cached(h,a.raw,args.cache) for a in sources}}
    writer = csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow('seed who clock ms raw_n raw_E n E sd p common_n common_E drop_n drop_E'.split())
    for row in pair_scores(h,sample,rho,range(args.first,args.last+1),quotas,models):
        writer.writerow([f'{v:.9f}' if isinstance(v,float) else v for v in row])
        sys.stdout.flush()


if __name__ == '__main__':
    main()
