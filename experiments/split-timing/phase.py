"""All counts on the integer 0.1 ms grid, including tied ranks."""
from fractions import Fraction
import numpy as np
from anchor import BLOCK, MINUTE

LO, HI = 600, 2500


def circular(centers, period, lo=LO, hi=HI):
    # A difference A-B centers the shifts that bring B onto A.
    # Each possible contact contributes two closed arcs (one for a veto).
    if lo:
        starts = np.r_[centers-hi, centers+lo] % period
        ends = np.r_[centers-lo, centers+hi] % period
    else:
        starts, ends = (centers-hi) % period, (centers+hi) % period
    delta = np.zeros(period+1, dtype=np.int32)
    np.add.at(delta, starts, 1)
    np.add.at(delta, ends+1, -1)
    delta[0] += np.count_nonzero(starts > ends)
    return delta[:-1].cumsum(dtype=np.int32)


def counts(x, y, period=BLOCK):
    d = x[:, None]-y
    same = x[:, None]//period == y//period
    centers = d[same]
    return circular(centers, period), centers


def rank(values, at=0):
    v = values[at]
    return Fraction(2*int(np.count_nonzero(values > v))+int(np.count_nonzero(values == v)), 2*len(values))


def strict(c, centers):
    mask = circular(centers, BLOCK, 0, 299) == 0
    if not mask[0]:
        return None, 'identity'
    if mask.sum() < 1000:
        return None, 'short'
    return rank(c[mask]), 'ok'


def translation(x, y):
    u = x[(x >= 22500) & (x < MINUTE-22500)]
    if len(u) < 5:
        return None
    pairs = (u[:, None]-y).ravel()
    # Identify the 1 ms shift indices hitting either closed interval.
    low = np.r_[pairs-HI, pairs+LO]
    high = np.r_[pairs-LO, pairs+HI]
    left = np.maximum(0, 2000-((-low)//10))
    right = np.minimum(4000, 2000+high//10)
    mask = left <= right
    delta = np.zeros(4002, dtype=np.int32)
    np.add.at(delta, left[mask], 1)
    np.add.at(delta, right[mask]+1, -1)
    return rank(delta[:-1].cumsum(), 2000)


def score(x, y):
    c, centers = counts(x, y)
    aware, reason = strict(c, centers)
    u, v = translation(x, y), translation(y, x)
    both = None if u is None or v is None else (u+v)/2
    return rank(c), rank(counts(x, y, MINUTE)[0]), aware, both, reason, int(c[0])
