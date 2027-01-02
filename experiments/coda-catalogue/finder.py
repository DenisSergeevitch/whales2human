#!/usr/bin/env python3
"""The coda finder with the ground echo and the question whether the same voice goes on. Every limit and weight is in settings.json, learned on other recordings.
   python3 finder.py HOURS.csv OUT_FOLDER SECONDS PROCS [N]     reads each hour in pieces of 200 s that overlap by 12 s; goes on where it stopped
   python3 finder.py OUT_FOLDER codas.csv                       each call once
   NUMBA_CACHE_DIR may point to a folder of its own."""
import sys, pathlib, importlib.util, json, csv, time, functools, hashlib
HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent; sys.path.insert(0, str(UP / "gulf-mended"))
import numpy as np, mended
from numba import njit
def load(name, path):
    s = importlib.util.spec_from_file_location(name, UP / path); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m
w = load("rhythm_click", "seabed-copy/whale_pacific.py"); gulf = load("rhythm_gulf", "gulf-fast-start/whale.py"); pacific = load("rhythm_pacific", "own-clicks/pacific.py")
for q in (gulf, pacific, w): q._energy = mended.right
def sea(deployment): return gulf if deployment[:3] == "dep" else pacific
SET = json.loads((HERE / "settings.json").read_text()); CUT = SET["cut"]; NEAR, FAR, STEP, MOST = .012, 4.5, 9., 14; LEN, LAP, LOW = 200., 12., 12.

# alikeness of clicks
@njit(fastmath=True,cache=True)
def pairs(t,s,W,P):
    """likeness of every two clicks up to FAR s and STEP dB apart; C[i,k] belongs to i and i+1+k"""
    n=len(t); m=1
    for i in range(n):
        j=i+1
        while j<n and t[j]-t[i]<=FAR: j+=1
        m=max(m,j-i-1)
    C=np.full((n,m),np.float32(0.))
    for i in range(n):
        for k in range(m):
            j=i+1+k
            if j>=n or t[j]-t[i]>FAR: break
            if t[j]-t[i]>NEAR and abs(s[j]-s[i])<=STEP+3: C[i,k]=max(0.,w.like(W,P,i,j)[0])
    return C

@njit(cache=True)
def _l(C,i,j):
    if i>j: i,j=j,i
    k=j-i-1; return C[i,k] if 0<=k<C.shape[1] else np.float32(0.)

@njit(cache=True)
def _half(C,j,S,c,share,buf):
    """mean likeness of click j to the share of the members it is most like"""
    m=0
    for x in range(c):
        if S[x]!=j: buf[m]=_l(C,j,S[x]); m+=1
    k=max(1,int(np.ceil(share*m))); b=np.sort(buf[:m])
    return b[m-k:].mean()

@njit(cache=True)
def grow3(i,t,s,C,low,gap,most,bonus,share,rule,m0):
    S=np.full(most+2,-1); S[0]=i; c=1; lo=hi=i; n=len(t); best=-9.; bc=0; bi=0.; bo=0.; buf=np.zeros(most+3)
    while c<=most+1:
        b=-1.; q=-1; lev=0.
        for x in range(c): lev+=s[S[x]]/c
        a=lo
        while a>0 and t[lo]-t[a-1]<=gap: a-=1
        for j in range(a,n):
            if t[j]-t[hi]>gap: break
            if abs(s[j]-lev)>STEP: continue
            ok=True
            for x in range(c):
                if abs(t[j]-t[S[x]])<.02: ok=False; break
            if not ok: continue
            v=_half(C,j,S,c,share,buf)
            if v>b: b=v; q=j
        if 3<=c<=most:
            inner=9.
            for x in range(c): inner=min(inner,_half(C,S[x],S,c,share,buf))
            outer=max(b,0.); z=inner-outer+bonus*np.log(c)
            if z>best or (rule==1 and inner-outer>=m0): best=z; bc=c; bi=inner; bo=outer
        if q<0 or b<low: break
        S[c]=q; c+=1; lo=min(lo,q); hi=max(hi,q)
    return S[:bc],best,bi,bo

def within(C,S): return float(np.mean([_l(C,a,b) for x,a in enumerate(S) for b in S[x+1:]]))

