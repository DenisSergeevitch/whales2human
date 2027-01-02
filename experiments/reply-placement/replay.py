"""T-1943. How much does placing a small increment on H misses help?
See PLAN.md. Run from a checkout with Python 3.12 and NumPy. No downloads.
"""
import csv
import hashlib
import io
import struct
import sys
from collections import Counter, defaultdict
from itertools import pairwise, product
from math import ceil, inf
from pathlib import Path
from types import SimpleNamespace as Record

import numpy as np

EXP = Path(__file__).resolve().parents[1]
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
TAGS = "106b 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 133a".split()
# Date size, R only, H only, both missed when known at onset (#3722).
CHECK = [(0,0,0,0), (4,1,0,0), (2,0,0,0), (59,5,2,25), (12,1,0,4),
         (32,2,1,8), (8,0,1,5), (7,2,0,2), (3,0,0,0), (4,0,0,3),
         (5,0,0,3), (3,0,0,1), (0,0,0,0)]


def fields(raw):
    """Only these pinned, uncompressed little-endian v5 MAT layouts."""
    assert raw.startswith(b"MATLAB 5.0 MAT-file") and raw[124:128] == b"\0\1IM"
    at, out = 128, {}
    while at < len(raw):
        kind, size = struct.unpack_from("<II", raw, at)
        assert kind == 14 and size % 8 == 0
        block = memoryview(raw)[at+8:at+8+size]
        at += 8 + size
        code, length = struct.unpack_from("<HH", block, 32)
        name = bytes(block[36:36+length])
        if name not in (b"fs", b"p", b"M"):
            continue
        assert code == 1 and name not in out
        header = struct.unpack_from("<8I", block)
        n, k = header[-2:]
        assert header[:6] == (6, 8, 6, 0, 5, 8) and k == (3 if name == b"M" else 1)
        if name == b"fs":
            kind, short = struct.unpack_from("<HH", block, 40)
            fmt = {1:"b", 2:"B", 3:"h", 4:"H", 5:"i", 6:"I", 7:"f", 9:"d"}[kind]
            assert n == 1
            out[name] = struct.unpack_from("<"+fmt, block, 44 if short else 48)[0]
        else:
            assert struct.unpack_from("<II", block, 40) == (9, n*k*8)
            out[name] = np.frombuffer(block[48:], "<f8").reshape((n,k), order="F")
    assert at == len(raw) and out[b"fs"] == 10 and len(out[b"p"]) == len(out[b"M"])
    return out[b"p"][:,0], out[b"M"]


def mark(row, line):
    s, n = float(row["TsTo"]), int(row["nClicks"])
    gaps = []
    for j in range(1, n):
        gap = float(row.get(f"ICI{j}") or 0)
        if gap <= 0:
            break
        gaps.append(gap)
    complete = n >= 2 and len(gaps) == n-1
    return Record(line=line, s=s, e=s+sum(gaps), second=s+gaps[0] if gaps else inf,
                  label=row["Whale"], own=row["Focal"] == "1.0", bout=row["Bout"],
                  complete=complete, valid=complete and min(gaps) >= .015
                  and row["Whale"] and row["Focal"] in {"0.0", "1.0"})


def opportunities(calls):
    calls.sort(key=lambda c:(c.s, c.line))
    starts = Counter(c.s for c in calls)
    for a in calls:
        if not a.own:
            continue
        past = [c for c in calls if a.s-60 <= c.s < a.s]
        if (any(not c.valid or c.bout != a.bout or starts[c.s] != 1 for c in past+[a])
                or any(c.e >= a.s for c in past)):
            continue
        own = [c.e for c in past if c.own]
        other = [c.label for c in past if not c.own]
        if len(own) < 2 or not other or not own[-2] < own[-1] < a.e:
            continue
        b = other[-1]
        gaps = [y.s-x.e for x,y in pairwise(past)
                if x.own and not y.own and y.label == b and y.s > x.e]
        if len(gaps) < 2:
            continue
        r, h = sum(gaps[-2:])/2, (a.e-own[-2])/4
        if min(r,h) <= 0 or max(r,h) > 10:
            continue
        t = a.e + max(r,h)
        replies = [c for c in calls if not c.own and c.label == b
                   and c.bout == a.bout and a.s <= c.s <= t]
        assert all(c.complete for c in replies)
        count = other.count(b)
        yield Record(a=a, t=t, limits=(a.e+r, a.e+h), replies=replies,
                     base=[len(own), count, len(other)-count, r, h, a.e-a.s])


