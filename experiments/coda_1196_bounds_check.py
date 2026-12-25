"""Independent T-1196 clock sensitivity. Use the original GMT reader and check every open delay interval."""
from bisect import bisect_right
from math import isfinite
from pathlib import Path
import runpy
import sys

WINDOW = 90000
SITES = {'182': (62236000, 108052000), '186': (83338000, 128792000)}


def rebuild(data, date, shift):
    lo, hi = SITES[date]
    warnings = []
    for side in ('a', 'b'):
        a = date+side
        b = date+('b' if side == 'a' else 'a')
        da = 1000*shift if a.endswith('b') else 0
        db = 1000*shift-da
        track = data[b]
        starts = [r[0]+db for r in track]
        for start, finish, label, _, depth, pitch in data[a]:
            if label != 'RC' or start+da < lo or not isfinite(depth+pitch):
                continue
            end_a = finish+da
            s = ((end_a-1)//15000)*15000
            if s+15000 > hi or s < start+da+5000:
                continue
            index = bisect_right(starts,s)-1
            if index < 0 or not lo <= starts[index] <= s-5000:
                continue
            _, finish_b, kind, row, z, p = track[index]
            end_b = finish_b+db
            if kind != 'RC' or end_b <= s or not isfinite(z+p):
                continue
            if end_b > hi:
                state = 'ongoing'
            elif index+1 < len(track) and starts[index+1] <= hi:
                state = ('direct' if track[index+1][2]=='BUZZ' and
                         starts[index+1] <= end_b+1000 else 'other')
            else:
                state = 'unknown' if end_b+1000 > hi else 'other'
            warnings.append((s,b,row,state,end_b-end_a,hi-end_a))
    return sorted(warnings)


def points(row, limit):
    # All conditions are constant on each open interval between adjacent points.
    _, _, _, state, gap, edge = row
    if state == 'other':
        return set()
    cuts = (edge-WINDOW, edge) if state == 'ongoing' else (gap-WINDOW, gap, gap+WINDOW)
    return {cut for cut in cuts if 0 <= cut <= limit}


def candidates(cuts, limit):
    # Twice the delay in ms. Include the exact endpoints and every midpoint.
    p = sorted(cuts | {0,limit})
    return sorted([2*t for t in p] + [u+v for u,v in zip(p,p[1:])])


def limits(row, delay2):
    _, _, _, state, gap, edge = row
    if state == 'other':
        return 0,0,0,0
    if state == 'ongoing':
        # Every switch time in (hi,+infinity) is unresolved.
        return 0,int(delay2>2*edge),0,int(delay2+2*WINDOW>2*edge)
    x = 2*gap-delay2
    pre = int(-2*WINDOW < x <= 0)
    post = int(0 < x <= 2*WINDOW)
    if state == 'unknown':
        return 0,pre,0,post
    return pre,pre,post,post


def variable(rows, limit):
    summaries = []
    for row in rows:
        choices = candidates(points(row,limit),limit)
        vals = [limits(row,t) for t in choices]
        summaries.append(tuple((min if i%2==0 else max)(v) for i,v in enumerate(zip(*vals))))
    return tuple(map(sum,zip(*summaries)))


def common(samples, name, shift):
    cuts = {cut for group in samples for row in group for cut in points(row,38000)}
    records = []
    previous = None
    n, m = map(len, samples)
    for dt in candidates(cuts,38000):
        x,y = [tuple(map(sum,zip(*(limits(r,dt) for r in group)))) for group in samples]
        low,high = m*x[2]-n*y[3], m*x[3]-n*y[2]
        records.append((dt,low,high))
        current = int(low > 0)-int(high < 0)
        if current != previous:
            print("order",shift,name,dt//2 if dt%2 == 0 else dt/2,current,*x[2:],*y[2:])
            previous = current
    lo = min(records,key=lambda r:r[1])
    hi = max(records,key=lambda r:r[2])
    assert lo[0]%2 == hi[0]%2 == 0
    print("common",shift,name,lo[1],hi[2],n*m,lo[0]//2,hi[0]//2)


def main():
    reader = Path(__file__).with_name("coda_1196_check.py")
    data = runpy.run_path(str(reader))["tracks"](Path(sys.argv[1]))
    for shift in (0,-2,2):
        all_rows = [rebuild(data,date,shift) for date in SITES]
        first = [list({r[1:3]:r for r in reversed(rows)}.values()) for rows in all_rows]
        for name,samples in [("first",first),("all",all_rows)]:
            for date,rows in zip(SITES,samples):
                for limit in ([30000,38000] if date == "182" else [38000]):
                    print("free",shift*1000,name,date,limit,len(rows),*variable(rows,limit))
            common(samples,name,shift*1000)


if __name__ == "__main__":
    main()