@njit(cache=True)
def _grid(L,at,s,dt):
    n=len(at); G=np.full((n,52),np.float32(0.)); m=215; S=np.full((n,m),np.float32(0.)); M=len(L)
    for i in range(n):
        for k in range(52):
            a=at[i]+6+k
            if a<M: G[i,k]=min(L[a],s[i])
        G[i]-=G[i].mean()
        x=np.zeros(m); ok=np.ones(m,np.bool_)
        for k in range(m):
            a=at[i]+int((.020+.002*k)/dt); e=0.
            for y in range(a,min(a+8,M)): e+=10.**(L[y]/10.)
            x[k]=10*np.log10(max(e/8,1.))
        j=i+1
        while j<n and at[j]-at[i]<int(.46/dt):
            if s[j]>=s[i]-3.:
                k=int(((at[j]-at[i])*dt-.020)/.002)
                for y in range(max(0,k-1),min(m,k+6)): ok[y]=False
            j+=1
        for k in range(m):                     # over the middle of 40 ms around
            if not ok[k]: continue
            v=x[max(0,k-20):k+21][ok[max(0,k-20):k+21]]; S[i,k]=min(max(x[k]-np.median(v),-6.),15.)
    return G,S

@njit(cache=True,fastmath=True)
def corr(A,B,lag):
    best=-1.
    for d in range(-lag,lag+1):
        u=0.;p=1e-6;q=1e-6
        for k in range(max(0,-d),min(len(A),len(A)-d)):
            a=A[k]; b=B[k+d]; u+=a*b; p+=a*a; q+=b*b
        best=max(best,u/np.sqrt(p*q))
    return best

@njit(cache=True)
def pairs2(t,s,G,S,m,far=4.5,near=.012,step=12.):
    n=len(t); A=np.zeros((n,m),np.float32); B=np.zeros((n,m),np.float32)
    for i in range(n):
        for k in range(m):
            j=i+1+k
            if j>=n or t[j]-t[i]>far: break
            if t[j]-t[i]>near and abs(s[j]-s[i])<=step: A[i,k]=corr(G[i],G[j],1); B[i,k]=corr(S[i],S[j],1)
    return A,B

def prep(z, L, lo=14.):
    k = z["s"] >= lo; z = {a: z[a][k] for a in "tswk"}; t, s, W = z["t"], z["s"].astype("f8"), z["w"].astype("f4")
    if len(t) < 3: return None
    C = pairs(t, s, W, w._pulses(W)); G, S = _grid(L.astype(np.float32) / 4., np.round(t / .00024).astype(np.int64), s, .00024); A, B = pairs2(t, s, G, S, C.shape[1]); return z, C, A
def mix(C, A, b): v = b[0] + b[1] * C + b[2] * C * C + b[3] * A; return np.where(C > 0, 1 / (1 + np.exp(-v)), 0.).astype("f4")

