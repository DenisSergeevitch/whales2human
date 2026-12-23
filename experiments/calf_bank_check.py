"""T-1163. Independent clock and score calculation from figure and tag."""
from hashlib import sha256
from math import acos, atan2, cos, degrees, sin
from pathlib import Path
from statistics import mean
import sys

import numpy as np
import pymupdf
from scipy.io import loadmat

root = Path(sys.argv[1])
pdf = root/'calves.pdf'
mat = root/'sw16_115aprh10.mat'
assert sha256(pdf.read_bytes()).hexdigest()=='01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf'
assert sha256(mat.read_bytes()).hexdigest()=='e4defb825a88139d08d59353bf1c89cfd71f46edb02bfdf8225e3b7d9767514d'
m = loadmat(mat,squeeze_me=True,variable_names=['fs','p','roll','pitch'])
assert m['fs']==10
p,r,q = m['p'],m['roll'],m['pitch']
with pymupdf.open(pdf) as doc:
    fig = doc[3].get_drawings()
    dots = doc[5].get_drawings()
# Fixed #300 alignment, checked by the primary run. Find successive
# blue level dots from box centres, without using the scorer's clusters.
events = []
for d,(k,x0,scale) in enumerate([(400,121.878,100/63.120),(381,220.880,1000/68.961),
                                (366,319.884,2000/85.369),(389,418.886,600/84.370)],1):
    origin = 10+(fig[k]['rect'].x0-217.894)*21600/305.8
    levels,angles = [],[]
    for dot in dots:
        box = dot['rect']
        if not dot['fill'] or dot['fill'][2]<.9 or not 1.73<box.width<1.76:
            continue
        x,y = (box.x0+box.x1)/2,(box.y0+box.y1)/2
        if x0-.1<x<x0+87:
            t = origin+(x-x0)*scale
            if 590<y<647:
                levels.append(t)
            if 529<y<586:
                angles.append(t)
    prev = -1
    for t in sorted(levels):
        if t-prev>2:
            events.append((d,int(10*(t+2))))
            print('onset',d,round(t,3),'blue angles in first 2 s',sum(t<=a<=t+2 for a in angles))
        prev = t
assert events==[(1,28246),(3,92300),(3,94132),(4,154886),(4,155656),(4,158224)]


def roll(i):
    return max(degrees(abs(atan2(sin(a-r[i]),cos(a-r[i])))) for a in r[i:i+51])


def tilt(i):
    # Dot product of vertical unit vectors under yaw-pitch-roll.
    dots = [sin(q[i])*sin(q[k])+cos(q[i])*cos(q[k])*cos(r[i]-r[k])
            for k in range(i,i+51)]
    return degrees(acos(max(-1,min(1,min(dots)))))


def losses(i):
    before,after = roll(i-50),roll(i)
    return abs(before-after),abs(min(180,before+5)-after)


def distance(i,j):
    return (abs(p[i]-p[j])/50+abs(p[i]-p[i-50]-p[j]+p[j-50])/5
            +degrees(abs(q[i]-q[j]))/20+abs(roll(i-50)-roll(j-50))/10)


results = []
for (d,i),expected in zip(events[1:],[92040,93962,154736,155196,158044],strict=True):
    options = [j for j in range(i-150,i-601,-10) if p[j]>=20
               and all(abs(j-u[1])>=100 for u in results)
               and all(abs(j-(a-20))>=100 for b,a in events if b==d and a<i)]
    j = min(options,key=lambda j:distance(i,j))
    assert j==expected
    steep = max(abs(np.degrees(q[i-50:i+51])))>=70
    print(i,j,'roll,tilt',round(roll(i),3),round(tilt(i),3),'steep',steep)
    results.append((d,j,steep,*losses(i),*losses(j)))
for drop in (False,True):
    selected = [v for v in results if not (drop and v[2])]
    print('omit steep',drop,len(selected),
          [mean(mean(v[k] for v in selected if v[0]==d) for d in (3,4)) for k in range(3,7)])

# The absolute loss is convex until the first forecast hits the cap.
slopes = []
limits = []
for d in (3,4):
    signs = []
    for dive,i in events:
        if d==dive:
            prediction = roll(i-50)
            signs.append(1 if prediction>=roll(i) else -1)
            limits.append(180-prediction)
    slopes.append(mean(signs))
print('dive slopes, mean, first cap',slopes,mean(slopes),min(limits))
