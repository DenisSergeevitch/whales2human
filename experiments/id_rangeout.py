"""Compare echo-only choices with timing references after localizing without query."""
import json
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).parent.resolve()
m = runpy.run_path(str(HERE/'id_rangeselect.py'))
m['verify']()
c = runpy.run_path(str(m['SRC']/'count.py'))


def run(tracks):
    j = c['Judge'](m['SRC'],c['TEST'])
    minutes,clicks,sequences = [c['table'](m['SRC']/f'{name}.csv')
                                for name in ('minutes','clicks','every_whale')]
    decisions,diagnostics = [],[]
    for w in sequences:
        mic,seq = w['microphone'],w['whale']
        j.P = {k:np.array(track) for k,track in enumerate(tracks[mic])}
        def subset(rows):
            return [r for r in rows if (r['microphone'],r['whale'])==(mic,seq)]
        t,echo,copy = (np.array([float(r[k]) for r in subset(minutes)])
                       for k in ('s','echo','copy'))
        depth = c['TEST'][mic][4]
        both = c['both'](echo,copy,depth)[0]
        surface = c['guess'](echo,depth,700)
        eligible = len(t)>=4 and float(w['score'])>=4
        options,coverage = {},{}
        for k in j.P:
            far,_,ok = j.far(k,mic,t)
            coverage[k] = int(ok.sum())
            if eligible and ok.sum()>=2:
                options[k] = dict(support=int(ok.sum()),both=c['off'](both[ok],far[ok]),
                                  surface=c['off'](surface[ok],far[ok]))
        pick = {method:m['decide'](options,method)
                for method in ('both','surface','nearest','support')}
        # The query clicks enter the timing comparison only after choices are fixed.
        times = np.array([float(r['s']) for r in subset(clicks)])
        support = {k:j.support(k,mic,times) for k in j.P}
        order = sorted(support,key=support.get,reverse=True)
        best = order[0] if order else None
        runner = max(0,support[order[1]]) if len(order)>1 else 0
        known = best is not None and support[best]>=max(.75,2*runner)
        ref = best if known and best in options else None
        for k,v in support.items():
            diagnostics.append(dict(mic=mic,sequence=seq,track=k,minutes=coverage[k],
                                    support=round(float(v),6),**{h:round(float(options[k][h]),6)
                                    if k in options else None for h in ('both','surface')}))
        for method,value in pick.items():
            other = {k:r for k,r in options.items() if k!=ref}
            decisions.append(dict(mic=mic,sequence=seq,method=method,eligible=int(eligible),
                old=int(w['counts']),known=int(known),reference=ref,candidates=len(options),pick=value,
                absent=m['decide'](other,method) if ref is not None else None))
    m['write']('out-scores',diagnostics)
    m['write']('out-decisions',decisions)
    totals = []
    for sample,predicate in [('all',lambda r:True),('competing',lambda r:r['candidates']>=2),
                             ('overlap',lambda r:r['old'])]:
        for method in pick:
            rows = [r for r in decisions if r['method']==method and r['reference'] is not None and predicate(r)]
            for omit in ['none',*c['TEST']]:
                s = [r for r in rows if r['mic']!=omit]
                totals.append(dict(sample=sample,method=method,omit=omit,n=len(s),
                    units=len({(r['mic'],r['reference']) for r in s}),
                    correct=sum(r['pick']==r['reference'] for r in s),
                    wrong=sum(r['pick'] not in (None,r['reference']) for r in s),
                    withheld=sum(r['pick'] is None for r in s),
                    absent=sum(r['absent'] is not None for r in s)))
    m['write']('out',totals)


if __name__=='__main__':
    run(json.loads(Path(sys.argv[1]).read_text()))
