"""Independent verification. Relax the total-edit cap with per-edit fees."""
from collections import Counter
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recount import rebuild


def contrasts(row):
    # Regenerate in seconds and remove the best straight line by least squares.
    z = np.exp(row) + .002*np.diff(np.vstack([np.zeros((1, 5)), np.eye(5)[1:-1],
                                              -np.eye(5)[1:-1]]), axis=1)
    z = np.log(z)
    h = np.column_stack((np.ones(4), np.arange(4)))
    return z - z @ h @ np.linalg.pinv(h)


def coefficients(path):
    triples = [t for t in rebuild(path) if t]
    counts = Counter(t[0] for t in triples)
    groups = []
    prior = ()
    for date, ids, logs, *_ in triples:
        if not groups or ids[:2] != prior:
            groups.append([])
        prior = ids[1:]
        a,b,c = map(contrasts, logs)
        def loss(w):
            err = c[None,None,:,:] - (1-w)*a[:,None,None,:] - w*b[None,:,None,:]
            return np.sum(err**2, axis=-1) / (len(counts)*counts[date])
        L, A, B = loss(.5), loss(0), loss(1)
        groups[-1].append((L, A-B, 2*(B+A-2*L)))
    return groups


def dual(groups, ts, fees, cap):
    tax = fees[:,None] * (np.arange(7) != 0)
    value = fees * cap
    count = np.zeros(len(ts), int)
    t = ts[:,None,None,None]
    for seq in groups:
        v = np.zeros((len(ts),7,7))
        k = np.zeros_like(v,dtype=np.int32)
        for l,d,q in reversed(seq):
            step = t*(d-q*t)-.05*l+v[:,None,:,:]-tax[:,None,None,:]
            picks = step.argmax(axis=3)
            v = np.take_along_axis(step, picks[...,None], axis=3)[...,0]
            k = np.take_along_axis(k[:,None,:,:],picks[...,None],axis=3)[...,0]+(picks!=0)
        v = (v-tax[:,None,:]-tax[:,:,None]).reshape(len(ts),49)
        picks = v.argmax(axis=1)
        which = np.arange(len(ts))
        value += v[which,picks]
        count += k.reshape(len(ts),49)[which,picks]+(picks//7!=0).astype(int)+(picks%7!=0)
    return value,count

if __name__ == "__main__":
    groups = coefficients(sys.argv[1])
    ts = np.arange(65) / 128
    # Fee chosen after the count search. Any nonnegative fee is valid.
    fees = np.full_like(ts, 7.9e-7)
    qmax = sum(q.max() for seq in groups for _, _, q in seq)
    values, counts = dual(groups, ts, fees, 192)
    upper = values.max() + qmax / (4 * 128**2)
    j = values.argmax()
    actual = values[j] + (counts[j] - 192) * fees[j]
    print("Upper for <=192:", "%.10f" % upper)
    print("Feasible:", counts[j], "at t =", ts[j], "margin %.10f" % actual)
    assert upper < -1e-12 and counts[j] == 193 and actual > 1e-12
