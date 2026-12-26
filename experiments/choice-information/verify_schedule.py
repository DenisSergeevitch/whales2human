"""Second route for the horizon and renewal experiments, using recount.read."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal,localcontext


def group(rows,kind):
    ans=defaultdict(list)
    for r in rows:
        if kind not in ("wide","pooled","unlabelled") and not r[-1]:
            continue
        depth=4 if kind=="bout" else 2 if kind in ("pooled","unlabelled") else 3
        ans[r[:depth]].append(r)
    return ans


def independent_inputs(g,kind,control):
    loose=kind in ("wide","pooled","unlabelled")
    triggers=[]
    response=defaultdict(list)
    for row in g:
        t=row[6]
        if t is None:continue
        other=kind=="unlabelled" or (loose and row[5] not in (0,1))
        if row[5]==1 or other:
            # A tied onset supplies one target. Each row can still block end release.
            response[t].append(row[7])
        end=row[8 if kind in ("gaps","bout") else 7]
        if (other or row[5]==0) and (loose or row[9]>=3) and end is not None:
            triggers.append((t,end,row[9],row[3],row[4]))
    schedule=[]
    for t,e,count,bout,i in triggers:
        if control not in ("primary","none"):
            def past(z):
                return (z[3]==bout and z[9]==count and z[6] is not None and z[6]<t
                        and (control=="any" or z[5]==0)
                        and z[7] is not None and z[7]<(e if control=="overlap" else t)
                        and (control!="near" or z[7]>=t-60))
            if not any(past(z) for z in g):
                continue
        schedule.append((e+1,i,t))
    return sorted(schedule),response


def distinct_pairs(schedule,targets):
    # Work from each target and find all candidate triggers since the previous target.
    out=[]
    i=0
    for b in sorted(targets):
        while i<len(schedule) and schedule[i][0]<b:
            s=schedule[i][0]
            out.append((s,b-s))
            i+=1
    return out


def max_reverse(lists,L):
    n=0
    for r in lists:
        earliest=None
        for t,d in reversed(r):
            if d<=L and (earliest is None or t+L<=earliest):
                n+=1
                earliest=t
    return n


def verification_horizons(rows,table):
    total=0
    for k,r in table.items():
        groups=group(rows,k)
        data=[]
        for g in groups.values():
            schedule,response=independent_inputs(g,k,k if k in ('donor','near') else 'none')
            data.append(distinct_pairs(schedule,response))
        # Decimal ticks on a common integer clock.
        ndigits=max(-e.as_tuple().exponent for g in data for item in g for e in item)
        unit=10**ndigits
        data=[[(int(t*unit),int(d*unit))for t,d in g]for g in data]
        grid=sorted({d for group0 in data for t,d in group0})
        assert len(grid)==r["checked"]
        scores=[max_reverse(data,length)for length in grid]
        assert max(scores)==r["max_packed"]
        assert float(Decimal(grid[scores.index(max(scores))])/unit)==r['first_argmax_s']
        for h,record in r["fixed"].items():
            L=int(h)*unit
            assert max_reverse(data,L)==record["packed"]
            assert sum(len({t+d for t,d in g if d<=L}) for g in data)==record["distinct"]
        assert sum(len({t+d for t,d in g}) for g in data)==r["any_horizon_distinct"]
        total+=len(grid)
    return total


def second_arm(events,responses,screen):
    b=sorted(responses)
    known_through={t:max((e for e in ends if e is not None),default=t)
                   for t,ends in responses.items()}
    options=[]
    for s,i,start in events:
        j=bisect_right(b,s)
        if screen in ("active","quiet") and any(known_through[v]>=s for v in b[:j]):
            continue
        if screen in ("onset_only","quiet") and any(v>=start for v in b[:j]):
            continue
        nxt=b[j] if j<len(b) and b[j]<=s+10 else None
        options.append((s,start,nxt))
    count=Counter(cues=len(options),distinct=len({z for _,_,z in options if z is not None}))
    last=None
    for s,_,z in reversed(options):
        if z is not None and (last is None or s+10<=last):
            count['best_fixed']+=1
            last=s
    for policy in ("fixed","onset","end","end1","restart"):
        j=0
        timestamps=[t for t,_,_ in options]
        while j<len(options):
            s,start,nxt=options[j]
            count[policy+"_issues"]+=1
            if nxt is not None:
                count[policy]+=1
            if nxt is None or policy=='fixed':
                release=s+10
            elif policy=='onset':
                release=nxt
            else:
                if any(e is None for e in responses[nxt]):
                    count[policy+"_stops"]+=1
                    break
                release=known_through[nxt]+int(policy!="end")
            j=bisect_left(timestamps,release,lo=j+1)
            if policy=="restart":
                while j<len(options) and options[j][1]<release:
                    j+=1
    return count


def verification_rearm(rows,table):
    total=0
    for key,rep in table.items():
        k,c,screen=key.split('/')
        byday=defaultdict(Counter)
        for keys,g in group(rows,k).items():
            events,resp=independent_inputs(g,"primary",c)
            d=keys[0]
            aggregate="2015-03-31+2015-04-01" if d in {"2015-03-31","2015-04-01"} else d
            byday[aggregate].update(second_arm(events,resp,screen))
        assert set(byday)==set(rep['block_counts'])
        for d,found in byday.items():
            assert found==Counter(rep['block_counts'][d]),(key,d,found,rep['block_counts'][d])
            total+=1
        for name,q in rep["total"].items():
            largest=max(sorted(byday),key=lambda d:byday[d][name])
            assert largest==rep["largest_by_method"][name],(key,name,largest)
            assert sum(v[name] for v in byday.values())==q
            assert q-byday[largest][name]==rep['without_largest'][name]
    return total


def check(root,horizons,armed):
    from recount import read
    with localcontext() as ctx:
        ctx.prec=120
        rows=read(root)
        return {"horizon_breakpoints":verification_horizons(rows,horizons),
                "renewal_blocks":verification_rearm(rows,armed)}
