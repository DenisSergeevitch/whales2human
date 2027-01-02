"""Check ordered deletions without optimizing the cover recursively."""
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import panel,CASES,directed,profile
from screen import strips


def exhaustive(n,edges):
    if not edges:
        return 0
    for k in range(1,n+1):
        for erased in combinations(range(n),k):
            if all(i in erased or j in erased for i,j in edges):
                return k


def main():
    rows,skip=panel(*sys.argv[1:],quiet=True)
    cells=0
    for name in ('main','fast','peaks','loose','paths','joint'):
        for block in rows.values():
            edges=list(directed(block,CASES[name]))
            assert profile(edges)[1]==exhaustive(len(block),edges)
            cells+=1
    print("OK ordered-link deletion cells",cells)
    case=CASES["main"]
    for keep in [rows,{k:b for k,b in rows.items() if k[0] not in skip}]:
        pairs=sum(len(a)*(len(a)-1)//2 for a in keep.values())
        edges=[list(strips(block,case)) for block in keep.values()]
        print("links, blocks, groups, pairs, active strips and constrained blocks at zero and five metres",
              sum(map(len,keep.values())),len(keep),len({g for g,k in keep}),pairs,
              sum(map(len,edges)),sum(bool(e) for e in edges),
              sum(x.until>5*case.allowance() for e in edges for x in e),
              sum(any(x.until>5*case.allowance() for x in e) for e in edges))


if __name__=='__main__':
    main()
