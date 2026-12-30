"""T-4679. Use pinned release files. Never read unscreened click rows."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import gzip
import hashlib
from pathlib import Path
import sys

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from link import CLOCK, SHUFFLE, SIDE, Marks, angles, fit, gap, inside_gap, test, unit

ROOT = HERE.parents[1]
MINUTES = ROOT/'experiments/whale-minutes'
OLD, NEW = 'BLE2018-384', 'BLE2019-705'
FIELDS = ('panel echoes day file705 file384 index slot state az705 el705 period '
          'az384 el384 lag fit rival early_n early after_n after_span after '
          'time_p time_m side_p side_m refit_link_p refit_link_m refit_p refit_m '
          'gap at384 gap_time_p gap_time_m gap_side_p gap_side_m '
          'at384_n gap_time_p_n gap_time_m_n gap_side_p_n gap_side_m_n').split()


def read(path):
    op = gzip.open if path.suffix=='.gz' else open
    with op(path,'rt',encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def verify(folder, prior):
    files = {}
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        if line and not line.startswith('#'):
            sha, name = line.split()
            files[name] = sha
    if len(files)!=8:
        raise ValueError('Expected eight checksums')
    for name, sha in files.items():
        root = ROOT if name.startswith('experiments/') else folder if name.endswith('.parquet') else prior
        with (root/name).open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest()!=sha:
                raise ValueError('Unrecognized file '+name)


def stamp(s):
    return datetime.strptime(s, '%Y%m%dT%H%M%SZ')


def roster(prior):
    calls = [(i,r) for i,r in enumerate(read(prior/'rows.csv'),2) if not r['out']]
    used = {r['recording'] for _,r in calls}
    byname = defaultdict(list)
    for i,r in calls:
        if r['recorder']==NEW:
            byname[r['recording']].append((i,r))
    held = {Path(r['path']).name.split('.')[1] for r in read(ROOT/'experiments/adeon-coupling-files.csv')
            if r['split']=='held' and r['site']=='BLE'}
    other = {(r['recorder'], r['day']) for r in read(MINUTES/'days.csv') if r['kind']=='other'}
    def screen(rec):
        return {r['recording']:float(r['seconds']) for r in read(MINUTES/'recordings'/(rec+'.csv.gz'))
                if '20191028' <= r['recording'] < '20191117' and float(r['fit'] or 0)>=70
                and r['recording'] not in held and (rec,r['recording'][:8]) not in other}
    x, y = screen(NEW), screen(OLD)
    options = defaultdict(list)
    clocks = {k:stamp(k) for k in set(x)|set(y)}
    for old, duration in sorted(y.items()):
        for new, length in sorted(x.items()):
            dt = (clocks[old]-clocks[new]).total_seconds() - 51
            if dt >= length or dt+duration<=0:
                continue
            for i,r in byname[new]:
                a, z = float(r['first']), float(r['last'])
                if a-17 >= max(0.,dt) and z+19 <= min(length,dt+duration):
                    options['coda',i].append((new,old,dt,a,z,(float(r['bearing']),float(r['height'])),r['first']))
            for j in range(int(duration//60)):
                start = dt+60*j
                if start>=0 and start+60<=length:
                    options['minute',old,j].append((new,old,dt,start+36,start+37,None,''))
    counts = Counter()
    out = []
    for key, pairs in options.items():
        if len(pairs)!=1:
            continue
        panel, index = key[0],key[-1]
        new,old,dt,a,z,caller,first = pairs[0]
        counts[panel] += 1
        if panel=='minute' and (new in used or old in used):
            continue
        day = (clocks[new]+timedelta(seconds=a)).strftime('%Y%m%d')
        out.append((panel,day,new,old,index,dt,a,z,caller,first))
    if (len(calls),len(used),counts['coda'],counts['minute'],len(out))!=(445,129,24,570,546):
        raise ValueError(('File coverage differs',counts,len(out)))
    return sorted(out)


def streams(db, folder, rec, names):
    sql = ('select recording, second::double as t, bearing::double as b, '
           'height::double as h, echo from read_parquet(?) '
           'where recording in (select unnest(?)) and khz < 4.6 order by recording, second')
    data = db.execute(sql, [str(folder/(rec+'.parquet')), sorted(names)]).fetchnumpy()
    if any(np.ma.is_masked(v) for v in data.values()):
        raise ValueError('Missing click field')
    names_in, first, n = np.unique(data['recording'],return_index=True,return_counts=True)
    if set(names_in)!=names:
        raise ValueError(('Uncovered files', sorted(names-set(names_in))))
    out = {}
    for book, start, size in zip(names_in,first,n):
        part = slice(start,start+size)
        v = unit(data['b'][part],data['h'][part])
        t = data['t'][part]
        if (np.diff(t)<0).any() or not (np.isfinite(v).all() and np.isfinite(t).all()):
            raise ValueError(book)
        keep = ~data['echo'][part]
        out[book] = (Marks(t[keep],v[keep]), Marks(t,v))
    return out


def check_row(prior, info, starts):
    if len(prior)!=len(starts):
        raise ValueError(('Listener count', info['index'], len(prior),len(starts)))
    for r,row in zip(prior,starts):
        got = (row['az705'],row['el705'],row['period'],bool(row['gap']))
        want = (r['bearing'],r['height'],r['pace'],float(r['silence'])>0)
        if got!=want:
            raise ValueError(('Published listener', info['index'], got,want))


def evaluate(x,y,a,z,caller,info,early):
    base = fit(x,y,a,caller)
    wrong = [fit(x,y,a,caller,offset) for offset in CLOCK]
    rows = []
    for i,(g,m,state,link) in enumerate(base):
        b,h = angles(g)
        s = gap(x,a,z,g,m)
        row = dict(info, slot=i+1, state=state, az705=f'{b:.1f}', el705=f'{h:.1f}',
                   period=f'{m:.3f}', gap=int(s is not None))
        for col, matches, amount in zip('pm',wrong,CLOCK):
            alias = matches[i][-1]
            row['refit_link_'+col] = int(alias is not None)
            row['refit_'+col] = 0 if alias is None else test(x,y,z+1,g,*alias[:2],rotation=amount)[2]
        if link:
            axis,d,n,rival = link
            az,el = angles(axis)
            post,span,hit = test(x,y,z+1,g,axis,d)
            row.update(az384=f'{az:.4f}',el384=f'{el:.4f}',lag=f'{d:.8f}',fit=n,rival=rival,
                       after_n=post, after_span=f'{span:.5f}', after=hit)
            if early:
                k,_,ok = test(x,y,a-34,g,axis,d)
                row.update(early_n=k,early=ok)
            if s is not None:
                row['at384_n'], row['at384'] = inside_gap(y,s,axis,d,m)
            for key,amount in zip(('time_p','time_m','side_p','side_m'), SHUFFLE+SIDE):
                delta = dict(rotation=amount) if key.startswith('time') else dict(side=amount)
                row[key] = test(x,y,z+1,g,axis,d,**delta)[2]
                if s is not None:
                    row['gap_'+key+'_n'], row['gap_'+key] = inside_gap(y,s,axis,d,m,**delta)
        rows.append(row)
    return rows


def run(folder,prior,dest):
    verify(folder,prior)
    cases = roster(prior)
    listed = defaultdict(list)
    for r in read(prior/'scored/score-listeners.csv'):
        if r['window']=='coda' and r['recorder']==NEW:
            listed[r['recording'],r['first']].append(r)
    with duckdb.connect(config={'threads':1,'memory_limit':'600MB'}) as db:
        p = streams(db,folder,NEW,{v[2] for v in cases})
        q = streams(db,folder,OLD,{v[3] for v in cases})
    output=[]
    for panel,day,new,old,index,dt,a,z,caller,first in cases:
        for echoes in (0,1):
            info = dict(panel=panel, echoes=echoes, day=day,file705=new,file384=old,index=index)
            x, old_marks = p[new][echoes], q[old][echoes]
            y = Marks(old_marks.time+dt,old_marks.unit)
            rows = evaluate(x,y,a,z,caller,info,a-36>=max(0.,dt))
            if panel=='coda' and not echoes:
                check_row(listed[new,first],info,rows)
            output.extend(rows or [dict(info,slot=0,state='none')])
    with dest.open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=FIELDS,lineterminator='\n')
        out.writeheader()
        out.writerows(output)
    print('Verified inputs, 24 coda windows and 522 minute windows, original coda directions and gap flags')


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('tables',type=Path)
    parser.add_argument('study',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    run(args.tables,args.study,args.output)
