"""Enumerate independently, then check the saved feature table with a second solver."""
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import median

import duckdb
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources

HZ = 16000
R3, R6, R15 = 2*np.sin(np.radians([1.5, 3, 7.5]))


def catalogue(path, selected):
    sql = """
        with peaks as (
          select recording, file_row_number as id, round_even(second::double*16000,0)::bigint as t,
                 round_even(x::double,3) as i, round_even(y::double,3) as j,
                 round_even(up::double,3) as k, round_even(bearing::double*10,0)::int as az,
                 (round_even(loud::double,1)>11.8 and round_even(alike::double,2)>.4
                  and round_even(khz::double,2)<4.6) as quality
          from read_parquet(?, file_row_number=true)
          where recording in (select unnest(?))
        )
        select *, sqrt(i*i+j*j+k*k) as len from peaks order by recording, t, id
    """
    with duckdb.connect() as db:
        data = db.execute(sql, [str(path), sorted(selected)]).fetchnumpy()
    stamps = data["recording"]
    vectors = np.array([data[a] for a in "ijk"]).T / np.maximum(data["len"], 1e-12)[:,None]
    cols = np.array([data[k] for k in ("id","t","az")]).T
    return stamps, cols, vectors, data["len"], data["quality"]


def directions(points, ids, time, az, n):
    tree = cKDTree(points[:n])
    amount = tree.query_ball_point(points[:n], R3, return_length=True)
    blocked, found = set(), []
    for s in np.argsort(-amount, kind="stable"):
        if amount[s] < 12:
            break
        if s in blocked:
            continue
        core = points[tree.query_ball_point(points[s], R3)]
        mid = np.median(core, axis=0)
        mid /= np.linalg.norm(mid)
        blocked.update(tree.query_ball_point(mid, R6))
        if any(np.linalg.norm(d[0] - mid) <= R6 for d in found):
            continue
        hits = np.where(np.linalg.norm(points - mid, axis=1) < R3)[0]
        keep = [r for q,r in enumerate(hits) if q == 0 or time[r]-time[hits[q-1]] > 1920]
        history = [time[k] for k in keep if k < n]
        if len(history) < 12:
            continue
        gaps = [b-a for a,b in zip(history,history[1:])]
        m = median(gaps)
        jitter = [abs(a-b) for a,b in zip(gaps,gaps[1:])
                  if 7*m < 10*min(a,b) and 10*max(a,b) < 13*m]
        if (5600 <= m <= 19200 and len(jitter) >= 5 and .005*m <= median(jitter) < .1*m):
            found.append((mid, az[s], gaps, time[keep].tolist(), ids[keep].tolist()))
    return found


def independent(a,b):
    if np.linalg.norm(a[0]-b[0]) < R15 or abs((a[1]-b[1]+1800)%3600-1800) < 150:
        return False
    x,y = np.array(a[2]),np.array(b[2])
    same = abs(x[:,None]-y) <= 24
    for shift in range(12-len(x), len(y)-11):
        hits = np.flatnonzero(same.diagonal(shift))
        if np.any(hits[9:] - hits[:-9] < 12):
            return False
    return True


def scan(raw, start, duration, histories=None):
    all_marks, all_v, lengths, ok = raw
    all_t = all_marks[:,1] - start*HZ
    a, v, size, t = all_marks[ok], all_v[ok], lengths[ok], all_t[ok]
    for h in range(30, duration-12, 10):
        first, cut, end = np.searchsorted(t, HZ*np.array([h-30,h,h+13]))
        if cut-first < 24:
            continue
        eligible = np.where((.88 < size[first:end]) & (size[first:end] < 1.12))[0] + first
        n = bisect_left(eligible, cut)
        if not (24 <= n <= 600 and n*10 >= (cut-first)*7):
            continue
        dirs = directions(v[eligible], a[eligible,0], t[eligible], a[eligible,2], n)
        if histories is not None:
            histories[h] = dirs
        for B in dirs:
            others = [A[3] for A in dirs if independent(B,A)]
            stamps, ids = B[3:]
            for i,b in enumerate(stamps):
                if not HZ*h <= b < HZ*(h+10):
                    continue
                gaps = [stamps[j]-stamps[j-1] for j in range(i-4, i+1)]
                p = sorted(gaps)[2]
                if min(gaps)<5600 or max(gaps)>19200 or any(abs(g-p)*5>p for g in gaps):
                    continue
                g = stamps[i+1]-b if i+1 < len(stamps) else None
                if g is not None and g*5 < 8*p:
                    continue
                peers = [s for s in others
                         if bisect_right(s,b) - bisect_left(s,b-5*HZ) >= 3
                         and s[bisect_right(s,b)-1] >= b-2*HZ]
                if not peers:
                    continue
                at = [q-b-p for s in peers for q in s if q*5 < 5*b+8*p]
                flags = [int(any(abs(x-d)<=512 for x in at)) for d in (0,-1600,1600)]
                outcome = int(g is not None and 9*p <= 5*g <= 11*p)
                lo, hi = bisect_left(all_t,b+p-512), bisect_right(all_t,b+p+512)
                distance = np.linalg.norm(all_v[lo:hi]-B[0], axis=1)
                yield (int(ids[i]), int(p), *flags, outcome, -1 if g is None else int(g),
                       int(hi>lo), int(any(distance<R6)), int(any(distance>=R6)))


