"""Endpoint audit. No models and no scoring of silence."""
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation
from collections import defaultdict
from bisect import bisect_left,bisect_right
from tables import files, book, table

DATES=dict(zip('061 078 085 090 091 097 100 103 106 114 115 119 133 134'.split(),
               '20150302 20150319 20150326 20150331 20150401 20150407 20150410 20160412 20140416 20140424 20160424 20140429 20160512 20160513'.split()))
def group(day):return '20150331' if day=='20150401' else day
def us(value):
    try:return round(D(value)*1000000)
    except (ValueError,TypeError,InvalidOperation,OverflowError):return -1

@dataclass(frozen=True)
class Mark:
    i:int
    tag:str
    rec:str
    t:int
    role:int
    a:int
    b:int
    duration:int
    @property
    def third(self):return self.t+self.a+self.b
    @property
    def day(self):return DATES[self.tag[2:5]]
    def opening(self,floor):return floor<=min(self.a,self.b) and max(self.a,self.b)<=1000000
    def similar(self,other):
        return max(abs(self.a-other.a),abs(self.b-other.b))<=2000

def read(rows,dialogues=False):
    found=[]
    for i,r in enumerate(rows,2):
        rec=r.get('REC','')
        tag=rec[:6] if dialogues else r.get('Tag','')
        t=us(r.get('TsTo'))
        if len(tag)!=6 or not tag.startswith('sw') or tag[2:5] not in DATES or t<0:continue
        if dialogues:
            n=us(r.get('Whale'))
            role=int(n==1000000) if n>=1000000 and n%1000000==0 else -1
        else:role={0:0,1000000:1}.get(us(r.get('Focal')),-1)
        n=us(r.get('nClicks'))
        a,b=[us(r.get('ICI'+j)) if n>=3000000 and n%1000000==0 else -1 for j in ('1','2')]
        found.append(Mark(i,tag,rec,t,role,a,b,us(r.get('Duration'))))
    return found

class Index:
    def __init__(self,rows):
        self.rows=rows
        self.by=defaultdict(list)
        for x in sorted(rows,key=lambda x:(x.t,x.i)):self.by[x.tag].append(x)
        self.time={k:[x.t for x in v] for k,v in self.by.items()}
    def near(self,x,t,r):
        z=self.time.get(x.tag,[])
        return self.by[x.tag][bisect_left(z,t-r):bisect_right(z,t+r)]
    def links(self,other,r,shift):
        link={}
        for x in self.rows:
            matches=other.near(x,x.t-shift,r)
            if len(matches)==1 and len(self.near(x,matches[0].t+shift,r))==1:link[x]=matches[0]
        return link
