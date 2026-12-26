"""T-2237. Vetoes from a dependent cepstral representation."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
import csv
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).parent
root = Path(sys.argv[1])


def read(name,digest):
    p = root/(name+'.csv')
    if sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError(p)
    with p.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-collisionaudit-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:float(v) if isinstance(v,F) else v for k,v in row.items()})


def time(r,side):
    return r[side+'_obj'].split('.')[-2]


def score():
    data = read('adeon-wideband-ipi-days','75c667f90c3c72f8a68d13a6bec133b0756dcc0d15e2c3202ddf202943671a76')
    ref = read('id-ipiprospect-decisions','6275d2dec1ae32a6e1c529a8c951c756b045902aa25eb575c5c7e24ebddbeafc')
    known = {(r['panel'],r['day']):r for r in ref}
    for panel in ('nondev','untouched'):
        groups = defaultdict(list)
        for r in data:
            if r['split']!='DEV' and (panel=='nondev' or r['split']=='BLIND_UNTOUCHED'):
                groups[r['site'],r['season'],r['amar']].append(r)
        for (site,season,amar),rows in sorted(groups.items()):
            for r in rows:
                if D(r['aft_z_joint_h'] or '0')<D('4.5'):
                    continue
                truth = r['station_day']
                old = known.pop((panel,truth))
                candidates = {s['station_day']:s for s in rows if
                              D(s['bef_z_joint_h'] or '0')>=D('4.5') and time(s,'bef')<time(r,'aft')}
                assert set(candidates)==set(old['candidates'].split())
                assert int(truth in candidates)==int(old['present'])
                d = {v:dict(day=truth,panel=panel,site=site,season=season,amar=amar,
                            n=len(candidates),present=int(truth in candidates),rule=v) for v in ('near','single')}
                for name,key in [('joint','ipi_ms'),('cep','cep_ipi_ms')]:
                    dist = sorted((abs(D(r['aft_'+key])-D(s['bef_'+key])),sid) for sid,s in candidates.items())
                    inside = [(gap,k) for gap,k in dist if gap<=D('.25')]
                    tie = len(inside)>1 and inside[0][0]==inside[1][0]
                    for rule,out in d.items():
                        pick = len(inside)==1 or (rule=='near' and inside and not tie)
                        out[name] = inside[0][1] if pick else ''
                        out[name+'_gap'] = inside[0][0] if pick else ''
                        out[name+'_tie'] = int(tie)
                        out[name+'_inside'] = len(inside)
                        if name=='joint':
                            assert old[rule]==out[name]
                for out in d.values():
                    j,c = out['joint'],out['cep']
                    gate = j if j==c else ''
                    weak_q = D(r['aft_z_cep_h'])<D('4.5')
                    weak_b = bool(gate) and D(candidates[gate]['bef_z_cep_h'])<D('4.5')
                    out.update(gate=gate,strict=gate if not (weak_q or weak_b) else '',
                               weak_query=int(weak_q),weak_ref=int(weak_b),
                               cause=('agreed' if gate else 'different' if j and c else
                                      'joint_only' if j else 'cep_only' if c else 'neither'))
                    yield out
    assert not known


def compare(batch):
    for gate in ('gate','strict'):
        n = sum(bool(r[gate]) for r in batch)
        for method in ('joint','cep'):
            ds = Counter(r[method+'_gap'] for r in batch if r[method])
            mass = sum(ds.values())
            assert n<=mass
            for r in batch:
                f = 0
                if r[method]:
                    d = r[method+'_gap']
                    earlier = sum(v for u,v in ds.items() if u<d)
                    f = F(max(0,min(ds[d],n-earlier)),ds[d])
                r[gate+'_'+method] = f
                if method=='joint':
                    r[gate+'_uniform'] = F(n,mass) if r[method] else 0
            assert sum(r[gate+'_'+method] for r in batch)==n


def summarize(rows):
    for panel in ('nondev','untouched'):
        for rule in ('near','single'):
            pool = [r for r in rows if r['panel']==panel and r['rule']==rule]
            splits = [('atleast3',[r for r in pool if r['n']>=3])]
            for key in ('site','season','amar'):
                for val in sorted(set(r[key] for r in pool)):
                    splits.append((val,[r for r in pool if r[key]==val]))
                    if key!='amar':
                        splits.append(('drop'+val,[r for r in pool if r[key]!=val]))
            for split,batch in splits+[('all',pool)]:
                groups = defaultdict(list)
                for r in batch:
                    groups[r['site'],r['season'],r['amar']].append(r)
                for g in groups.values():
                    compare(g)
                n = len(batch)
                known = sum(r['present'] for r in batch)
                for mode in ('joint','cep','gate','gate_joint','gate_cep','gate_uniform',
                             'strict','strict_joint','strict_cep','strict_uniform'):
                    h = wrong = false = 0
                    for r in batch:
                        if '_' in mode:
                            ans = r['cep' if mode.endswith('_cep') else 'joint']
                            w = r[mode]
                        else:
                            ans = r[mode]
                            w = int(bool(ans))
                        h += w*int(ans==r['day'])
                        wrong += w*int(r['present'] and ans!=r['day'])
                        false += w*(1-r['present'])
                    out = dict(panel=panel,rule=rule,split=split,method=mode,present=known,
                               missing=n-known,correct=h,wrong=wrong,false=false,held=n-h-wrong-false)
                    if split=='all':
                        print(panel,rule,mode,known,n-known,*[round(float(x),3) for x in (h,wrong,false,n-h-wrong-false)])
                    yield out


if __name__=='__main__':
    rows = list(score())
    print('panel rule method present missing correct wrong issued_missing withheld')
    write('summary',list(summarize(rows)))
    write('decisions',rows)
    for rule in ('near','single'):
        pool = [r for r in rows if r['panel']=='nondev' and r['rule']==rule]
        print(rule,sorted(Counter(r['cause'] for r in pool).items()))
        print('ties and quality vetoes',sum(r['joint_tie'] for r in pool),sum(r['cep_tie'] for r in pool),
              sorted(Counter((r['weak_query'],r['weak_ref']) for r in pool if r['gate']).items()))