def match(a,b,h):
    """Alternative link calculation using ordered time pairs and explicit votes."""
    shifts = [y-x for x in a[3] if x<h*HZ for y in b[3] if y<h*HZ and abs(y-x)<32000]
    if len(shifts)<9:
        return None
    order = sorted(shifts)
    votes = {d:bisect_left(order,d+256)-bisect_left(order,d) for d in order}
    peak = max(votes, key=votes.get)
    rival = max((n for d,n in votes.items() if abs(peak-d)>1600), default=0)
    if votes[peak] >= max(9,1.5*rival):
        return median([d for d in shifts if peak <= d < peak+256][-5:])


def check_links(cache, audit):
    by_block = defaultdict(list)
    for r in audit:
        by_block[r["unit"],r["stamp"],int(r["h"])].append(r)
    checked = found = 0
    for (unit,stamp,h), rows in by_block.items():
        local, peer = cache[unit,stamp]
        remote = cache[peer.unit,peer.stamp][0].get(h,[])
        here = local[h]
        table = [[match(a,b,h) for b in remote] for a in here]
        for r in rows:
            def verify(condition):
                if not condition:
                    raise ValueError((unit,stamp,h,r["anchor"]))
            checked += 1
            i, = (i for i,d in enumerate(here) if int(r["anchor"]) in d[4])
            links = [j for j,v in enumerate(table[i]) if v is not None]
            linked = len(links)==1 and sum(s[links[0]] is not None for s in table)==1
            verify(int(r["linked"]) == linked and r["other"] == peer.stamp)
            if linked:
                found += 1
                j, = links
                lag = table[i][j]
                verify(lag == int(r["lag"]))
                b, p = int(r["b"]), int(r["p"])
                for field, offset in (("first",0),("before",-1600),("after",1600),
                                      ("minus",-128),("plus",128),("anchor_seen",-p)):
                    tolerance = 128 if field == "anchor_seen" else 512
                    times = remote[j][3]
                    n = sum(abs(t-b-p-lag-offset)<=tolerance for t in times)
                    verify(n == int(r[field]))
    print(checked, "witness searches agree including", found, "mutual B links")


def recount(folder, split, pairs, rows):
    want = defaultdict(set)
    cache = {}
    for r in rows:
        key = r["unit"], r["stamp"]
        w = tuple(int(r[k]) for k in ("anchor","p","C","early","late","y","gap","G","near","rest"))
        if w in want[key]:
            raise ValueError(f"Repeated anchor {key} {w}")
        want[key].add(w)
    for unit in sources.UNITS:
        selected = {v.stamp:v for v,s in split.items() if s in ("train","test","audit") and v.unit == unit}
        column, *data = catalogue(folder/(unit+".parquet"), selected)
        total = 0
        for key,v in sorted(selected.items()):
            lo,hi = bisect_left(column,key), bisect_right(column,key)
            start, end = v.start, v.end
            windows = None
            if v in pairs:
                start, end = max(start, pairs[v].start), min(end, pairs[v].end)
                windows = {}
                cache[unit,key] = windows,pairs[v]
            have = list(scan([a[lo:hi] for a in data], start-v.start, end-start, windows))
            expected = want.pop((unit,key),set())
            if set(have) != expected or len(have) != len(expected):
                raise ValueError((unit,key,len(have),len(expected),list(set(have)^expected)[:3]))
            total += len(have)
        print(unit, total, "anchors, gates, near/rest and grades agree", flush=True)
    if want:
        raise ValueError("Unexpected view")
    check_links(cache, [r for r in rows if "linked" in r])

def fit_check(train,test):
    """Solve the score equations directly for each model, using the private feature table."""
    own = "period recent spread level change angle prior_size overdue fraction"
    hist = own + " sav wil density active activity strength nearest projected"
    models = dict(B=own, H=hist, C=hist+" C", early=hist+" early",
                  late=hist+" late", G=hist+" G", GC=hist+" G C", near=hist+" near",
                  rest=hist+" rest", both=hist+" near rest", both_C=hist+" near rest C")
    def cols(rows, names):
        return np.array([[float(r[k]) for k in names.split()] for r in rows])

    for label, fields in models.items():
        x, z = cols(train, fields), cols(test, fields)
        avg = x.mean(axis=0)
        scale = np.linalg.norm(x - avg, axis=0) / np.sqrt(len(x))
        scale[np.ptp(x, axis=0)==0] = 1
        x, z = (np.c_[np.ones(len(a)), (a-avg)/scale] for a in (x,z))
        y = cols(train, "y").ravel()

        def equations(w):
            return (expit(x @ w)-y) @ x + 10*np.r_[0.,w[1:]]

        sol = least_squares(equations, np.zeros(x.shape[1]), xtol=1e-13)
        p = expit(z @ sol.x)
        if np.max(abs(sol.fun)) > 1e-5:
            raise ValueError(f"{label} score mismatch")
        status = "alternative fit"
        if "prob_"+label in test[0]:
            saved = cols(test, "prob_" + label).ravel()
            if np.max(abs(saved-p)) > 1e-7:
                raise ValueError(f"{label} probability mismatch")
            status = "probabilities agree within 1e-7"
        err = np.mean((p-cols(test,"y").ravel())**2)
        print(f"{label} Brier {err:.9f}", status)


def check(folder):
    sources.verify(folder)
    status, _, partners = sources.inventory(folder)
    def table(name):
        with (folder / (name+"-diagnostic.csv")).open() as f:
            rows = list(csv.DictReader(f))
        with (folder / (name+".csv")).open() as f:
            for r, d in zip(csv.DictReader(f), rows, strict=True):
                if not r.items() <= d.items():
                    raise ValueError("Primary table changed")
        return rows

    train, test, audit = map(table, ("train","test","audit"))
    fit_check(train,test)
    recount(folder, status, partners, train+test+audit)
    print("PASS")


if __name__ == "__main__":
    check(sources.external(sys.argv[1]))
