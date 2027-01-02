"""T-4679. Recount every qualifying direction, control and omission. Standard library."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTROLS = ('time_p','time_m','side_p','side_m','refit_p','refit_m')


def load(path):
    with path.open(newline='') as f:
        rows = list(csv.DictReader(f))
    seen, cells = set(), defaultdict(list)
    for r in rows:
        key = (r['panel'],r['echoes'],r['file705'],r['file384'],int(r['index']))
        slot = int(r['slot'])
        if key+(slot,) in seen or (slot==0)!=(r['state']=='none'):
            raise ValueError('Unexpected direction key')
        seen.add(key+(slot,))
        cells[key].append(slot)
        if not slot:
            continue
        linked = r['state']=='linked'
        if (not all(r[k] in ('0','1') for k in ('gap','refit_p','refit_m','refit_link_p','refit_link_m'))
            or linked!=bool(r['after']) or linked!=bool(r['lag'])):
            raise ValueError('Missing decision')
        if linked and (int(r['fit'])<max(8,2*int(r['rival']))
                      or abs(float(r['lag']))>=2 or any(r[k] not in ('0','1') for k in CONTROLS)):
            raise ValueError('Bad link')
        if bool(r['at384']) != (linked and r['gap']=='1'):
            raise ValueError('Missing gap check')
    expect = Counter({(p,h):n for p,n in [('coda',24),('minute',522)] for h in '01'})
    if Counter(k[:2] for k in cells)!=expect:
        raise ValueError('Incomplete coverage')
    for k,v in cells.items():
        if v!=[0] and v!=list(range(1,len(v)+1)):
            raise ValueError(('Check direction order',k))
        if k[1]=='0' and (k[0],'1',*k[2:]) not in cells:
            raise ValueError('Missing echo control')
    return rows


def n(rows, field):
    return sum(int(r[field] or 0) for r in rows)


def rates(rows):
    linked = [r for r in rows if r['state']=='linked']
    hit = n(rows,'after')
    null = [n(rows,k) for k in CONTROLS]
    gap = (hit-max(null))/len(rows) if rows else None
    return [len(rows),len(linked),hit,*null], gap


def split(rows, fields):
    out = defaultdict(list)
    for r in rows:
        out[tuple(r[k] for k in fields)].append(r)
    return out


def report(panel, mode, rows, audit):
    data = [r for r in rows if r['state']!='none']
    links = [r for r in data if r['state']=='linked']
    stats, excess = rates(data)
    linked_pairs = len(split(links,['file705','file384']))
    linked_days = len(split(links,['day']))
    print(panel, 'including echoes' if int(mode) else 'echoes removed')
    print('windows / no direction',len(split(rows,['file705','file384','index'])),
          len(rows)-len(data), 'file pairs / dates',len(split(rows,['file705','file384'])),
          len(split(rows,['day'])))
    print('decisions', *sorted(Counter(r['state'] for r in data).items()))
    print('eligible / linked / continued / controls',*stats)
    print('linked file pairs / dates',linked_pairs,linked_days,
          'rotated fits',n(data,'refit_link_p'),
          n(data,'refit_link_m'))
    if not data:
        print('insufficient support')
        return
    print('early / covered',n(links,'early'),sum(r['early']!='' for r in links))
    print('gaps / linked gaps / triplets / time and sector controls',
          n(data,'gap'), n(links,'gap'), n(links,'at384'),
          *(n(links,'gap_'+k) for k in CONTROLS[:4]))
    for r in links if panel=='coda' else []:
        print('row, slot, fit, earlier, after, span, hit, gap',
              *(r[k] or '-' for k in ('index','slot','fit','early_n','after_n','after_span','after','gap')))
    if links:
        print('persistence %, yield %, excess points',
              *(f'{x*100:.3f}' for x in [stats[2]/len(links),stats[2]/len(data),excess]))
    first = []
    for files, rs in split(data,['file705','file384']).items():
        index = min(int(r['index']) for r in rs)
        first.extend(r for r in rs if int(r['index'])==index)
    print('first eligible per pair, including all its directions',*rates(first)[0])
    good = True
    for name,fields in [('date',['day']),('pair',['file705','file384'])]:
        groups = split(rows,fields)
        margins = []
        for key, group in sorted(groups.items()):
            keep = [r for r in group if r['state']!='none']
            only,_ = rates(keep)
            if not keep:
                if name=='date':
                    print('date',key[0],'no direction')
                continue
            rest = [r for r in data if tuple(r[k] for k in fields)!=key]
            omitted, delta = rates(rest)
            if delta is not None:
                margins.append(delta)
            else:
                good = False
            margin = '-' if delta is None else f'{100*delta:.4f}'
            audit.append([panel,mode,name,'/'.join(key),*only,*omitted,margin])
            if name=='date':
                print('date',key[0],*only,'drop advantage',margin)
        if margins:
            print(name,'omission range, points',f'{100*min(margins):.4f}',f'{100*max(margins):.4f}')
            good = good and min(margins)>0
    if panel=='coda':
        enough = len(links)>=8 and linked_pairs>=3 and linked_days>=2
    else:
        enough = len(links)>=50 and linked_days>=5
    passed = enough and good and excess>=.10 and stats[2]*2>=len(links)
    print('decision', 'insufficient support' if not enough else 'passed' if passed else 'failed')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv', type=Path,nargs='?',default=HERE/'links.csv')
    p.add_argument('--groups',type=Path)
    args = p.parse_args()
    data = load(args.csv)
    audit = []
    print('Controls in order', *CONTROLS)
    for panel in ('coda','minute'):
        for mode in '01':
            print()
            report(panel,mode,[r for r in data if r['panel']==panel and r['echoes']==mode],audit)
    if args.groups:
        with args.groups.open('w',newline='') as f:
            out = csv.writer(f,lineterminator='\n')
            titles = ['eligible','linked','continued',*CONTROLS]
            out.writerow(['panel','echoes','group','key',*titles,*('without_'+k for k in titles),'drop_points'])
            out.writerows(audit)
