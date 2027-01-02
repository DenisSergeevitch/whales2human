"""The planted output, read once more by a few lines of other code.

By the supervisor of the run, written while the page was being written and without table.py.
It reads plant.txt only. It counts, per cell, the comparisons with no honest cut and those
whose honest share is at least 800 of 1,000; classes the 96 thinning pairs by their own
Wilson intervals at z = 3.29; and prints nominal minus honest for eight comparisons in the
headline cell and its twin.

    python3 -I -B experiments/tag-bench-plants/reread.py experiments/tag-bench-plants/plant.txt | diff experiments/tag-bench-plants/reread.txt -
"""
import re, math, sys
def wilson(k,n,z):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h,c+h
cells={}; cur=None
for l in open(sys.argv[1]):
    m=re.match(r"CELL world=(\S+) size=(\d+) gap=(\S+) how=silence share=(\S+) ",l)
    if m: cur=m.groups(); cells[cur]={}; continue
    m=re.match(r"(\w+) null (\d+)/2000 .*?nominal05 (\d+)/1000 .*?honest (\d+)/1000 .*?cut=(\S+)",l)
    if m and cur: cells[cur][m.group(1)]=tuple(int(x) for x in m.groups()[1:4])+(m.group(5),)
    elif cur and l.strip() and not l.startswith("tag-bench"): 
        if "honest" in l and "missing" in l: cells[cur][l.split()[0]]=None
print("cells",len(cells),"comparisons",{len(v) for v in cells.values()})
for k,v in cells.items():
    finds=[c for c,x in v.items() if x and x[2]>=800]
    print(*k,"missing",[c for c,x in v.items() if x is None],"finds",len(finds),"of",len(v),"| min",min((x[2],c) for c,x in v.items() if x),"max",max((x[2],c) for c,x in v.items() if x))
cls={"lower":0,"higher":0,"overlap":0,"missing":0}; by={}
for (w,s,g,sh),v in cells.items():
    if g!="none": continue
    t=cells[(w,s,"240",sh)]
    for c,x in v.items():
        if x is None or t[c] is None:
            k="missing"
        else:
            a=wilson(x[2],1000,3.29); b=wilson(t[c][2],1000,3.29)
            k="lower" if b[1]<a[0] else "higher" if b[0]>a[1] else "overlap"
        cls[k]+=1; by[(s,k)]=by.get((s,k),0)+1
print(cls,by)
for key in (("W0","29","none","0.2"),("W0","7","none","0.2")):
    v=cells[key]; print(key,{c:(v[c][1]-v[c][2]) for c in ("Me","Mp","Mr","Ta","Tn","S2","S20","Rf")})
