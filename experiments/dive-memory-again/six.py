"""After the review: stretches of six dives with and without the whale that enters only there. python six.py DIR"""
import sys
from dive_memory_again import *
raw=load(sys.argv[1]); ten={w for w,v in raw.items() if len(series(*v)["depth"])}
S={w:series(*v,run=6) for w,v in raw.items()}; S={w:v for w,v in S.items() if len(v["depth"])}
print("nine",sorted(ten),"added",set(S)-ten,{w:len(v["depth"]) for w,v in S.items()})
for k in TARGETS:
    for name,W in (("all with six",list(S)),("the nine",[w for w in S if w in ten])):
        print(k,name,len(W),"%.3f against %.3f p %.4f"%score([S[w][k] for w in W],np.random.default_rng(5),4999))
    for w in set(S)-ten: r=ranks(S[w][k],np.random.default_rng(5)); print("  ",w,k,alike(r).round(2))
