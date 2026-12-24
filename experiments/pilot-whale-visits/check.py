#!/usr/bin/env python3
"""A second program for the planned score, written from the text of plan.md and sharing no code with arrivals.py. Standard library only.
  python3 -I check.py VISITORS_ZIP SPERM_ZIP"""
import sys, zipfile, random
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from collections import defaultdict
bins = lambda s: round(datetime.fromisoformat(s[:19]).replace(tzinfo=timezone.utc).timestamp() / 300)
secs = lambda s: datetime.fromisoformat(s[:19]).replace(tzinfo=timezone.utc).timestamp()


def main():
    sperm = {}; pilot = defaultdict(int); effort = []
    z = zipfile.ZipFile(sys.argv[2])
    for n in z.namelist():
        if n.startswith('MC_Sperm'):
            for d in ET.fromstring(z.read(n)).iter('Detection'):
                e = float(next(x.text for x in d.iter() if x.tag.endswith('Bin_Effort_sec')))
                if e >= 299: sperm[bins(d.find('Start').text)] = float(d.find('Count').text) > 0
    z = zipfile.ZipFile(sys.argv[1])
    for n in z.namelist():
        if 'Gmsp_MC_' in n:
            r = ET.fromstring(z.read(n)); e = r.find('Effort'); effort.append((secs(e.find('Start').text), secs(e.find('End').text)))
            for d in r.iter('Detection'): pilot[bins(d.find('Start').text)] += int(d.find('Count').text)
    dep = {}
    for i, (a, b) in enumerate(sorted(effort)):
        k = int(a // 300)
        while k * 300 < b:
            if k * 300 >= a and (k + 1) * 300 <= b: dep[k] = i
            k += 1
    sperm = {k: x for k, x in sperm.items() if k in dep}
    hits = sorted(pilot); V = [[hits[0]]]
    for k in hits[1:]:
        if k - V[-1][-1] > 36: V.append([])
        V[-1].append(k)
    V = [(v[0], v[-1]) for v in V if len(v) >= 2 and v[-1] - v[0] < 72]; hits = set(hits)

    def share(ks):
        x = [sperm[k] for k in ks if k in sperm]; return sum(x) / len(x) if len(x) >= .75 * len(ks) else None

    def cls(first, d):
        a, b = share([first - d * i for i in range(1, 13)]), share([first - d * i for i in range(13, 25)])
        return None if a is None or b is None else tuple(0 if x == 0 else 1 if x <= .5 else 2 for x in (a, b))

    def after(last, d): return share([last + d * i for i in range(4, 28)])
    for d, name in ((1, 'forward'), (-1, 'mirror')):
        rows = []; why = defaultdict(int)
        for a, b in V:
            first, last = (a, b) if d > 0 else (b, a); c, o = cls(first, d), after(last, d)
            if c is None or o is None: why['not recorded'] += 1; continue
            if c == (0, 0): why['no sperm whale'] += 1; continue
            cand = []
            for day in range(-30, 31):
                if abs(day) < 2: continue
                for sh in range(-12, 13, 2):
                    m = day * 288 + sh; x, y = first + m, last + m; lo, hi = min(x, y) - 36, max(x, y) + 36
                    if dep.get(lo) is None or dep.get(lo) != dep.get(hi) or dep.get(x) != dep.get(first): continue
                    cx = cls(x, d)
                    if cx is None or cx == (0, 0) or cx[0] != c[0] or any(k in hits for k in range(lo, hi + 1)): continue
                    q = after(y, d)
                    if q is not None: cand.append((day, cx == c, q))
            for full in (True, False):
                use = [t for t in cand if t[1] or not full]
                if len({t[0] for t in use}) >= 5: rows.append((a // 2016, o, sum(t[2] for t in use) / len(use))); break
            else: why['too few comparison days'] += 1
        wk = defaultdict(lambda: [0, 0])
        for w, o, e in rows: wk[w][0] += o; wk[w][1] += e
        W = list(wk.values()); rnd = random.Random(5); B = []
        for _ in range(4000):
            s = [rnd.choice(W) for _ in W]; B.append(1 - sum(x[0] for x in s) / sum(x[1] for x in s))
        B.sort(); print(f'{name}: visits {len(rows)}, weeks {len(W)}, left out {dict(why)}, missing {1 - sum(r[1] for r in rows) / sum(r[2] for r in rows):+.4f} ({B[100]:+.3f} to {B[3899]:+.3f})', flush=True)


if __name__ == '__main__': main()