# finds
@njit(cache=True)
def _around(X,t,s,S):
    """for every click j within 4.5 s outside of the find: mean alikeness to the half of the members most like it. back: best before, best after (up to 2.5 s and up to 4.5 s), the three best of all, and how much of the three best of each member lies outside"""
    n=len(t); c=len(S); a=S[0]; z=S[-1]; r=np.zeros(8); buf=np.zeros(c); top=np.zeros(3); lo=a
    while lo>0 and t[a]-t[lo-1]<4.5: lo-=1
    hi=z
    while hi<n-1 and t[hi+1]-t[z]<4.5: hi+=1
    for j in range(lo,hi+1):
        mem=False; close=False
        for x in range(c):
            if S[x]==j: mem=True
            elif abs(t[S[x]]-t[j])<.02: close=True
        if mem or close: continue
        for x in range(c): buf[x]=_l(X,j,S[x])
        b=np.sort(buf); m=b[c//2:].mean()
        if t[j]<t[a]:
            if t[a]-t[j]<2.5: r[0]=max(r[0],m)
            r[2]=max(r[2],m)
        elif t[j]>t[z]:
            if t[j]-t[z]<2.5: r[1]=max(r[1],m)
            r[3]=max(r[3],m)
        else: r[4]=max(r[4],m)
        if m>top[0]: top[0]=m; top.sort()
    r[5]=top.mean()
    # the even step: does a like click stand where the next beat would be, before and after
    g=np.diff(t[S]); step=np.median(g)
    for side in range(2):
        for j in range(lo,hi+1):
            d=(t[a]-t[j]) if side==0 else (t[j]-t[z])
            if d<=.02: continue
            k=np.round(d/step)
            if 1<=k<=3 and abs(d/step-k)<.15:
                for x in range(c): buf[x]=_l(X,j,S[x])
                r[6+side]=max(r[6+side],np.sort(buf)[c//2:].mean())
    return r

@njit(cache=True)
def go(X,t,s,S,side):
    """walks outward from the find, each step .6 to 1.6 of the gap before, within 5 dB, alike to the nearest three so far; at most 30"""
    n=len(t); c=len(S); Q=np.zeros(c+31,np.int64); m=c
    for k in range(c): Q[k]=S[k] if side>0 else S[c-1-k]
    while m<c+30:
        a=Q[m-1]; g=abs(t[a]-t[Q[m-2]]); b=.4; q=-1; j=a+side
        while 0<=j<n and abs(t[j]-t[a])<=1.6*g:
            if abs(t[j]-t[a])>=.6*g and abs(s[j]-s[a])<=5.:
                v=0.
                for x in range(3): v+=_l(X,j,Q[m-1-x])/3
                if v>b: b=v; q=j
            j+=side
        if q<0: break
        Q[m]=q; m+=1
    return m-c

def find(z, C, A, X, low=.1, gap=.9, bonus=.1, slow=.45, inner=.3, share=.5):
    t, s, K = z["t"], z["s"].astype("f8"), z["k"]; O = {}; o = []; used = np.zeros(len(t), bool)
    for i in range(len(t)):
        S, b, a, u = grow3(i, t, s, X, low, gap, 10, bonus, share, 0, .1)
        if len(S): S = tuple(sorted(S)); O.setdefault(S, [b, a, u, 0])[3] += 1
    for b, a, u, v, S in sorted(((b, a, u, v, S) for S, (b, a, u, v) in O.items() if a >= inner and a - u >= 0), key=lambda r: -r[0]):
        S = np.array(S)
        if used[S].any(): continue
        used[S] = True; T = t[S]; g = np.diff(T); n = len(S); a0, b0 = np.searchsorted(t, (T[0] - .5, T[-1] + .5))
        if np.median(g) > slow: continue
        colour = float(np.median(np.maximum(K[S, 4], K[S, 5]) - np.maximum(K[S, 1], K[S, 2])))
        if colour > -7 or even(g): continue
        crowd = np.log1p(float((b0 - a0 - n) / (T[-1] - T[0] + 1))); wi = within(X, S); r = _around(X, t, s, S.astype(np.int64)); beat = [np.std(np.log(g)), np.log(np.median(g)), np.log(g.max()), np.log(g.min()), np.log(g[-1] / g[0])]
        F = [a, u, np.log(n), wi, v / n, crowd, np.ptp(s[S]) / 10, crowd * np.log(n), a * u, a * np.log(n), within(C, S), within(A, S), *beat, beat[1] ** 2, beat[0] * beat[1], max(r[0], r[1]), min(r[0], r[1]), max(r[2], r[3]), min(r[2], r[3]), r[4], r[5], max(r[6], r[7]), min(r[6], r[7]), wi - r[5]]
        o.append((S, F, float(np.median(s[S])), colour))
    return o
def even(g):
    """a step of a hunting whale, clicks missed or not"""
    best = False
    for b in g[g >= .33]: q = g / b; best |= bool(np.all(np.abs(np.log(q / np.maximum(1, np.round(q)))) < .15))
    return best
def piece(a):
    dep, rec, name, size, u, end = a; m_ = sea(dep)
    if time.time() > END: return a, None, "time"
    for n in range(5):
        try: x, t0 = m_.sound(name, size, u, min(u + LEN, end)); break
        except Exception as e: err = e; time.sleep(1 + 2 * n)
    else: return a, None, repr(err)[:90]
    x = np.array(x, "f4"); R = []; n18 = 0
    if len(x) > 5 * m_.FS and np.abs(x).max() > 0:
        w.CLICK_DB = LOW; z = w.clicks(x); n18 = int((z["s"] >= 18).sum()); pr = prep(dict(t=z["t"].astype("f8"), s=z["s"].astype("f4"), w=z["w"], k=z["k"].astype("f4")), z["L"]) if len(z["t"]) >= 3 else None; L = []; sc = w.FS / m_.FS
        if pr:
            z, C, A = pr
            for way, m in SET["ways"].items():
                X = mix(C, A, m["alike"]); mu, sd, b = (np.array(m[k]) for k in ("mean", "sd", "weights"))
                for S, F, level, colour in find(z, C, A, X): L.append((float(b[0] + ((np.array(F) - mu) / sd) @ b[1:]), S, level, colour, X))
            L.sort(key=lambda q: -q[0]); used = set()
            for s, S, level, colour, X in L:
                if not used.isdisjoint(S.tolist()): continue
                used |= set(S.tolist())
                if s > CUT: R.append([round(s, 3), (t0 + z["t"][S] * sc).round(5).tolist(), round(level, 1), round(colour, 1), sum(int(go(X, z["t"], z["s"].astype("f8"), S.astype(np.int64), side)) for side in (-1, 1))])
    return a, [u, len(x) / m_.FS, n18, R], None
def read(hours, out, seconds, procs, n=None):
    global END
    from multiprocessing import get_context
    END = time.time() + seconds; c = time.time(); out.mkdir(parents=True, exist_ok=True); H = list(csv.DictReader(open(hours)))[:n]; F = {}; J = []; got = {}; need = {}; i = 0
    for q in H:
        k = f"{q['deployment']}~{q['recording']}"
        if (out / (k + ".json")).exists(): continue
        if q["deployment"] not in F: F[q["deployment"]] = {sea(q["deployment"]).stamp(a): (a, s) for a, s, *_ in sea(q["deployment"]).recordings(q["deployment"])}
        name, size = F[q["deployment"]][q["recording"]]; end = float(sea(q["deployment"]).length(name)); us = np.arange(0, max(1, end - LAP), LEN - LAP); need[k] = (len(us), end); J += [(q["deployment"], q["recording"], name, size, float(u), end - .1) for u in us]
    print(len(H), "hours,", len(need), "to read,", len(J), "pieces", flush=True)
    with get_context("fork").Pool(procs) as P:
        for a, r, e in P.imap_unordered(piece, J, 1):
            k = f"{a[0]}~{a[1]}"; i += 1
            if r is None:
                if e != "time": print(k, a[4], e, flush=True)
                continue
            got.setdefault(k, []).append(r)
            if len(got[k]) == need[k][0]: (out / (k + ".json")).write_text(json.dumps(dict(seconds=need[k][1], pieces=sorted(got.pop(k)))))
            if i % 200 == 0: print(i, "pieces", round(time.time() - c), "s", flush=True)
    print("end", len(list(out.glob("*.json"))), "hours read", round(time.time() - c), "s")
def once(out, table):
    """the same clicks in two pieces or two finds count once; a cut from a row of more than 10 clicks goes; of two calls with the same gaps within .5 s the fainter one is an echo"""
    N = dict(finds=0, again=0, row=0, echo=0, calls=0); rows = []
    for f in sorted(out.glob("*.json")):
        d, rec = f.stem.split("~"); keep = []; real = []
        for s, T, level, colour, more in sorted((r for p in json.loads(f.read_text())["pieces"] for r in p[3]), key=lambda r: -r[0]):
            N["finds"] += 1; T = np.array(T)
            if any(abs(k[1][0] - T[0]) < 12 and (np.abs(k[1][:, None] - T[None]).min(0) < .003).sum() >= 2 for k in keep): N["again"] += 1; continue
            keep.append((s, T, level, more))
        for s, T, level, more in sorted(keep, key=lambda r: -r[2]):
            if len(T) + more > 10: N["row"] += 1; continue
            if any(len(k[1]) == len(T) and abs(k[1][0] - T[0]) < .5 and np.abs(np.diff(k[1]) - np.diff(T)).max() < .004 for k in real): N["echo"] += 1; continue
            real.append((s, T, level))
        for s, T, level in sorted(real, key=lambda r: r[1][0]): N["calls"] += 1; rows.append([d, rec, f"{T[0]:.4f}", len(T), " ".join(f"{x * 1e3:.2f}" for x in np.diff(T)), f"{s:.2f}", f"{level:.0f}"])
    with open(table, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow("deployment recording start_s clicks gaps_ms score level_db".split()); c.writerows(rows)
    print(N)
if __name__ == "__main__":
    if len(sys.argv) == 3: once(pathlib.Path(sys.argv[1]), sys.argv[2])
    else: read(sys.argv[1], pathlib.Path(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]) if sys.argv[5:] else None)
