"""Only closed-form and finite synthetic tests, no empirical input. Units m, ms."""
from pathlib import Path
from math import sqrt, log, ceil, expm1
import csv

HERE = Path(__file__).resolve().parent

def clocks():
    for s in (2.5, 6.6):
        cases = {
            'shared': [(-s,-s,5000), (s,s,5000)],
            'independent': [(a,b,2500) for a in (-s,s) for b in (-s,s)],
            'opposite': [(-s,s,5000),(s,-s,5000)],
            'rare_opposite': [(0.,0.,9900),(-10*s,10*s,50),(10*s,-10*s,50)]
        }
        for gap in (1,20):
            for name, masses in cases.items():
                n=sum(w for _,_,w in masses)
                assert n==10000
                def rms(f):
                    return sqrt(sum(w*f(a,b)**2 for a,b,w in masses)/n)
                def count(pred):
                    return sum(w for a,b,w in masses if pred(gap+b-a))
                for label,bound in (('sign',0.),('rms_as_hard_bound',2*s)):
                    ok=count(lambda x:x>bound)
                    bad=count(lambda x:x< -bound)
                    yield dict(single_rms_ms=s,gap_ms=gap,law=name,rule=label,
                        first_rms_ms=rms(lambda a,b:a),second_rms_ms=rms(lambda a,b:b),
                        diff_rms_ms=rms(lambda a,b:b-a),weight=n,decided=ok+bad,
                        wrong=bad,abstain=n-ok-bad,risk=bad/(ok+bad) if ok+bad else '')

def travel():
    c=1500
    budget=.001+500/100000
    for d in (20,200,908):
        for r in (0,2,4):
            for v in (0,10,30):
                nominal=1000*d/c
                low=1000*(d-r)/(c+v)-nominal-budget
                high=1000*(d+r)/(c-v)-nominal+budget
                limit=max(abs(low),abs(high))
                yield dict(range_m=d,position_sum_m=r,delta_speed_m_s=v,
                    predicted_ms=nominal,min_error_ms=low,max_error_ms=high,
                    abs_limit_ms=limit,below_1ms=int(limit<1),below_20ms=int(limit<20))

def zero():
    nmin=ceil(log(.05)/log(.95))
    for n in (48,58,59,180,192):
        p=-expm1(log(.05)/n)
        yield dict(hypothetical_n=n,failures=0,upper_one_sided_95=p,
                   target=.05,passes=int(p<=.05),n_min=nmin)

def export(path):
    for name,fn in [('clocks',clocks),('travel',travel),('zero',zero)]:
        rows=list(fn())
        with (path/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
            w.writeheader()
            for row in rows:
                w.writerow({k:format(v,'.12g') if isinstance(v,float) else v for k,v in row.items()})
if __name__=='__main__': export(HERE)
