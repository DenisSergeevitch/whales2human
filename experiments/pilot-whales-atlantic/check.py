#!/usr/bin/env python3
"""Second count with plain loops, written from the text of plan.md. Shares no code with atlantic.py. Only the standard library.

  python3 -I check.py TABLES [DAYS]     DAYS: move the pilot whale table by so many days (a made-up set, for testing this program)
"""
import csv, datetime, os, random, sys

T0 = datetime.datetime(2016, 5, 1); CHANGE = {'NFC': (2018, 6, 2, 16, 15), 'HAT': (2018, 12, 14, 14, 40), 'BP': (2018, 6, 28, 13, 10), 'JAX': (2017, 6, 25, 19, 25)}


def column(folder, name):
    with open(os.path.join(folder, name + '_5minBin.csv'), newline='') as f:
        r = csv.reader(f); h = [x.replace('WAT_', '') for x in next(r)[1:]]; out = {x: [] for x in h}
        for row in r:
            for x, y in zip(h, row[1:]): out[x].append(None if y in ('', 'NaN') else float(y))
    return out


def level(p):
    if len([x for x in p if x is not None]) < 9: return None
    k = [x for x in p if x is not None]; s = sum(x > 0 for x in k) / len(k); return 0 if s == 0 else 1 if s <= .5 else 2


def half(sperm, pilot, dep, flip):
    """visits scored in one direction of time: list of (first piece, seen, expected), and reasons for leaving out"""
    if flip: sperm, pilot, dep = sperm[::-1], pilot[::-1], dep[::-1]
    n = len(sperm); hits = [i for i in range(n) if pilot[i]]; groups = []
    for i in hits:
        if groups and i - groups[-1][-1] <= 36: groups[-1].append(i)
        else: groups.append([i])
    use = [(g[0], g[-1]) for g in groups if len(g) >= 2 and g[-1] - g[0] < 72]; near = [0] * (n + 1)
    for i in range(n): near[i + 1] = near[i] + pilot[i]
    def start(i): return None if i < 24 else (level(sperm[i - 12:i]), level(sperm[i - 24:i - 12]))
    def share(i):
        k = [x for x in sperm[i + 4:i + 28] if x is not None]; return sum(x > 0 for x in k) / len(k) if len(k) >= 18 else None
    out, why = [], {}
    for a, b in use:
        s, seen = start(a), share(b)
        if s is None or None in s or seen is None: why['not recorded'] = why.get('not recorded', 0) + 1; continue
        if s == (0, 0): why['no sperm whale'] = why.get('no sperm whale', 0) + 1; continue
        cand = []
        for day in range(-30, 31):
            if abs(day) < 2: continue
            for m in range(-12, 13, 2):
                i = a + 288 * day + m; j = i + b - a
                if i < 24 or j + 28 >= n: continue
                lo, hi = max(i - 36, 0), min(j + 36, n - 1)
                if dep[i] != dep[a] or dep[lo] != dep[hi] or not dep[lo] or near[hi + 1] - near[lo]: continue
                t, e = start(i), share(j)
                if None in t or t == (0, 0) or e is None: continue
                cand.append((day, t, e))
        for ok in ([c for c in cand if c[1] == s], [c for c in cand if c[1][0] == s[0]]):
            if len({c[0] for c in ok}) >= 5: out.append((a if not flip else n - 1 - a, seen, sum(c[2] for c in ok) / len(ok))); break
        else: why['too few days'] = why.get('too few days', 0) + 1
    return out, why


def main():
    folder = sys.argv[1]; move = 288 * int(sys.argv[2]) if len(sys.argv) > 2 else 0; S, P = column(folder, 'SpermWhale'), column(folder, 'ShortFinnedPilotWhale'); rest = [column(folder, x) for x in ('ShortBeakedCommonDolphin', 'RissoGg1', 'RissoGg2')]
    tot = {}; weeks = {}
    for site in S:
        n = len(S[site]); ok = [all(t[site][i] is not None for t in [S, P] + rest) for i in range(n)]; dep = [0] * n; k = 0; last = None
        change = (datetime.datetime(*CHANGE[site]) - T0).total_seconds() / 300 if site in CHANGE else None
        for i in range(n):
            if not ok[i]: continue
            if last is None or i - last - 1 >= 4 or i == change: k += 1
            dep[i] = k; last = i
        sp = [S[site][i] if ok[i] else None for i in range(n)]; pi = [bool(ok[i] and (P[site][(i - move) % n] or 0) > 0) for i in range(n)]
        for flip in (False, True):
            r, why = half(sp, pi, dep, flip); a, b = sum(x[1] for x in r), sum(x[2] for x in r); print(f'{site} {"mirror" if flip else "after"}: scored {len(r)}, {why}, seen {a:.3f}, expected {b:.3f}', flush=True); t = tot.setdefault(flip, [0, 0, 0]); t[0] += len(r); t[1] += a; t[2] += b
            for x in r: w = weeks.setdefault(x[0] // 2016, [0, 0, 0, 0]); w[2 * flip] += x[1]; w[2 * flip + 1] += x[2]
    f, m = 1 - tot[False][1] / tot[False][2], 1 - tot[True][1] / tot[True][2]; rnd = random.Random(9); W = list(weeks.values()); X, Y = [], []
    for _ in range(2000): q = [sum(z) for z in zip(*rnd.choices(W, k=len(W)))]; X.append(1 - q[0] / q[1]); Y.append(1 - q[0] / q[1] - 1 + q[2] / q[3])
    X.sort(); Y.sort(); print(f'after: {tot[False][0]} visits, missing {f:+.4f} ({X[50]:+.3f} to {X[1949]:+.3f}); mirror: {tot[True][0]} visits, missing {m:+.4f}; difference {f - m:+.4f}, 5 and 95% points {Y[100]:+.3f} {Y[1899]:+.3f}')


if __name__ == '__main__': main()
