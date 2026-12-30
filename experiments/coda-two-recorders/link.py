"""Train correspondence at Blake Escarpment. Fit consumes only past list entries."""
from typing import NamedTuple

import numpy as np


class Marks(NamedTuple):
    time: np.ndarray
    unit: np.ndarray

    def block(self, lo, hi):
        left, right = self.time.searchsorted((lo, hi))
        return Marks(self.time[left:right], self.unit[left:right])

    def cone(self, g):
        t = self.time[self.unit @ g > C3]
        if not len(t):
            return t
        return t[np.r_[True, np.diff(t) > .12]]


C3, C6 = np.cos(np.radians([3., 6.]))+1e-9
C15 = np.cos(np.radians(15.))+1e-9
CLOCK = (5.37, -5.37)
SHUFFLE = (4.37, -4.37)
SIDE = (15., -15.)


def unit(bearing, height):
    b, h = np.radians(bearing), np.radians(height)
    return np.stack((np.cos(h)*np.cos(b), np.cos(h)*np.sin(b), np.sin(h)), axis=-1)


def angles(g):
    return np.degrees(np.arctan2(g[1], g[0])), np.degrees(np.arcsin(g[2]))


def axes(marks):
    """Order of the original centres, with all neighbours used for each median."""
    v = marks.unit
    if len(v)<9:
        return
    cone = v @ v.T > C3
    count = cone.sum(axis=1)
    while count.max() >= 9:
        j = count.argmax()
        g = np.median(v[cone[j]], axis=0)
        g /= np.linalg.norm(g)
        count[v @ g > C6] = 0
        count[j] = 0
        if abs(angles(g)[1]) < 70:
            yield g, marks.cone(g)


def hunters(marks, end, caller):
    """On 705, as in T-3198. None means no caller screen in the minute panel."""
    prior = []
    if caller is not None:
        if abs(caller[1])>=70:
            return []
        prior.append(caller[0])
    out = []
    for g,q in axes(marks):
        if len(q)<9:
            continue
        gaps = np.diff(q)
        local = np.array([np.median(gaps[max(0,k-5):k+6]) for k in range(len(gaps))])
        regular = gaps[(local>.3) & (local<2) & (np.abs(gaps/local-1)<.25)]
        if len(regular)<8:
            continue
        m = np.median(regular)
        if max(q[0]-end+15, max(gaps))>=max(4,3*m) or end-q[-1]>2*m:
            continue
        b, _ = angles(g)
        if (any(abs((b-c+180)%360-180)<15-1e-6 for c in prior)
                or (caller is not None and g @ unit(*caller)>C15)):
            continue
        out.append((g,m))
        prior.append(b)
    return out


def pairs(x,y,lo,hi,closed=False):
    """Indices from x and y with lo <= y-x < hi (<= hi if closed)."""
    i = j = 0
    while i < len(x) and j < len(y):
        d = y[j]-x[i]
        if d < lo:
            j += 1
        elif d > hi or (not closed and d == hi):
            i += 1
        else:
            yield i,j
            i += 1
            j += 1


def lock(x,y):
    """Fit one 384-minus-705 lag, returning a reason on abstention."""
    if min(len(x),len(y)) < 8:
        return 'short', None
    diff = y[:,None]-x
    starts = np.sort(diff[np.abs(diff)<2])
    if len(starts)<8:
        return 'few', None
    # The 120 ms spacing implies uniqueness in any 30 ms interval. A cyclic
    # rotation can bring its end points together, so count explicitly then.
    if min(np.min(np.diff(x)), np.min(np.diff(y))) < .03:
        sizes = np.array([sum(1 for _ in pairs(x,y,d,min(2., d+.03))) for d in starts])
    else:
        sizes = starts.searchsorted(starts+.03)-starts.searchsorted(starts)
    k = sizes.argmax()
    left, n = starts[k], sizes[k]
    if n < 8:
        return 'few', None
    rival = sizes[np.abs(starts-left)>.100].max(initial=0)
    if n < 2*rival:
        return 'rival', None
    found = [(i,j) for i,j in pairs(x,y,left,min(2.,left+.03))]
    if len(found)!=n:
        raise ValueError('Band boundary disagrees with one-to-one count')
    if x[found[-1][0]]-x[found[0][0]] < 5:
        return 'span', None
    lag = np.median([y[j]-x[i] for i,j in found])
    return 'linked',(lag,int(n),int(rival))


def rotate(t, start, offset, width=15.):
    if not offset:
        return t
    return np.sort((t-start+offset)%width+start)


def select(x, y, a, caller, rotate_pre=0.):
    """x and y here are already cut before any held-out test interval."""
    source = hunters(x,a,caller)
    target = [(g,rotate(t,a-17,rotate_pre)) for g,t in axes(y) if len(t)>=8]
    edges = [[] for _ in source]
    degree = [0]*len(target)
    why = []
    for i,(g,m) in enumerate(source):
        u = x.block(a-15,a-4).cone(g)
        reasons = []
        for j,(_,v) in enumerate(target):
            state, fit = lock(u,v)
            reasons.append(state)
            if fit is not None:
                edges[i].append((j,fit))
                degree[j] += 1
        why.append(reasons)
    result = []
    for i,(g,m) in enumerate(source):
        if not edges[i]:
            state = next((s for s in ['span','rival','few','short'] if s in why[i]),'no_axis')
        elif len(edges[i])>1:
            state = 'several'
        else:
            j, fit = edges[i][0]
            if degree[j]==1:
                result.append((g,m,'linked',(target[j][0],*fit)))
                continue
            state = 'contested'
        result.append((g,m,state,None))
    return result


def fit(x,y,a,caller,offset=0.):
    return select(x.block(a-15,a), y.block(a-17,a-2), a, caller, offset)


def test(x,y,start,g,h,d,rotation=0.,side=0.):
    target = h if not side else unit(angles(h)[0]+side, angles(h)[1])
    u = x.block(start,start+15).cone(g)
    v = y.block(start+d,start+d+15).cone(target)
    v = rotate(v, start+d, rotation) - d
    matched = [u[i] for i,j in pairs(u,v,-.015,.015,closed=True)]
    span = matched[-1]-matched[0] if matched else 0.
    return len(matched), span, int(len(matched)>=5 and span>=4)


def gap(x,a,z,g,m):
    u = x.block(a-15,z+17).cone(g)
    u = u[max(0,int(u.searchsorted(a))-1):]
    for t,delta in zip(u, np.diff(np.r_[u,np.inf])):
        if t<=z+4 and delta>=max(4.,3*m):
            return t
    return None


def inside_gap(y,s,h,d,m,rotation=0.,side=0.):
    target = h if not side else unit(angles(h)[0]+side, angles(h)[1])
    v = y.block(s+d,s+d+4).cone(target)
    v = rotate(v, s+d, rotation, 4.)
    selected = v[v>=s+d+.12]
    intervals = np.diff(selected)
    close = np.abs(intervals/m-1) < .25
    return len(selected), int(np.any(close[1:] & close[:-1]))
