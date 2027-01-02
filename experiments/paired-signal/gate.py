"""Audit clocks, event labels and metadata without a forecast or score."""
from pathlib import Path
import numpy as np
from collections import Counter
import hashlib,gzip,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import source as src

S160="aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"


def tables():
    m,c=src.read()
    import table
    raw=(src.DATA/"Supplementary_data.Rdata").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==S160
    d=table.frame(gzip.decompress(raw),48,("ind","datetime","depth_first","TS","NS","UPAS_2h","SEL_max_incr"))
    return m,c,d


def clocks(m,c,d):
    for a,b in src.PAIRS:
        for i,j in [(a,b),(b,a)]:
            k=c["ind"]==i
            t=c["GMTtime"][k]
            z=c["label"][k]
            dt=c["duration"][k]
            dates=m["datetime"][m["Deploy"]==i]
            if i.startswith("sw19_"):
                p=d["datetime"][d["ind"]==i]
                shared=len(set(np.rint(p*1000))&set(np.rint(dates*1000)))
                print(i,"shared UTC ms keys",shared,len(dates),len(p))
                if not len(dates): dates=p
            other=m["datetime"][m["Deploy"]==j]
            if not len(other): other=d["datetime"][d["ind"]==j]
            low=max(min(dates),min(other))
            high=min(max(dates),max(other))
            cod=(z=="CODA")&(t>=low)&(t<high)
            up=(z=="BUZZ")
            print(i,"common min",round((high-low)/60,2),"coda records",sum(cod),
                  Counter(c["label_orig"][k][cod]),"buzzes",sum(up),
                  "bad duration",sum(up&~(np.isfinite(dt)&(dt>0))),
                  "relative start",round(min(t)-min(dates),2),"clock jumps",sum(abs(np.diff(dates)-60)>0.001))


if __name__=="__main__":
    clocks(*tables())
