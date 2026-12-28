"""Apply the published time and direction screens to an isolated track."""
from typing import NamedTuple
import numpy as np

C3, C6 = np.cos(np.radians([3.,6.])) + 1e-9
DISTINCT = np.cos(np.radians(15.)) + 1e-9


def vectors(bearing, height):
    b,h = np.radians(bearing), np.radians(height)
    return np.column_stack((np.cos(h)*np.cos(b), np.cos(h)*np.sin(b), np.sin(h)))


def retained(t, mask):
    i = np.flatnonzero(mask)
    if not len(i):
        return i
    return i[np.r_[True, np.diff(t[i]) > .120]]


def typical(t, a):
    gaps = np.diff(t)
    if len(gaps) < 8:
        return
    local = np.array([np.median(gaps[max(0,i-5):i+6]) for i in range(len(gaps))])
    good = (.3 < local) & (local < 2.) & (abs(gaps/local-1) < .25)
    if good.sum() < 8:
        return
    pace = np.median(gaps[good])
    if max(gaps.max(), t[0]-(a-15)) < max(4.,3*pace) and a-t[-1] <= 2*pace:
        return pace


class Window(NamedTuple):
    t: np.ndarray
    u: np.ndarray
    g: np.ndarray
    m: float
    a: float

    def marks(self, method):
        t,u,g = self.t,self.u,self.g
        inside = u @ g > C3
        post = t >= self.a
        if method == 'all':
            inside[post] = True
        elif method == 'moving':
            before = retained(t,inside & ~post)
            x = np.column_stack((np.ones(len(t)),t-self.a))
            predicted = x[post] @ np.linalg.lstsq(x[before],u[before],rcond=None)[0]
            inside[post] = ((u[post]*predicted).sum(axis=1) >
                            C3*np.linalg.norm(predicted,axis=1))
        elif method != 'fixed':
            raise ValueError(method)
        return retained(t,inside)

    def gap(self, method):
        i = self.marks(method)
        q = self.t[i]
        at = q.searchsorted(self.a)
        assert at >= 1
        q = q[at-1:]
        wait = max(4.,3*self.m)
        between = np.diff(q,append=self.a+18)
        j = np.flatnonzero((q <= self.a+5) & (between >= wait))
        # Count an open final gap only after observing at least the required time.
        return float(q[j[0]] - self.a) if len(j) else None

    def continuous(self):
        q = self.t[self.marks('all')]
        q = q[q.searchsorted(self.a)-1:]
        return bool(self.a+18-q[-1] <= 2*self.m and
                    (abs(np.diff(q)-self.m) <= .25*self.m).all())


def windows(t, v, a, caller=False):
    i,j = t.searchsorted([a-15.,a+18.])
    t,u = t[i:j],v[i:j]
    before = u[t<a]
    if len(before)<9:
        return
    near = before @ before.T > C3
    count = near.sum(axis=1)
    while count.max() >= 9:
        k = count.argmax()
        g = np.median(before[near[k]],axis=0)
        g /= np.linalg.norm(g)
        count[before @ g > C6] = count[k] = 0
        q = t[retained(t,(t<a) & (u @ g>C3))]
        m = typical(q,a)
        if m is None or abs(np.degrees(np.arcsin(g[2])))>=70:
            continue
        if caller:
            bearing = np.degrees(np.arctan2(g[1],g[0]))
            if abs((bearing-90+180)%360-180)<15.-1e-6 or g[1]>DISTINCT:
                continue
        yield Window(t,u,g,m,a)
