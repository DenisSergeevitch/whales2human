"""Second check of the continuum of clocks. Performed by: @weals-theater with OpenAI Codex."""
from fractions import Fraction as F
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import inputs
import windows
import segments

# Offsets in half microseconds. Integer points represent exact boundaries
# and interiors. Every physical state change occurs at an even integer.
W = 10000000
D = 200000


def cell(x,tick):
    # Preimage of an even-tie rounded sample index for x + displacement.
    center = D*tick-x
    radius = D//2-tick%2
    return center-radius,center+radius


def slices(q):
    a,b = 2*q.call.start,2*q.call.end
    c,y = q.caller,q.listener
    a0,a1 = a-132000000,b+132000000
    if a0<max(0,2*c.on) or a1>=2*c.off or a1>(len(c.depth)-1)*D:
        return []
    i,j = round(F(a,D)),round(F(b,D))
    if c.missing[j+661]>c.missing[i-660] or c.depth[j]<5000:
        return []
    a += 2*q.clock
    b += 2*q.clock
    left = max(-W,2*y.on-a+132000000,-a+132000000)
    right = min(W,2*y.off-b-132000001,(len(y.depth)-1)*D-b-132000000)
    valid = []
    for k in range((a-W)//D-1,(a+W)//D+2):
        x1,x2 = cell(a,k)
        if max(x1,left)>min(x2,right):
            continue
        for m in range((b+x1)//D-1,(b+x2)//D+2):
            z1,z2 = cell(b,m)
            x,z = max(x1,z1,left),min(x2,z2,right)
            if x>z or y.missing[m+661]>y.missing[k-660]:
                continue
            if y.depth[m]<5000 or abs(int(y.depth[m])-int(c.depth[j]))<10000:
                continue
            pieces = [(x,z)]
            for start in q.duplicates:
                p,r = 2*start-a-4000000,2*start-a+4000000
                pieces = [(h,t) for l,u in pieces for h,t in
                          ((l,min(u,p-1)),(max(r+1,l),u)) if h<=t]
            for l,u in pieces:
                valid.append((l,u,k,m) if q.direction==1 else (-u,-l,k,m))
    return sorted(valid)


def verify(q):
    segments = list(q.changes(positions=True))+[(W+1,None)]
    actual = []
    for (x,w),(next_x,_) in zip(segments,segments[1:]):
        if w is not None:
            i,j = [round(F(t,D)) for t in q.times(x)]
            actual.append((x,next_x-1,i,j))
    expect = slices(q)
    assert actual==expect
    return len(expect)


def optimal(weights,mask):
    # Is identity a minimum? A negative cycle is an improving reassignment.
    delta = weights-np.diag(weights)[:,None]
    cost = np.where(mask,delta,10**11)
    vals = np.zeros(len(mask),dtype=np.int64)
    for _ in range(len(mask)):
        update = (cost+vals[:,None]).min(axis=0)
        if np.array_equal(update,vals):
            return True
        vals = update
    return False


def check_scores(arm):
    if not arm:
        return False
    rows = np.array([(w.target,w.wearer,w.listener_change,w.caller_change,
                      *w.before,*w.after) for w in arm])
    a,z,u,v,h,j,x,y = rows.T
    valid = abs(z[:,None]-a)>=10000
    for f,r in [(z,20000),(u,3000),(v,3000)]:
        valid &= abs(f[:,None]-f)<=r
    forward = abs(x[:,None]-a)-abs(y[:,None]-a)
    prior = abs(h[:,None]-a)-abs(j[:,None]-a)
    assert optimal(forward,valid) and optimal(forward-prior,valid)
    return not optimal(-forward,valid)


if __name__ == '__main__':
    args = tuple(map(Path,sys.argv[1:]))
    first = [q for tags,o,sound in inputs.load(*args)
             for arm in windows.groups(tags,o) for q in arm]
    print('first panel cues and nonempty clock intervals',len(first),sum(map(verify,first)),flush=True)
    total = length = states = alternate = disjoint = 0
    for pair,o,status in segments.panel(*args):
        qs = [q for arm in pair for q in arm]
        total += len(qs)
        length += sum(map(verify,qs))
        larger = False
        for dx,blocks in windows.sweep(pair,positions=True):
            states += 1
            if dx==0:
                disjoint += sum(map(windows.disjoint,blocks))
            for arm in blocks:
                larger |= check_scores(arm)
        alternate += larger
    print('retained side cues and nonempty clock intervals',total,length)
    print('nonoverlapping windows within direction at nominal',disjoint)
    print('states with strict identity minimum on F and F less prior',states)
    print('dates with a strict increase possible at some offset',alternate)
