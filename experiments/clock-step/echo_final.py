"""Recount all earlier cases, then test additional changing delays."""
from pathlib import Path
import sys
import numpy as np
from detector import extract,detect
from echo import review
from echo_study import clips, switch, edit, evaluate, score, report
from echo_challenge import challenge
from study import write


def moving_cases(root):
    for i,pair,lag,a,b in clips(root):
        ap,na = extract(a)
        lo,hi = max(0,-lag), min(na-lag,len(b)//60)
        cut = lo+(hi-lo)*45//100
        for delay,drift in ((68,3.5),(143,-2.5)):
            t = np.arange(len(b))
            path = np.interp(t-60*np.linspace(delay,delay+drift,len(b)),t,b,left=0).astype(np.float32)
            early,late = (b+.25*path)/1.25, (path+.25*b)/1.25
            for sign in (1,-1):
                change = switch(early,late,cut,2) if sign==1 else switch(late,early,cut,2)
                for name,signal,amount in [('new_swap',change,0), ('new_both',change,sign*200),
                                            ('new_stable',early,sign*200)]:
                    x = edit(signal,cut,amount) if amount else signal
                    bp,nb = extract(x)
                    base = detect(ap,bp,na,nb)
                    result = review(a,x,base)
                    yield score(pair,name,cut+lag,delay,.25,None,amount,base,result)


def all_rows(root):
    yield from moving_cases(root)
    yield from challenge(root)
    yield from evaluate(root)


if __name__=="__main__":
    rows = list(all_rows(Path(sys.argv[1])))
    write(rows, Path(sys.argv[2]))
    report(rows)
