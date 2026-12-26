"""Secondary protocol. A successful forecast can free the next risk interval."""
from bisect import bisect_right
from collections import Counter, defaultdict
from windows import PAIR, ensure, inventory, streams


def candidates(g,control):
    a,b=inventory(g,control if control in ("primary","donor","near") else "primary")
    if control not in ("any","overlap"):
        return a,b
    prev=defaultdict(list)
    for r in g:
        if r.end is not None and (control=="any" or r.role==0):
            prev[r.bout,r.clicks].append((r.start,r.end))
    use=[]
    for end,i,x in a:
        if any(t<x.start and u<(x.start if control=="any" else end)
               for t,u in prev[x.bout,x.clicks]):
            use.append((end,i,x))
    return use,b


def local(g,control,screen):
    a,b=candidates(g,control)
    ends=defaultdict(list)
    for r in g:
        if r.role==1 and r.start is not None:
            ends[r.start].append(r.end)
    busy=[]
    for s in b:
        active=max((v for v in ends[s] if v is not None),default=s)
        busy.append(max(active,busy[-1]) if busy else active)
    trials=[]
    for t,i,x in a:
        issue=t+1
        j=bisect_right(b,issue)
        if screen in ("active","quiet") and j and busy[j-1]>=issue:
            continue
        if screen in ("onset_only","quiet") and j and b[j-1]>=x.start:
            continue
        target=b[j] if j<len(b) and b[j]<=issue+10 else None
        trials.append((issue,target,x.start))
    ans=Counter(cues=len(trials),best_fixed=0)
    seen=set()
    free=None
    for s,y,_ in trials:
        if y is None:
            continue
        seen.add(y)
        if free is None or s>=free:
            free=s+10
            ans["best_fixed"]+=1
    ans["distinct"]=len(seen)
    for method in ("fixed","onset","end","end1","restart"):
        free=None
        used=set()
        for s,y,start in trials:
            if free is not None and (start if method=="restart" else s)<free:
                continue
            ans[method+"_issues"]+=1
            if y is not None:
                ensure(y not in used, "Duplicate target")
                used.add(y)
            if method=="fixed" or y is None:
                free=s+10
            elif method=="onset":
                free=y
            else:
                if None in ends[y]:
                    ans[method+"_stops"]+=1
                    break
                free=max(ends[y]) + int(method!="end")
        ans[method]=len(used)
    # A still-active empty window may block an issue with a later target.
    ensure(ans["onset"]<=ans["distinct"],"More starts than distinct targets")
    return ans


def evaluate(records,initial):
    out={}
    for by_bout in (False,True):
        mode="bout" if by_bout else "primary"
        for control in ("primary","donor","near","any","overlap"):
            for screen in ("none","active","onset_only","quiet"):
                count=Counter()
                blocks=defaultdict(Counter)
                for (day,*_),g in streams(records,mode).items():
                    m=local(g,control,screen)
                    blocks["+".join(PAIR) if day in PAIR else day].update(m)
                    count.update(m)
                if not by_bout and screen=="none" and control in initial:
                    m=initial[control]["total"]
                    ensure((m["responding"],m["oracle"])==(count["fixed"],count["best_fixed"]),
                           "Rearming baseline")
                drops={k:max(v[k] for v in blocks.values()) for k in count}
                out["/".join((mode,control,screen))]=dict(
                    total=dict(count),without_largest={k:v-drops[k] for k,v in count.items()},
                    largest_by_method={k:min(d for d,v in blocks.items() if v[k]==drops[k]) for k in count},
                    block_counts={d:dict(v) for d,v in blocks.items()})
    return out
