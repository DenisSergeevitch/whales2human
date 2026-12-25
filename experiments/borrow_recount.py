"""Recount provisional next-role decisions directly from the two input tables, Python stdlib."""
from pathlib import Path
import math, csv, sys, hashlib
from statistics import median
from itertools import accumulate
from collections import defaultdict, Counter
from types import SimpleNamespace
U = 10**9
MIL = 10**6
def ticks(v):
    return round(float(v)*U)
cutoffs = dict(zip("061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
                   [26830,35600,34260,32485,30655,32175,23390,33470,31620]))
def data(path,birth):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == [
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"][birth]
    blocks=defaultdict(list)
    peaks=defaultdict(list)
    candidates=defaultdict(list)
    views=defaultdict(set)
    with path.open(encoding='utf-8-sig',newline='') as stream:
        for i,x in enumerate(csv.DictReader(stream),2):
            rec=x['Recording' if birth else 'REC']
            tag='S05' if birth else x['Tag'][2:]
            day='birth' if birth else x['Date'][-4:]+'-'+tag[:3]
            views[day].add(tag)
            rid=i if birth else int(x['codaNUM2018'])
            t=ticks(x['TfS' if birth else 'TsTo'])
            who=int(x['SegmentWhale' if birth else 'Whale'])
            m=40 if birth else int(x['nClicks'])
            gaps=[ticks(x['ICI'+str(j)]) for j in range(1,min(41,m))]
            if birth:
                while gaps and gaps[-1]==0:
                    gaps.pop()
            ipi=[] if birth else [float(x['IPI'+str(k)] or 0) for k in range(1,5)]
            ipi=[v for v in ipi if 1<=v<=10]
            ok=(bool(gaps) and min(gaps)>0 and m<=41 and t+sum(gaps)<(cutoffs.get(tag,10**10)-30)*U and
                (birth or (x['Focal'] in {'1.0','0.0'} and (who==1)==(x['Focal']=='1.0'))))
            call=SimpleNamespace(rec=rec,tag=tag,day=day,role=who,t=t,end=t+sum(gaps),g=gaps,uid=rid,
                     kind=x.get('guy_coda_type'),ipi=median(ipi) if len(ipi)>=3 else None,ok=ok)
            blocks[tag,rec].append(call)
            peaks[rec if birth else tag].extend((v,rid,call) for v in accumulate(gaps,initial=t))
            if not birth and x['Focal']=='1.0' and 4<=m<=41:
                candidates[day,m].append(call)
    for block in peaks.values():
        block.sort(key=lambda t: t[:2])
        for (u,r,a),(v,s,b) in zip(block,block[1:]):
            if r!=s and v-u<=2*MIL:
                a.ok=b.ok=False
    for block in candidates.values():
        for j,a in enumerate(block):
            for b in block[:j]:
                if a.tag!=b.tag and all(abs(x-y)<=2*MIL for x,y in zip(a.g,b.g)):
                    a.ok=b.ok=False
    for (tag,rec),block in blocks.items():
        block.sort(key=lambda z: (z.t,z.uid))
        for a in block:
            a.first = tag == min(views[a.day])
            if a.ok and len(a.g)>=4:
                a.logfrac=[math.log(v/sum(a.g[:4])) for v in a.g[:4]]
    return blocks
def pulses(trials):
    groups=defaultdict(list)
    for a in trials:
        if a.ipi is None:
            return False
        groups[a.role].append(a.ipi)
    if any(max(z)-min(z)>.150000001 for z in groups.values()):
        return False
    centers=sorted(median(v) for v in groups.values())
    return len(centers)==3 and min(y-x for x,y in zip(centers,centers[1:]))>.300000001
def run(blocks,kind,delay,require_latest=True):
    def ok(a):
        if not a.ok or len(a.g)<4: return False
        if kind=='prefix': return True
        return len(a.g)==4 and (kind=='five' or kind==a.kind)
    for (tag,rec),block in blocks.items():
        hist=defaultdict(list)
        for i,a in enumerate(block):
            if not ok(a): continue
            earlier=block[:i]
            latest={w.role:w for w in earlier if w.role!=a.role and a.t-30*U<=w.t<a.t}
            pool=[h for h in earlier if h.end<=a.t-delay*U and ok(h)]
            if len(latest)<2 or any(w.end>=a.t for w in earlier): continue
            if i+1<len(block) and block[i+1].t==a.t: continue
            r,o=sorted(latest.values(),key=lambda z:-z.t)[:2]
            if r.t==o.t or (require_latest and not (r.ok and o.ok)): continue
            names=[a.role,r.role,o.role]
            lib=[[q for q in pool if q.role==w] for w in names]
            if min(map(len,lib))<3:continue
            profiles=[[sum(c)/len(c) for c in zip(*(q.logfrac for q in z))] for z in lib]
            X=a.logfrac
            d=[math.dist(X,e) for e in profiles]
            if d[1]==d[2]:continue
            b,c=(1,2) if d[1]<d[2] else (2,1)
            copy=d[b]<d[0] and d[b]<math.dist(profiles[0],profiles[b]) and d[c]>math.dist(profiles[0],profiles[c])
            z=block[i+1] if i+1<len(block) else None
            if z is None or z.t>a.end+6400*MIL: answer='missing'
            elif z.t<=a.end+400*MIL: answer='early'
            elif i+2<len(block) and block[i+2].t-z.t<=2*MIL: answer='both'
            elif not z.ok: answer='bad'
            elif z.role==a.role: answer='repeat'
            elif z.role==r.role: answer='recent'
            elif z.role==o.role: answer='older'
            else: answer='other'
            yield dict(tag=tag,day=a.day,first=int(a.first),rec=rec,mode=kind,delay=delay,
                uid=a.uid,source=a.role,latest=r.role,older=o.role,pick=names[b],disagree=int(b==2),
                nearest=int(d[b]<d[0]),copy=int(copy),outcome=answer,nxt=z.uid if z else '',
                pulse=int(z is not None and pulses(sum(lib,[])+[a,r,o,z])),times=','.join(str(len(v)) for v in lib))
if __name__=='__main__':
    s,h,out=map(Path,sys.argv[1:])
    allrows=[]
    for path,birth in [(s,False),(h,True)]:
        src=data(path,birth)
        for kind in (['five','prefix'] if birth else ['5R1','1+1+3','five','prefix']):
            for delay in (0,30):
                rows=list(run(src,kind,delay))
                allrows.extend(rows)
                for f in ([1] if birth else [1,0]):
                    sub=[r for r in rows if r['first']==f]
                    copies=[r for r in sub if r['copy']]
                    dis=[r for r in copies if r['disagree']]
                    print('S05' if birth else 'S19A',kind,delay,'main' if f else 'extra',
                          'eligible',len(sub),'copies',len(copies),'dis',len(dis),dict(Counter(r['outcome'] for r in dis)),
                          [(r['uid'],r['outcome'],r['pulse']) for r in dis if r['outcome'] in ('older','recent')][:30])
    # Verify decisions against the main ledger without using it for estimates.
    local=[r for r in allrows if r["tag"]!="S05"]
    keys={(r["mode"].replace("prefix","open"),str(r["delay"]),str(r["uid"])):r for r in local}
    with (out/"screens.csv").open() as stream:
        obs={(r["mode"],r["buffer"],r["uid"]):r for r in csv.DictReader(stream)
             if r["sample"] in ("tags","extra") and r["disagree"]!=""}
    assert keys.keys()==obs.keys()
    for k,t in keys.items():
        a=obs[k]
        assert [int(a[field]) for field in ("role","recent","older","neighbor","disagree","copy")]==[
                t[field] for field in ("source","latest","older","pick","disagree","copy")]
        assert a["profiles"]==t["times"].replace(",","/")
        assert a["next_uid"]==str(t["nxt"] or "")
        if a["status"]=="candidate next":
            assert t["outcome"]==("recent" if int(a["recency_hit"]) else "older")
        if t["copy"] and t["disagree"] and t["outcome"] in ("older","recent"):
            assert a["status"]=="candidate next"
            assert (a["pulse_check"]=="distinct")==t["pulse"]
    print("verified local profile decisions",len(obs))
