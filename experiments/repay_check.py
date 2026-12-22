"""Recount the trials directly from the XLSX XML, independently of openpyxl."""
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from statistics import mean
import sys
import math
import xml.etree.ElementTree as ET
import zipfile


def workbook(path):
    with zipfile.ZipFile(path) as z:
        strings = [''.join(v.itertext()) for v in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        rows = ET.fromstring(z.read('xl/worksheets/sheet2.xml')).find('{*}sheetData')
    meta, times = {}, defaultdict(list)
    for row in list(rows)[1:]:
        i = int(row.get('r'))
        r = {}
        for cell in row:
            v = cell.findtext('{*}v')
            if v:
                r[cell.get('r')[0]] = strings[int(v)] if cell.get('t')=='s' else Decimal(v)
        if 'F' in r:
            g = i
            date = (datetime(1899,12,30)+timedelta(days=int(r['C']))).strftime('%Y%m%d')
            meta[g] = (date, r.get('A'), round(r.get('B',0)*86400), r.get('D'), r.get('E'))
        if 'H' in r:
            times[g].append((round(r['H']*10**6),i))
    return meta, times


def period(h):
    dt = [h[j][0]-h[j-1][0] for j in (1, 2, 3)]
    p = sum(dt)-max(dt)-min(dt)
    if all(250000 <= u <= 1400000 and 5*abs(u-p) <= p for u in dt):
        return p


def recount(meta, times, late):
    for b, key in meta.items():
        if not all(key) or (key[0] >= '20240401') != late:
            continue
        tracks = [a for a in times if meta[a] == key and a != b]
        for j in range(3, len(times[b])):
            t = times[b][j][0]
            cut = t+20000
            hb = times[b][j-3:j+1]
            p = period(hb)
            if not p or t+3000000 > key[2]*10**6 or any(t < v <= cut for v, _ in times[b]):
                continue
            candidates = []
            for a in tracks:
                u = [r for r in times[a] if r[0] <= t][-4:]
                if len(u) != 4 or any(t < v <= cut for v, _ in times[a]):
                    continue
                q = period(u)
                if not q or not 5000 <= t-u[-1][0] <= q:
                    continue
                delta = [i-k for i, _ in u for k, _ in hb]
                if any(-2000 <= d <= 2000 for d in delta):
                    continue
                if any(sum(d <= x <= d+5000 for x in delta) >= 3 for d in delta):
                    continue
                candidates.append((u[-1][0], a, u, q))
            if not candidates:
                continue
            candidates.sort()
            if len(candidates) > 1 and candidates[-1][0] == candidates[-2][0]:
                continue
            z, a, h, q = candidates[-1]
            last = t-hb[-2][0]
            out = times[b][j+1:j+3]
            y = out[0][0]-t if out else -1
            w = out[1][0]-out[0][0] if len(out) == 2 else -1
            status = 'ok'
            if len(out) != 2:
                status = 'missing'
            elif not (150000 <= y <= 1500000 and 150000 <= w <= 1500000):
                status = 'outside'
            elif any(abs(x-v) <= 2000 for g in tracks for x, _ in times[g] for v, _ in out):
                status = 'disputed'
            lines = [i for _, i in h+hb+out]+[-1]*(2-len(out))
            yield key[0], [a, b]+lines, status, (p, last, q, t-z, y, w)


def measure(values):
    p, last, q, age, y, w = values

    def phase(c):
        return 10000*math.sin(math.tau*((age+c) % q)/q)

    def loss(c, shift):
        return (abs(y-(c+shift))+abs(w-(c-shift)))/2000

    def best(c, low, high):
        return min(loss(c, x) for x in (low, high, y-c, c-w) if low <= x <= high)

    x = phase(last)
    low = -10000 if x < -1e-7 else 0
    high = 10000 if x > 1e-7 else 0
    return (loss(last, 0), loss(last, x), loss(p, 0), loss(p, phase(p)),
            best(last, -2e6, 2e6), best(last, -10000, 10000),
            best(p, -2e6, 2e6), best(p, -10000, 10000), best(last, low, high),
            min(y, w) >= last+10000 or max(y, w) <= last-10000, x, y-last, last-w)


def fit(rows):
    # Optimize a single scalar in hindsight with equal weights across dates.
    points = []
    for group in rows.values():
        for r in group:
            x, a, b = r[-3:]
            if abs(x) > 1e-7:
                points.extend((v/x, abs(x)/len(group)) for v in (a, b))
    half = sum(w for _, w in points)/2
    alpha = 0.
    for k, w in sorted(points):
        half -= w
        if half <= 0:
            alpha = max(0., min(1., k))
            break
    # Loss and all exact-hit kinks, independently of the median selection.
    def cost(z):
        return sum(sum(abs(t-z*r[-3]) for r in g for t in r[-2:])/len(g)
                   for g in rows.values()) / (2000*len(rows))
    answer = min(map(cost, [0., 1.]+[v for v, _ in points if 0 < v < 1]))
    assert abs(cost(alpha)-answer) < 1e-8
    print('amplitude', alpha, cost(alpha), cost(0)-answer)


def check(folder, log, late):
    meta, times = workbook(folder/'peerj-13-19614-s011.xlsx')
    got, results, days = {}, {}, defaultdict(list)
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0] == 'trial':
            seq = list(map(int, p[2:14]))
            assert seq[9] not in got
            got[seq[9]] = p[1], seq, p[14], tuple(map(int, p[15:21]))
        if p[0] == 'score' and p[1].isdigit():
            results[p[1]] = list(map(float, p[7:]))
    print('issued', len(got))
    for day, ids, state, values in recount(meta, times, late):
        assert got.pop(ids[9]) == (day, ids, state, values)
        if state == 'ok':
            days[day].append(measure(values))
    assert not got and days.keys() == results.keys()
    for day, group in sorted(days.items()):
        avg = [mean(row[j] for row in group) for j in range(9)]
        for actual, j in zip(avg, [0, 1, 2, 3, 7, 8, 9, 10]):
            assert abs(actual-results[day][j]) < 1e-8
        print('independent', day, len(group), sum(row[9] for row in group), *avg)
    if days:
        fit(days)


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]), '--april' in sys.argv)
