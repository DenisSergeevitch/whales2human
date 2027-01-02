"""Independent marginalization and decision-table checks. No import from score.py."""
import csv
from fractions import Fraction as Q
from itertools import product
from math import sqrt
from pathlib import Path

HERE=Path(__file__).resolve().parent
rules=('retro','prospective','proxy_history','oracle')
states=(0,1)

def marginal(B,r,D):
    e=[Q(1,4),Q(3,4)] if B else [Q(1,2)]*2
    b=[Q(1,4),Q(1,2)]
    y=[[v,1-(1-v)**(1+D)] for v in b]
    eq=lambda a,b: Q(4 if a==b else 1,5)
    bern=lambda a,p: p if a else 1-p
    half=Q(1,2)
    live=[Q(0)]*3
    L=Q(0);cbar=Q(0);target=Q(0)
    # Integrate conditional outcome rather than expanding Xi,Ci,Yi forward:
    # mass[Z] contains the prior probability of this observable history AND Z.
    def add(mass):
        nonlocal L,cbar,target
        total=sum(mass); cue=sum(m*t for m,t in zip(mass,e))
        L+=total;cbar+=cue
        for z,m in enumerate(mass):
            target+=m*(y[z][1]-y[z][0])
            for k,prop in enumerate((half,cue/total,e[z])):
                live[k]+=m*(e[z]*y[z][1]/prop-(1-e[z])*y[z][0]/(1-prop))
    for x in states:
        m=[half*eq(x,z) for z in states];add(m)
        for c,hist,w in product(states,repeat=3):
            post=[m[z]*bern(c,e[z])*bern(hist,y[z][c])*(half+r*(hist-half)) for z in states]
            nextm=[sum(post[z]*eq(z,v) for z in states)*eq(w,v) for v in states]
            add(nextm)
    # Earlier no-cue, later eligible cue. Preintegrate the probability H
    # and E[H Y1] analytically at each paired state, without enumerating Y.
    k=n=Q(0)
    for z,v in product(states,repeat=2):
        m=half*eq(z,v)*(1-e[z])*e[v]
        eh=half+r*(y[z][0]-half)
        ehy=y[z][0]*(half+r/2)
        k+=m*eh;n+=m*(y[v][1]*eh-ehy)
    T=target/L
    return ([(k,k,k,k,30*k,n/k,T,n/k-T)]
            +[(L,cbar,L-cbar,L/2,15*L,s/L,T,s/L-T) for s in live])

def bounds(k):
    z=2.5758293035489004; p=k/2000
    return tuple((p+z*z/4000 + sign*z*sqrt(p*(1-p)/2000+z*z/(4000**2)))/(1+z*z/2000)
                 for sign in (-1,1))

def verify():
    rd=lambda f:list(csv.DictReader((HERE/f).read_text().splitlines()))
    pp=rd('population.csv');ss=rd('studies.csv')
    assert len(pp)==48 and len(ss)==96
    groups={(int(row['shared']),Q(row['rho']),int(row['plant'])) for row in pp}
    assert len(groups)==12
    fields='denominator cue_slots control_slots scheduled_coverage seconds risk_diff target departure'.split()
    count=0
    for B,r,D in sorted(groups):
        rr=[v for v in pp if (int(v['shared']),Q(v['rho']),int(v['plant']))==(B,r,D)]
        by={v['rule']:v for v in rr}
        for name,expected in zip(rules,marginal(B,r,D)):
            actual=by[name]
            for f,a in zip(fields,expected):
                assert abs(Q(actual[f])-a)<=Q(1,2*10**12),(actual,f,a)
                count+=1
    print('independently marginalized population cells:',count)
    for row in ss:
        cs=[int(row[x]) for x in ('positive','negative','neutral','abstain')]
        assert sum(cs)==2000
        for tail,k in zip(('positive','negative'),cs[:2]):
            lo,hi=bounds(k)
            assert abs(float(row[tail+'_lo99'])-max(lo,0)) < 1e-12
            assert abs(float(row[tail+'_hi99'])-min(hi,1)) < 1e-12
    for name in rules:
        null=[x for x in ss if x['rule']==name and x['N']=='384' and x['plant']=='0']
        plant=[x for x in ss if x['rule']==name and x['N']=='384' and x['plant']=='1']
        assert len(null)==len(plant)==6
        biggest=max(float(x[t+'_hi99']) for x in null for t in ('negative','positive'))
        least=min(float(x['positive_lo99']) for x in plant)
        print(f'{name}: max null upper99={biggest:.6f}; min plant lower99={least:.6f};',
              'CLEARED HERE' if biggest<=.05 and least>=.80 else 'NOT CLEARED')

if __name__=='__main__': verify()
