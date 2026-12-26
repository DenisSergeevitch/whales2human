"""recount.py FOLDER: second count of the vote of plan.md, no shared code, no NumPy. Within each evening the eight pieces are dealt out anew to the three times"""
import csv,sys,random,pathlib
random.seed(8); shallow={'dep01_s6','dep02_s6','dep03_s6','dep04_s6','dep01_s3','dep02_s3','dep02_s9_2'}; deep={'dep03_s3','dep04_s3','dep01_s1','dep02_s1','dep03_s1','dep03_s9','dep04_s9'}
def share(E):
    t=[0.,0.,0.]
    for dusk,early,late in E: t[0]+=sum(dusk)/len(dusk); t[1]+=sum(early)/len(early); t[2]+=sum(late)/len(late)
    return [x/len(E) for x in t]
def drop(E): d,a,b=share(E); return 2*d/(a+b)-1
for name,group in (('shallow',shallow),('deep',deep)):
    E=[]
    for p in sorted(pathlib.Path(sys.argv[1]).glob('*.csv')):
        if p.stem not in group: continue
        rows=list(csv.reader(p.open())); h=rows[0]; io,idt,ic=h.index('offset_h'),h.index('date'),h.index('sperm'); by={}
        for r in rows[1:]:
            o=float(r[io]); by.setdefault(r[idt],[[],[],[]])[1 if o<-.9 else 2 if o>1.4 else 0].append(int(float(r[ic])>2.5))
        E+=[e for e in by.values() if e[0] and e[1] and e[2]]
    if not E: continue
    o=drop(E); n=1000; low=0
    for _ in range(n):
        F=[]
        for d,a,b in E:
            x=d+a+b; random.shuffle(x); F.append((x[:len(d)],x[len(d):len(d)+len(a)],x[len(d)+len(a):]))
        low+=drop(F)<=o
    print('%-8s %d evenings, shares before %.3f, after sunset %.3f, later %.3f: %+.1f%%, one-sided p %.4f'%(name,len(E),share(E)[1],share(E)[0],share(E)[2],100*o,(1+low)/(n+1)))