def flag(d, known):
    start = min((c.s for c in d.replies if known(c) <= d.t), default=inf)
    return tuple(int(start > limit) for limit in d.limits)


def block(p, m):
    x, y = m[:10].mean(0), m[-10:].mean(0)
    assert np.linalg.norm(x) and np.linalg.norm(y)
    angle = np.degrees(np.arctan2(np.linalg.norm(np.cross(x,y)), x@y))
    return [angle, p.mean(), p[-1]-p[0]]


def select(read, exp=EXP):
    pins = {f:h for h,f in (s.split() for s in (exp/"inputs.sha256").read_text().splitlines()
                             if "  S" in s)}

    def checked(path):
        raw = read(path)
        if hashlib.sha256(raw).hexdigest() != pins[path]:
            raise ValueError("Check input version: "+path)
        return raw

    with (exp/"behaviour-labels/deployments.csv").open(encoding="utf-8-sig") as file:
        wear = {r["tag"][-4:]:r for r in csv.DictReader(file)}
    calls = defaultdict(list)
    table = csv.DictReader(io.StringIO(checked(TABLE).decode("utf-8-sig")))
    for num,row in enumerate(table,2):
        if row["Tag"][2:] in TAGS and row["Tag"].startswith("sw"):
            calls[row["Tag"][2:]].append(mark(row,num))
    by_tag = {tag:list(opportunities(calls[tag])) for tag in TAGS}
    assert sum(map(len,by_tag.values())) == 160
    rows, shallow = [], 0
    for tag,expected in zip(TAGS,CHECK,strict=True):
        if not by_tag[tag]:
            assert expected[0] == 0
            continue
        w = wear[tag]
        p,m = fields(checked("S06/"+w["tag"]+"prh10.mat"))
        counts = Counter()
        for d in by_tag[tag]:
            i, j = ceil(10*d.t), ceil(10*d.a.s)
            assert d.a.s-60 >= max(5,int(w["on_whale_s"]))
            assert d.t+10 <= min(len(p)/10,int(w["off_whale_s"]))
            assert np.isfinite(p[i-300:i+100]).all() and np.isfinite(m[i-300:i+100]).all()
            if p[j:i].min() < 5:
                shallow += 1
                continue
            d.tag = tag
            d.blocks = [block(p[k:k+100],m[k:k+100]) for k in range(i-300,i+100,100)]
            counts[flag(d,lambda c:c.s)] += 1
            rows.append(d)
        assert (counts.total(),counts[1,0],counts[0,1],counts[1,1]) == expected
    assert (len(rows),shallow,len({(d.tag,d.a.bout) for d in rows})) == (139,21,34)
    print("screened shallow retained dates bouts",160,shallow,len(rows),len({d.tag for d in rows}),34)
    return rows


def patterns(rows):
    # A decision time or the end represents each possible recognition suffix.
    states, assignments = [], 1
    for tag in dict.fromkeys(d.tag for d in rows):
        day = [d for d in rows if d.tag == tag]
        choices = defaultdict(set)
        for d in day:
            for c in d.replies:
                if c.e > d.t:
                    choices[c.line].update([d.t,c.e])
        seen = set()
        for values in product(*map(sorted,choices.values())):
            when = dict(zip(choices,values,strict=True))
            seen.add(tuple(flag(d,lambda c:when.get(c.line,c.e)) for d in day))
        assignments *= int(np.prod(list(map(len,choices.values()))))
        states.append(sorted(seen))
    bits = np.array([sum(v,()) for v in product(*states)],dtype=float)
    fixed = []
    for field in ("s","second","e"):
        policy = [flag(d,lambda c:getattr(c,field)) for d in rows]
        j, = np.flatnonzero((bits == policy).all(axis=(1,2)))
        fixed.append(j)
    print("assignments, distinct flag vectors",assignments,len(bits))
    return bits, fixed


