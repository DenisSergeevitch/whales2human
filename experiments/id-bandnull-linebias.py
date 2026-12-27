"""Role-stratified exact recovery on #3306 line-padded S07 inputs."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys
from unittest.mock import patch
import soundfile as sf

root,edge,stereo,agree = sys.argv[1:]
src = Path(edge).read_bytes()
if sha256(src).hexdigest()!='17fe737edae9dab4f2bccb197d710bfe3f12417370215324b21de36646e077f5':
    raise ValueError('Expected strictedge from 9b662599a')
env = {}
with patch.object(sys,'argv',[edge,root,stereo,agree]):
    exec(compile(src.split(b'\nresults = defaultdict')[0],edge,'exec'),env)
s,m = env['s'],env['m']
mapping = dict(zip(s['files'],s['lines'],strict=True))
observed = []
for c in s['valid']:
    x,fs = sf.read(s['files'][c['k']])
    assert fs==120000
    for ch in range(2):
        y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x[:,ch],4,5,padtype='line'))
        result = env['evaluate'](c,y,False)
        observed.append((ch+1,c,result))

for ch in (1,2):
    for first in (False,True):
        counts = Counter()
        for channel,c,r in observed:
            if ch==channel and (not first or c['first']):
                counts.update(r)
        with Path(edge).with_suffix('.csv').open() as f:
            archived = next(v for v in csv.DictReader(f) if v['method']=='line' and
                            int(v['channel'])==ch and v['comparison']=='all' and
                            v['unit']==('first' if first else 'all'))
        assert all(int(archived[k])==v for k,v in counts.items())
        if not first:
            assert (counts['n'],counts['all_target'],counts['gate_target'])==(215,71,49)

data = []
for ch,c,r in observed:
    row = s['rows'][mapping[c['k']]]
    assert row['REC']==c['rec'] and int(Decimal(row['nClicks']))==len(c['target'])
    val = row['Focal'].strip()
    flag = str(int(Decimal(val))) if val in ('0','0.0','1','1.0') else 'unknown'
    metrics = dict(complete=r['complete'],before=r['all_target'],after=r['gate_target'],
                   solo_before=r['all_solo_target'],solo_after=r['gate_solo_target'],
                   lost=r['all_target']-r['gate_target'],issued_after=r['gate_issued'])
    assert metrics['lost']>=0
    data.append(dict(channel=ch,flag=flag,rec=c['rec'],count=len(c['target']),
                     nominal=s['screen'](c['target']),first=c['first'],metrics=metrics))


def totals(subset):
    return {key:sum(d['metrics'][key] for d in subset) for key in metrics}


def contrast(subset,match_count):
    cells = defaultdict(lambda:{'0':[],'1':[]})
    for d in subset:
        if d['flag'] in ('0','1'):
            cells[d['rec'],d['count'] if match_count else None][d['flag']].append(d)
    mixed = {k:v for k,v in cells.items() if v['0'] and v['1']}
    out = dict(cells=len(mixed),recs=len({k[0] for k in mixed}),
               n0=sum(len(v['0']) for v in mixed.values()),n1=sum(len(v['1']) for v in mixed.values()))
    for key in ('complete','before','after','solo_after'):
        rates = {flag:[mean(int(d['metrics'][key]) for d in v[flag]) for v in mixed.values()]
                 for flag in ('0','1')}
        for flag,values in rates.items():
            out[key+flag] = mean(values) if mixed else ''
        out[key+'_diff'] = out[key+'1']-out[key+'0'] if mixed else ''
    return out


groups,controls,cells = [],[],[]
for ch in (1,2):
    for unit in ('all','first'):
        sub = [d for d in data if d['channel']==ch and (unit=='all' or d['first'])]
        for eligible in ('all','count','timing'):
            panel = [d for d in sub if eligible=='all' or (4<=d['count']<=7 if eligible=='count' else d['nominal'])]
            base = dict(channel=ch,unit=unit,eligible=eligible)
            for rec,n in sorted({(d['rec'],d['count']) for d in panel}):
                pair = [[d for d in panel if d['rec']==rec and d['count']==n and d['flag']==f] for f in ('0','1')]
                if all(pair):
                    for flag,v in enumerate(pair):
                        cells.append(dict(**base,rec=rec,count=n,flag=flag,n=len(v),**totals(v)))
            for rec in ['all']+sorted({d['rec'] for d in panel}):
                for flag in ('0','1','unknown'):
                    v = [d for d in panel if d['flag']==flag and (rec=='all' or d['rec']==rec)]
                    groups.append(dict(**base,rec=rec,flag=flag,n=len(v),**totals(v)))
                for mc in (False,True):
                    kept = [d for d in panel if d['rec']!=rec]
                    controls.append(dict(**base,omit='none' if rec=='all' else rec,
                                         match='REC_count' if mc else 'REC',**contrast(kept,mc)))
for suffix,rows in [('',groups),('-controls',controls),('-cells',cells)]:
    with Path(__file__).with_name('id-bandnull-linebias'+suffix+'.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
