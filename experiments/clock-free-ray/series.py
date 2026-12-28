"""Delete each series before doing the predeclared one-loss check."""
from pathlib import Path
import runpy
import sys

dp = runpy.run_path(str(Path(__file__).with_name('align.py')))
source = dp['source']


def run(folder):
    for bout,(m,_,_) in enumerate(source['reader'](folder),1):
        series = sorted({r[0][::2] for r in m})
        passing = []
        for key in series:
            sub = [r for r in m if r[0][::2]!=key]
            a,b,d,x,y = source['lists'](sub)
            k,q,path,log = dp['minimum'](a,b,d,10,True,1)
            if path:
                passing.append(key)
            print(bout,key,len(sub),'cost',k if path else '>1','rate',q,flush=True)
        print('passes',len(passing),'of',len(series),'omitted A lines',*(a for a,b in passing))


if __name__=='__main__':
    run(Path(sys.argv[1]))