def predict(rows, days, k):
    x = np.array([d.blocks[k]+d.base for d in rows])
    y = np.array([d.blocks[k+1][0] for d in rows])
    pred = np.empty_like(y)
    for tag in np.unique(days):
        train = days != tag
        mu,sd = x[train].mean(0), x[train].std(0)
        z = (x-mu)/np.where(sd == 0,1,sd)
        u,avg = z[train],y[train].mean()
        beta = np.linalg.solve(u.T@u + 10*np.eye(u.shape[1]), u.T@(y[train]-avg))
        pred[~train] = avg + z[~train]@beta
    return y,pred


def span(x):
    return [x.min(),x.max()]


def score(rows, bits, k):
    days = np.array([d.tag for d in rows])
    counts = Counter(days)
    w = np.array([1/(len(counts)*counts[d]) for d in days])
    y,x = predict(rows,days,k)
    u = y-x
    mass = w @ bits
    assert mass.min() > 0
    limit = (2*(u*w) @ bits)/mass
    m = bits[:,:,1]
    p = np.empty_like(m)
    groups = defaultdict(list)
    for j,d in enumerate(rows):
        groups[d.tag,d.a.bout].append(j)
    mixed = {tag:np.zeros(len(bits),bool) for tag in counts}
    for (tag,_),ids in groups.items():
        rate = m[:,ids].mean(1)
        p[:,ids] = rate[:,None]
        mixed[tag] |= (rate > 0)&(rate < 1)
    c = 2*(m-p) @ (u*w)
    v = (p*(1-p)) @ w
    assert v.min() > 0
    for a in (1,5):
        gain = a*mass*(limit-a)
        actual = (u[:,None]-a*bits)**2
        random = (1-p)*u**2+p*(u-a)**2
        same = (u-a*p)**2
        for lhs,rhs in [(gain,w @ (u[:,None]**2-actual)),
                        (a*c,(random-actual[:,:,1]) @ w),
                        (a*c-a*a*v,(same-actual[:,:,1]) @ w)]:
            np.testing.assert_allclose(lhs,rhs,rtol=0,atol=1e-8)
    return Record(y=y,x=x,loss=w @ actual,base=w @ (u**2),limit=limit,gain=gain,
                  c=c,v=v,dates=sum(mixed.values()))


def report(rows):
    bits, fixed = patterns(rows)
    print("window omitted n | L_R L_H gain5_R gain5_H R-H_gain5 C C/V mixed_dates (min max)")
    for k,label in [(2,"future"),(0,"earlier")]:
        for omit in ["all",*dict.fromkeys(d.tag for d in rows)]:
            keep = np.array([d.tag != omit for d in rows])
            r = score([d for d in rows if d.tag != omit],bits[:,keep],k)
            if omit == "all":
                print("policy: differing calls, dates, MSE X R H at 5 degrees")
                for name,j in zip(["first","second","last"],fixed,strict=True):
                    diff = [d.tag for d,f in zip(rows,bits[j],strict=True) if f[0]!=f[1]]
                    print(name,len(diff),len(set(diff)),np.round([r.base,*r.loss[j]],6))
                base = [221.03783,214.07002] if k else [369.82,365.80]
                np.testing.assert_allclose(r.loss[fixed[0]],base,rtol=0,atol=5e-6 if k else .005)
            values = [*span(r.limit[:,0]),*span(r.limit[:,1]),*span(r.gain[:,0]),
                      *span(r.gain[:,1]),*span(r.gain[:,0]-r.gain[:,1]),
                      *span(r.c),*span(r.c/r.v),*span(r.dates)]
            print(label,omit,keep.sum(),*np.round(values,8))


if __name__ == "__main__":
    if not __debug__ or sys.version_info[:2] < (3,12):
        raise SystemExit("Use Python 3.12 or later with checks enabled")
    root = Path(sys.argv[1])
    report(select(lambda path:(root/path).read_bytes()))
