"""Sensitivity of #1624's beat controls to delay distance, from printed scores."""
import csv
import hashlib
from decimal import Decimal as Dec
from pathlib import Path

import numpy as np
from scipy.integrate import quad_vec

DIR = Path(__file__).resolve().parents[1] / "norway-beat"
MOVES = set(range(-60,-11)) | set(range(12,61))


def read(name, n, sha):
    file = DIR / (name + ".csv")
    assert hashlib.sha256(file.read_bytes()).hexdigest() == sha
    with file.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == n
    return rows


def inputs():
    pairs = read("pair-minutes", 2601, "1da4efa7f9c8ff597036ba9e3b6ef968f2c2f513a4d764b3f8a6320d8e477a89")
    shifts = read("shifts", 999, "689cf31d199e58e5fb5a3be3f5005f6599460f771556e18f7f53b8b45969f24b")
    dates = sorted({p["encounter"] for p in pairs})
    assert len(dates) == 6 and dates[-1] == "2024-01-11"
    data = []
    real = []
    for d in dates:
        pool = {}
        for r in shifts:
            k = int(r["move_"+d])
            value = Dec(r["beat_num_"+d]), Dec(r["beat_info_"+d])
            assert k in MOVES and pool.setdefault(k,value) == value
        data.append(pool)
        print(d, len(pool), "missing", sorted(MOVES-set(pool)))
        on = [p for p in pairs if p["encounter"] == d]
        real.append((sum(2*(Dec(p["score"])-Dec(p["expected"])) for p in on),
                     sum(Dec(p["information"]) for p in on)))
    return dates, real, data, shifts


def moments(tab):
    # Integrate E[N exp(-tD)] and t E[N² exp(-tD)] over t >= 0.
    n, d = np.asarray(tab, dtype=float).transpose(2,0,1)
    assert d.min(axis=1).sum() > 0

    def integrand(t):
        f = np.exp(-t*d)
        g = n*f
        terms = zip(f.mean(1), g.mean(1), (g*n).mean(1))
        a,b,c = 1.,0.,0.
        for z,x,y in terms:
            a,b,c = a*z, b*z + a*x, c*z + 2*b*x + a*y
        return np.array([b, t*c])

    m, error, info = quad_vec(integrand, 0, np.inf, epsabs=1e-10, epsrel=1e-10, full_output=True)
    assert info.success and error < 1e-8
    return m


def sums(rows):
    result = np.array([0], dtype=rows.dtype)
    for r in rows:
        result = np.add.outer(result,r).ravel()
    return result


def integer_rows(tab, num, den):
    # Multiply all printed decimals by the same power of ten before
    # cross-multiplication. Use Python integers for the products.
    values = [v for f in tab for pair in f for v in pair] + [num,den]
    power = max(-x.as_tuple().exponent for x in values)
    scale = lambda x: int(x.scaleb(power))
    u,v = scale(num),scale(den)
    return np.array([[scale(n)*v-scale(d)*u for n,d in f] for f in tab], dtype=object)


def tail(a):
    # Count with a short int64 key, then resolve only the possible
    # ties in full precision. Per entry the scaled residual is in
    # [key,key+1), including for negative products (floor division).
    factor = max(1, int(np.max(abs(a)))//(10**16))
    keys = np.asarray(a//factor, dtype=np.int64)
    i = len(a)//2
    left, right = sums(keys[:i]), sums(keys[i:])
    order = np.argsort(right)
    right = right[order]
    lo = np.searchsorted(right, -left-len(a)+1)
    hi = np.searchsorted(right, -left)
    total = int((len(right)-hi).sum())
    for idx in np.flatnonzero(lo<hi):
        h = np.unravel_index(idx, [a.shape[1]]*i)
        sub = sum(a[j,k] for j,k in enumerate(h))
        for r in order[lo[idx]:hi[idx]]:
            g = np.unravel_index(r, [a.shape[1]]*(len(a)-i))
            total += int(sub + sum(a[i+j,k] for j,k in enumerate(g)) >= 0)
    return total


def direct(tab, integers):
    # Independent check: enumerate every tuple. Evaluate the sign of
    # the cross-product using scaled high words and exact residuals.
    n,d = np.asarray(tab,dtype=float).transpose(2,0,1)
    x,y = sums(n[:3]), sums(d[:3])
    u,v = sums(n[3:]), sums(d[3:])
    a,b = sums(integers[:3]), sums(integers[3:])
    unit = max(1,int(np.max(abs(integers)))//10**16)
    p,q = np.asarray(a//unit,dtype=np.int64), np.asarray(b//unit,dtype=np.int64)
    hits, accum = 0, np.zeros(2)
    for i in range(0,len(x),32):
        r = slice(i,i+32)
        ratios = (x[r,None]+u)/(y[r,None]+v)
        accum += ratios.sum(), np.square(ratios).sum()
        diff = p[r,None]+q
        hits += np.count_nonzero(diff>=0)
        for j,k in zip(*np.where(diff == -1)):
            hits += int(a[i+j]+b[k] >= 0)
    return accum/(len(x)*len(u)), hits


def show(label, obs, first, second, count, total):
    sd = (second-first*first)**.5
    excess = obs-first
    limit = max(0,excess+1.96*sd)**.5
    print(label, *(f"{x:.7f}" for x in (first,sd,excess,limit,count/total)), count, total)
    return limit, count/total


def run(dates, real, data, shifts, size):
    num,den = map(sum,zip(*real[:size]))
    obs = float(num/den)
    print("files", size, "observed", f"{obs:.8f}")
    print("seconds mean SD excess limit mass count total")
    ratios = np.array([sum(float(r["beat_num_"+d]) for d in dates[:size]) /
                       sum(float(r["beat_info_"+d]) for d in dates[:size]) for r in shifts])
    if size == 6:
        assert np.max(abs(ratios-[float(r["beat_pooled"]) for r in shifts])) < .00001
    old,_ = show("sample",obs,ratios.mean(),np.square(ratios).mean(),(ratios>=obs).sum(),999)
    assert abs(old-(1.75 if size == 6 else 3.58)) < .01
    all_bands = []
    for start,end in [(12,60)]+[(k,k+12) for k in range(12,49)]:
        moves = sorted(k for k in MOVES if start <= abs(k) <= end)
        label = f"{start*10}-{end*10}"
        if any(set(moves)-p.keys() for p in data[:size]):
            print(label, "incomplete")
            continue
        tab = [[p[k] for k in moves] for p in data[:size]]
        integer = integer_rows(tab,num,den)
        hits = tail(integer)
        m = moments(tab)
        limit, mass = show(label,obs,*m,hits,len(moves)**size)
        if len(moves)==26:
            all_bands.append((limit,mass,label,tab,integer,m,hits))
    if not all_bands:
        return
    print("bands", len(all_bands), "limit>=2.2 / limit>3 / mass<=.05/3",
          sum(r[0]>=2.2 for r in all_bands), sum(r[0]>3 for r in all_bands), sum(r[1]<=.05/3 for r in all_bands))
    print("min and max limits", min(all_bands)[2], max(all_bands)[2])
    if size==6:
        _,_,label,tab,integer,m,hits = max(all_bands)
        exact,count = direct(tab,integer)
        assert count==hits and np.max(abs(exact-m)) < 1e-6
        print("enumerated", label, count, *(f"{v:.8f}" for v in exact))


if __name__=="__main__":
    args = inputs()
    for size in (6,5):
        run(*args,size)
