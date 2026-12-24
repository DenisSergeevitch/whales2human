"""T-1163. Forecast five-second roll excursion after calf-tag buzz marks."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pymupdf
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buzz_arrival import SHA, align, blue, seconds

TAG = 'sw16_115aprh10.mat'
# #300 Fig. 1c path, Fig. 3m-p labelled ticks, span in seconds.
PANELS = [(400,121.878,184.998,100), (381,220.880,289.841,1000),
          (366,319.884,405.253,2000), (389,418.886,503.256,600)]


def load(root):
    for name in (TAG,'calves.pdf'):
        if sha256((root/name).read_bytes()).hexdigest()!=SHA[name]:
            raise ValueError(name)
    m = loadmat(root/TAG, squeeze_me=True, variable_names=['fs','p','pitch','roll'])
    assert m['fs']==10
    with pymupdf.open(root/'calves.pdf') as pdf:
        fig,zoom = (pdf[k].get_drawings() for k in (3,5))
    offset,stop = align(fig[332],200.497,800/48.415,(10,m['p']))
    print('profile',offset,stop)
    dives = []
    for path,x0,x1,span in PANELS:
        start = offset+seconds(fig[path]['rect'].x0)

        def dots(top, colored):
            out = []
            for q in zoom:
                r,c = q['rect'],q['fill']
                x,y = (r.x0+r.x1)/2,(r.y0+r.y1)/2
                if top<y<top+57 and x0-.1<x<x0+87 and c and r.width<3:
                    if blue(c) or (not colored and c in [(0,0,0),(1,0,0)]):
                        out.append(start+(x-x0)*span/(x1-x0))
            return np.sort(out)
        full,level,angle = dots(590,False),dots(590,True),dots(529,True)
        marks = []
        for cluster in np.split(level,np.flatnonzero(np.diff(level)>2)+1):
            if len(cluster):
                assert np.any((angle>=cluster[0]-2)&(angle<=cluster[-1]+2))
                marks.append(cluster[0])
        print('dive',len(dives)+1,len(full),len(level),len(angle),np.round(marks,3))
        dives.append((full[0],full[-1],marks))
    assert sum(len(d[2]) for d in dives)==6
    return np.column_stack((m['p'],np.degrees(m['pitch']),np.degrees(m['roll']))),dives


def excursion(x,i):
    return max(abs((x[i:i+51,2]-x[i,2]+180)%360-180))


def history(x,i):
    if i>=120 and i<len(x) and np.isfinite(x[i-120:i+1]).all():
        return np.array([x[i,0],(x[i,0]-x[i-50,0])/5,x[i,1],excursion(x,i-50)])


def score(x,i):
    h = history(x,i)
    if h is None or i+50>=len(x) or not np.isfinite(x[i:i+51]).all():
        return
    y = excursion(x,i)
    return np.array([abs(y-h[-1]),abs(y-min(180,h[-1]+5))])


def run(x,dives,shift):
    paired,all_marks = {},[]
    for d,(lo,hi,marks) in enumerate(dives,1):
        used,prior,errors = [],[],[]
        for t in marks:
            i = int((t+2+shift)*10)
            if prior and t-prior[-1]<10:
                print('overlap',d,i)
                continue
            past = prior.copy()
            prior.append(t)
            h = history(x,i)
            if h is None or h[0]<20:
                print('history/depth',d,i)
                continue
            assert np.array_equal(h,history(x[:i+1],i))
            options = []
            for lag in range(15,61):
                j = i-10*lag
                if j-120<(lo+shift)*10 or j+50>(hi+shift)*10:
                    continue
                if any(abs(j-k)<100 for k in used) or any(abs(j/10-u-shift)<10 for u in past):
                    continue
                control = history(x,j)
                if control is None or control[0]<20 or score(x,j) is None:
                    continue
                dist = sum(abs(h-control)/[50,1,20,10])
                options.append((dist,lag,j))
            loss = score(x,i)
            if loss is None:
                print('lost follow-up',d,i)
                continue
            all_marks.append(loss)
            if not shift:
                print('all',i,'s from zoom start,depth,history,target',
                      *np.round([i/10-lo,h[0],h[-1],excursion(x,i)],3))
            if not options:
                print('no decoy',d,i)
                continue
            dist,lag,j = min(options)
            used.append(j)
            errors.append(np.r_[loss,score(x,j)])
            print('indices',shift,i,j,'benefit',loss[0]>loss[1])
            if not shift:
                print('case',d,i,j,round(dist,3),'pre,history,target,decoy history,target,max pitch',
                      *np.round([excursion(x,i-71),h[-1],excursion(x,i),excursion(x,j-50),
                                 excursion(x,j),max(abs(x[i-50:i+51,1]))],4))
        if errors:
            paired[d] = np.mean(errors,axis=0)
            if not shift:
                print('dive loss',d,len(errors),paired[d])
    print('shift',shift,'all pooled',len(all_marks),np.mean(all_marks,axis=0))
    print('equal dives',list(paired),np.mean(list(paired.values()),axis=0))
    if not shift:
        for k in paired:
            print('omit',k,np.mean([v for d,v in paired.items() if d!=k],axis=0))


if __name__=='__main__':
    x,dives = load(Path(sys.argv[1]))
    for delta in (0,-2,2,-5,5):
        run(x,dives,delta)
