"""T-2885. Rebuild #2612 and compare each start with two B-only controls."""
import csv
import importlib.util
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "shared-effort"
spec = importlib.util.spec_from_file_location("parent", PARENT / "run.py")
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)


def pool(t, blocked):
    gaps = np.diff(t)
    windows = np.lib.stride_tricks.sliding_window_view(gaps, 4)
    i = np.flatnonzero(windows.min(axis=1) > .198)
    i = i[i > 0]
    free = np.searchsorted(blocked, t[i]-120) == np.searchsorted(blocked, t[i]+120, "right")
    return i[free]


def features(series, a, t, i, wait):
    ta, za, _, ma, _, _ = series[a]
    tb, z, f, mb, _, _ = series[1-a]
    onset = t[i]
    k = tb.searchsorted(onset+wait)
    h = tb.searchsorted(onset-3)-2
    j = ta.searchsorted(tb[h], "right")-1
    ok = (k < len(tb)) & (h >= 1) & (j >= 0) & (tb[h]-ta[j] < 60)
    pos = np.flatnonzero(ok)
    pos = pos[t[i[pos]+4] < tb[k[pos]]]
    i, h, k, j = i[pos], h[pos], k[pos], j[pos]
    p = np.median(np.diff(t[i[:, None]+np.arange(4)]), axis=1)
    g = np.log((t[i]-t[i-1])/p)
    v = z[h]-z[h-1]
    return dict(i=i, k=k, h=h, t=t[i], base=mb[h] & mb[h-1] & ma[j],
                sign=np.sign(v), z=z[h], v=v, a=za[j], f=f[h], P=f[h]-f[h-1],
                pace=np.log(p), lag=tb[k]-t[i], g=g)


SCALE = dict(z=100, v=20, a=200, f=2, P=2, pace=.2, lag=30, g=1)


def choose(r, candidates, broken):
    c = candidates
    dt = abs(c['t']-r['t'])
    ok = (dt <= 3600) & (r['base'] == c['base']) & (r['sign'] == c['sign'])
    if broken:
        ok &= (abs(c['g']) > .2) & (np.sign(c['g']) == np.sign(r['g']))
    else:
        ok &= abs(c['g']) < .1
    index = np.flatnonzero(ok)
    if not len(index):
        return None
    cost = sum(abs(c[key]-r[key])/s for key, s in SCALE.items() if broken or key != 'g')
    w = index[np.lexsort((c['t'][index], dt[index], cost[index]))[0]]
    return {key: val[w] for key, val in c.items()}


def describe(series, a, r):
    _, _, f, _, ids, surface = series[1-a]
    h, k = r['h'], r['k']
    d = f[k]-f[h]
    return dict(ref=ids[h], row=ids[k], D=int(d), P=int(r['P']),
                gain=int(abs(d)-abs(f[k]-max(0, f[h]-1))),
                submerged=int(not surface[h-1:k+1].any()))


def summary(name, rows):
    if not rows:
        print(name, "empty")
        return
    print(name, len(rows), "mean real minus break",
          round(np.mean([r['D']-r['b_D'] for r in rows]), 4))


def main():
    x, y, series = parent.read(*sys.argv[1:])
    _, pairs = parent.templates(x, y)
    runs = parent.groups(x, y, pairs)
    selected, audit = parent.select(series, x, y, pairs, runs)
    print("selection", {v: list(audit.values()).count(v) for v in set(audit.values())})
    with (PARENT / "cases.csv").open() as f:
        ids = [(int(r['run']), r['A'], int(r['B_row'])) for r in csv.DictReader(f)]
    assert len(runs) == 50 and len(ids) == 26
    assert ids == [(r['run'], 'ab'[r['sender']], r['row']) for r in selected]
    marks = [x+parent.ORIGIN, y+parent.ORIGIN]
    pools = [pool(t, np.unique([t[p[b]+j] for p in pairs for j in range(5)]))
             for b, t in enumerate(marks)]
    rows = []
    block, last = 0, -np.inf
    for event in selected:
        a, n = event['sender'], event['run']
        b = 1-a
        run = runs[n-1]
        i = run[0][b]
        t = marks[b]
        wait = max(marks[l][run[11][l]] for l in (0, 1))+10-t[i]
        r = {key: val.item() for key, val in
             features(series, a, t, np.array([i]), wait).items()}
        assert r['k'] == event['k'] and abs(r['g']) > .2
        block += int(event['issue']-last > 600)
        last = event['issue']
        row = dict(run=n, A='ab'[a], block=block, first=event['first'],
                   longer=int(r['g'] > 0), **describe(series, a, r))
        eligible = pools[b][abs(t[pools[b]]-t[i]) <= 3600]
        c = features(series, a, t, eligible, wait)
        for tag in ('b_', 'c_'):
            match = choose(r, c, tag == 'b_')
            if match is None:
                continue
            row.update({tag+key: v for key, v in describe(series, a, match).items()})
            if tag == 'b_':
                row['close'] = int(abs(match['g']-r['g']) <= 1 and
                                   abs(match['pace']-r['pace']) <= np.log(1.5))
            for key in SCALE:
                row[tag+'diff_'+key] = round(abs(match[key]-r[key]), 6)
        rows.append(row)
    with (HERE / 'cases.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in rows for k in r),
                                lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    complete = [r for r in rows if 'b_D' in r and 'c_D' in r]
    if not complete:
        print("No complete triplets")
        return
    for tag in ('', 'b_', 'c_'):
        def col(key):
            return np.array([r[tag+key] for r in complete])
        d = col('D')
        print(tag or 'real', len(set(col('row'))), "distinct, D P gain",
              *[round(np.mean(col(k)), 5) for k in ('D', 'P', 'gain')],
              "falls ties rises", [sum(d < 0), sum(d == 0), sum(d > 0)])
        if tag:
            print("median abs differences", dict(zip(SCALE, [
                float(np.median(col('diff_'+key))) for key in SCALE])))
    summary("all", complete)
    for name in ['a', 'b']:
        summary('from '+name, [r for r in complete if r['A'] == name])
    for key in ['first', 'close', 'longer']:
        summary(key, [r for r in complete if r[key]])
    summary('submerged', [r for r in complete if r['submerged'] and
                           r['b_submerged'] and r['c_submerged']])
    blocks = set(r['block'] for r in complete)
    if len(blocks) > 1:
        omit = [np.mean([r['D']-r['b_D'] for r in complete if r['block'] != v])
                for v in blocks]
        print(len(blocks), 'blocks, omissions', min(omit), max(omit))


if __name__ == '__main__':
    main()
