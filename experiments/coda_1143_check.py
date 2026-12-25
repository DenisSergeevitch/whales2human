"""T-1143 check. Shared selection. Separate correlation, kernel and probe scores."""
from decimal import Decimal
from pathlib import Path
from runpy import run_path
from statistics import mean

import numpy as np
import xlrd

name="main.py" if Path(__file__).name=="check.py" else "coda_1143.py"
main=run_path(str(Path(__file__).with_name(name)))


def search(a):
    scores=[]
    for row in a[:-1]:
        v=row[:96]-row[:96].mean()
        block=row[150:696]
        numerator=np.correlate(block,v,"valid")
        sums=np.cumsum(np.r_[0,block])
        energy=np.cumsum(np.r_[0,block**2])
        denom=np.sqrt((v@v)*np.maximum(0,energy[96:]-energy[:-96]-(sums[96:]-sums[:-96])**2/96))
        scores.append(np.divide(numerator,denom,out=np.zeros_like(denom),where=denom>0))
    pooled=abs(np.mean(scores,axis=0))
    return pooled.max(),150+pooled.argmax()


def fit(a,b,lag):
    def design(v):
        v=v[:96]-v[:96].mean()
        return np.column_stack([np.pad(v,(4,4))[k:k+96] for k in range(9)])
    def kernel(samples):
        matrix=np.vstack([design(v) for v in samples[:-1]])
        target=np.concatenate([v[lag:lag+96]-v[lag:lag+96].mean() for v in samples[:-1]])
        penalty=.1*np.linalg.norm(matrix[:,4])
        w=np.linalg.lstsq(np.vstack([matrix,penalty*np.eye(9)]),np.r_[target,np.zeros(9)],rcond=None)[0]
        scale=np.linalg.lstsq(matrix[:,4:5],target,rcond=None)[0][0]
        return w,scale
    local,scale=kernel(a)
    other,_=kernel(b)
    f=design(a[-1])
    losses=[]
    for j in (lag,lag+72):
        v=a[-1,j:j+96]
        v=v-v.mean()
        losses.extend((np.linalg.norm(v-z)/np.linalg.norm(v))**2 for z in (f@local,scale*f[:,4],f@other))
    return np.array(losses)


def plant(x,ordinal,spec):
    g,reg=spec
    j=np.arange(60)
    h=np.cos(np.pi*j/3)*np.exp(-j/8)
    b=np.cos(.58*np.pi*j)*np.exp(-j/8)
    echo=[]
    for v in (g,np.r_[g[-1],g[:-1]]):
        start=1000+np.rint(np.r_[0,v.cumsum()]).astype(int)
        pulse=np.zeros_like(x)
        pulse[start]=12
        pulse[start+4500]+=5
        trace=x+np.convolve(pulse,h)[:len(x)]
        t=start[-1]+start[-1]-start[-2]
        echo.append((reg,np.searchsorted([30,120],abs(t-23500)),max(abs(trace[t-30:t+31]))>4))
    contrasts=[]
    amplitudes=list(range(2,9))
    for levels in (amplitudes,amplitudes[::-1],[5]*7,np.random.default_rng(ordinal).permutation(amplitudes)):
        idx=[]
        for k,amp in enumerate(levels):
            center=1000+k*4500
            cut=x[center-12:center+13].copy()
            cut[12:]+=amp*h[:13]
            if max(abs(cut))>4:
                idx.append(k)
        contrasts.append(idx[-1]-idx[-2]-idx[1]+idx[0] if len(idx)>=3 else np.nan)
    transition=[]
    for swapped in (False,True):
        z=x[9945:10315].copy()
        z[55:115]+=6*h
        z[105:165]+=9*b
        z[155:215]+=12*b if swapped else 6*h
        z[255:315]+=6*h
        costs=np.stack([abs(np.correlate(z,v/np.linalg.norm(v),"valid")) for v in [h,b]])
        score=costs.max(axis=0)
        labels=costs.argmax(axis=0)
        anypos=[k+score[k:k+111].argmax() for k in (0,100,200)]
        def options():
            for second in range(100,211):
                i=score[:min(111,second-59)].argmax()
                start=max(200,second+60)
                k=start+score[start:].argmax()
                yield score[i]+score[second]+score[k],[i,second,k]
        disjoint=max(options(),key=lambda item:item[0])[1]
        for idx in (anypos,disjoint):
            transition.append(sum(labels[i]!=labels[k] for i,k in zip(idx,idx[1:]))/2)
    return echo,np.array(contrasts),np.array(transition)


def ipi_split(day,source,trains):
    rows = []
    for file,records in trains.items():
        sheet = xlrd.open_workbook(str(source/(file+".xls"))).sheet_by_index(0)
        values = sheet.col_values(3)
        assert values[0] == "IPI [ms]"
        for row,lag,loss in records:
            ms = Decimal(str(values[row-1]))
            assert ms.is_finite() and ms > 0
            low,high = (int(lag)+offset for offset in (-15,15))
            rows.append((file,low <= ms*60 <= high,ms < Decimal("2.5"),loss))
    print("post hoc IPI",day,"below 2.5 ms",sum(r[2] for r in rows),
          "of which near",sum(r[1] and r[2] for r in rows))
    for label,near in (("near",True),("away",False)):
        subset = [(file,loss) for file,hit,_,loss in rows if hit == near]
        files = sorted({file for file,_ in subset})
        def score(i):
            return mean(mean(float(x[i]) for f,x in subset if f == file) for file in files)
        local,scale,other = map(score,range(3))
        print("post hoc IPI",day,label,len(subset),"files",len(files),
              "local scale other gain",*(f"{x:.7f}" for x in (local,scale,other,scale-local)))


if __name__=="__main__":
    main["run"](search,fit,plant,ipi_split)
