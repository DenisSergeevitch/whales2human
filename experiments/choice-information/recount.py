"""Second inventory. xlrd, decimal clocks, interval dynamic programming."""
from collections import Counter,defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import xlrd


def decimal(x):
    try:
        v=Decimal(x)
    except (InvalidOperation, TypeError, ValueError):
        return None
    return v if v.is_finite() else None


def read(root):
    all_rows=[]
    raw=root/"S19A/dswp-2014-2016-retagged-maor-2025.csv"
    assert hashlib.sha256(raw.read_bytes()).hexdigest()=="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    with raw.open(encoding='utf-8-sig',newline='')as fh:
        src=list(csv.DictReader(fh))
    days=[datetime.strptime(r['Date'][-4:]+r['Tag'][2:5],'%Y%j').date().isoformat() for r in src]
    counts=Counter((t,r['Tag'])for t,r in zip(days,src) if r['Tag']not in {'sw106a','sw133b'})
    first={}
    for key in sorted(counts,key=lambda k:(-counts[k],k)):
        first.setdefault(key[0],key[1])
    for i,(date,r) in enumerate(zip(days,src)):
        t=decimal(r["TsTo"])
        v=decimal(r["Duration"])
        k=int(r["nClicks"])
        indices=[decimal(r["ICI"+str(j)]) for j in range(1,k)] if 1<k<42 else []
        estimated=t+sum(indices) if t is not None and indices and all(b and b>0 for b in indices) else None
        end=t+v if t is not None and v and v>0 else None
        f=decimal(r["Focal"])
        all_rows.append((date,r["Tag"],r["REC"],r['Bout'],i,f,t,end,estimated,k,first.get(date)==r['Tag']))
    files=sorted((root/"S04").glob("sw*.xls"))
    assert len(files)==30
    for file in files:
        sheet=xlrd.open_workbook(str(file)).sheet_by_index(0)
        clock=[]
        for i in range(1,sheet.nrows):
            vals=sheet.row_values(i)
            times=sorted(Decimal(v) for v in vals[4:] if type(v) in (int,float) and decimal(v) is not None)
            t=times[0] if times else None
            end=times[-1] if t is not None and times[-1]>t else None
            clock.append((i,vals[1],t,end,end,len(times)))
        use=all(z[1] in (0,1)for z in clock) and file.stem not in {
            'sw140b_Coda_19','sw140b_Coda_21','sw140b_Coda_26'}
        date=datetime.strptime("2018"+file.stem[2:5],"%Y%j").date().isoformat()
        for v in clock:
            all_rows.append((date,file.stem,file.stem,"",*v,use))
    return all_rows


def packing(ends):
    # Max score on the first i intervals. An optimal set either skips
    # the rightmost one or uses it with an optimal compatible prefix.
    dp=[0]
    j=0
    for i,t in enumerate(ends):
        while j<i and ends[j]+10<=t:
            j+=1
        dp.append(max(dp[i],1+dp[j]))
    return dp[-1]


def count_stream(rows,mode):
    loose=mode in ('wide','pooled','unlabelled')
    b=sorted(z[6] for z in rows if z[6] is not None and
             (mode=='unlabelled' or z[5]==1 or (loose and z[5] not in (0,1))))
    by_time=[]
    for z in rows:
        if z[5]!=0 and mode!='unlabelled' and (not loose or z[5]==1):
            continue
        t=z[8 if mode in ('gaps','bout') else 7]
        if t is None or (not loose and z[9]<3):
            continue
        by_time.append((t,z[4],z[6],z[9],z[3]))
    ends=[]
    for t,i,start,k,bout in sorted(by_time):
        if mode in ('donor','near') and not any(v<start and kk==k and g==bout and
            (mode=='donor' or v>=start-60) for v,_,_,kk,g in by_time):
            continue
        ends.append(t)
    both=[e for e in ends if any(e+1<u<=e+11 for u in b)]
    earliest=[]
    for e in ends:
        if not earliest or e-earliest[-1]>=10:
            earliest.append(e)
    return [len(rows),len(ends),len(b),packing(ends),sum(t in both for t in earliest),packing(both),len(both)]


def verify(root, inventory):
    with localcontext() as ctx:
        ctx.prec=120
        marks=read(root)
        total=0
        for mode,report in inventory.items():
            groups=defaultdict(list)
            for z in marks:
                if not z[-1] and mode not in ('wide','pooled','unlabelled'):
                    continue
                key=z[:2] if mode in ('pooled','unlabelled') else z[:4] if mode=='bout' else z[:3]
                groups[key].append(z)
            daily=defaultdict(lambda:[0]*7)
            for key,rows in groups.items():
                daily[key[0]]=[x+y for x,y in zip(daily[key[0]],count_stream(rows,mode))]
            assert daily.keys()==report['days'].keys()
            names='rows cues onsets windows responding oracle eligible_with_onset'.split()
            for day,values in daily.items():
                for col,v in zip(names,values):
                    assert report['days'][day][col]==v, (mode,day,col,v,report['days'][day][col])
                    total+=1
            blocks=defaultdict(Counter)
            for day,vals in daily.items():
                group="2015-03-31+2015-04-01" if day in ('2015-03-31','2015-04-01') else day
                blocks[group].update(dict(zip(names,vals)))
            largest=max(sorted(blocks),key=lambda d:blocks[d]["oracle"])
            assert largest==report["largest"]
            for name in names:
                value=sum(block[name] for block in blocks.values())
                assert value==report["total"][name]
                assert value-blocks[largest][name]==report["without_largest"][name]
        return {"rows":len(marks),"comparisons":total,"modes":len(inventory),"xls_reader":"xlrd "+xlrd.__version__}
