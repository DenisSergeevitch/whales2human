"""Descriptive deletion check for the corrected design. No verification outcomes."""
from functools import cache
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit
import refine

if __name__ == '__main__':
    dates=audit.load(Path(sys.argv[1]))
    refine.options=cache(refine.options)
    print("omitted starts cap r combined_draws")
    for tag in dates:
        blocks=[w for d,group in dates.items() if d!=tag for w in group]
        n=sum(map(len,blocks))
        m=n//20
        winners,last=refine.fit(blocks,[m],('combined',))
        if not winners:
            print(tag,n,m,"abstain")
            continue
        result=winners['combined',m]
        refine.validate(blocks,m,result)
        print(tag,n,m,float(result[1]),audit.cost(result[0]),flush=True)
