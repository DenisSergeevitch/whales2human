#!/usr/bin/env python3
"""After the score, asked for by @solucas1 in the review of #2628: how far could the listed calls move the slope?

  python3 -I drop.py FILE.xlsx        Needs numpy. No random numbers.

A. In each dolphin we drop pieces, taking those that support the slope most, and run the published recipe on the rest.
   A1 as many pieces as the dolphin has listed calls. A2 as many as fit into the time that its listed calls last.
B. The slope of test 2 at other places of the same pieces.
"""
import sys, os, collections, importlib.util
import numpy as np
sp = importlib.util.spec_from_file_location('score', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'score.py'))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)
z = lambda v: (v - v.mean()) / v.std(ddof=1)


class Table:
    def __init__(s, clicks):
        s.tag, s.gaps = [], []
        for t, x in clicks.items():
            for a, b in m.runs_of(x):
                s.tag.append(t); s.gaps.append(x[a:b])
        pool = np.concatenate(s.gaps); fill = pool[pool != 0].mean()          # as in the published recipe
        k = [i for i, g in enumerate(s.gaps) if len(g) > 1]
        s.tag = np.array([s.tag[i] for i in k]); s.time = np.array([s.gaps[i].sum() for i in k])
        s.log = [np.log(np.where(s.gaps[i] == 0, fill, s.gaps[i])) for i in k]
        s.n = np.array([len(g) for g in s.log]); s.mean = np.array([g.mean() for g in s.log])

    def slope(s, keep):
        """published recipe on the kept pieces: slope, low, high"""
        i = np.where(keep)[0]; g = np.repeat(np.arange(len(i)), s.n[i])
        b, se = m.mixed_slope(z(np.concatenate([s.log[j] for j in i])), z(np.log(s.n[i])[g]), g)
        return b, b - 1.96 * se, b + 1.96 * se

    def pull(s, keep):
        """for every kept piece: change of the slope if it is dropped, about (above 0 = it supports the falling slope).
        Length is the same inside a piece, so the model is a line through piece means with weight n / (1 + n r)."""
        i = np.where(keep)[0]; n, x, y = s.n[i], np.log(s.n[i]), s.mean[i]
        inside = sum(((s.log[j] - s.mean[j]) ** 2).sum() for j in i) / (n.sum() - len(i))
        r = max(np.average((y - np.polyval(np.polyfit(x, y, 1), x)) ** 2) - np.mean(inside / n), 1e-6) / inside
        w = n / (1 + n * r); mx, my = np.average(x, weights=w), np.average(y, weights=w); sxx = (w * (x - mx) ** 2).sum()
        b = (w * (x - mx) * (y - my)).sum() / sxx
        out = np.full(len(s.n), -np.inf); out[i] = -w * (x - mx) * (y - my - b * (x - mx)) / sxx
        add = np.full(len(s.n), -np.inf); add[i] = -w * (x - mx) * (y - my)
        return out, add


def by_number(T, calls, how):
    keep = np.ones(len(T.n), bool); left = {t: min(c, (T.tag == t).sum()) for t, c in calls.items()}
    if how == 'one by one':                                                   # harshest: choose again after every piece
        while any(left.values()):
            p, _ = T.pull(keep); p[[not left.get(t) for t in T.tag]] = -np.inf
            i = int(np.argmax(p)); keep[i] = False; left[T.tag[i]] -= 1
        return keep
    p = T.pull(keep)[0 if how == 'by pull' else 1]
    for t, c in left.items():
        i = np.where(T.tag == t)[0]; keep[i[np.argsort(-p[i], kind='stable')[:c]]] = False
    return keep


def by_time(T, seconds, how):
    """pieces with most support for each second first, until the time is used up; the last one may run over it"""
    keep = np.ones(len(T.n), bool); p = T.pull(keep)[how == 'by product'] / np.maximum(T.time, 1e-4)
    for t, left in seconds.items():
        for i in sorted(np.where(T.tag == t)[0], key=lambda j: -p[j]):
            if left <= 0 or p[i] <= 0: break
            keep[i] = False; left -= T.time[i]
    return keep


def main():
    clicks, sounds, _, _ = m.load(sys.argv[1])
    clicks = collections.OrderedDict((t, x) for t, x in clicks.items() if t != 14)
    T = Table(clicks); calls = {t: [d for _, d, c in sounds.get(t, []) if c == 'burst'] for t in clicks}
    num = {t: len(c) for t, c in calls.items()}
    show = lambda name, k: print('  %s: slope %+.3f (%+.3f to %+.3f), pieces %d, gaps dropped %.1f%%, whole dolphins dropped %s' % (
        (name,) + T.slope(k) + (k.sum(), 100 * T.n[~k].sum() / T.n.sum(), [int(t) for t in clicks if not k[T.tag == t].any() and (T.tag == t).any()])))
    print('listed calls', num, sum(num.values())); print('pieces', {t: int((T.tag == t).sum()) for t in clicks}, len(T.n))
    print('A. Published recipe without tag 14'); show('all', np.ones(len(T.n), bool))
    print(' A1. as many pieces as listed calls')
    show('by product of length and gap', by_number(T, num, 'by product')); show('by pull on the line', by_number(T, num, 'by pull'))
    show('by pull, chosen again after every piece', by_number(T, num, 'one by one'))
    show('twice as many pieces, chosen again after every piece', by_number(T, {t: 2 * c for t, c in num.items()}, 'one by one'))
    print(' A2. as many pieces as fit into the time of the listed calls, most support for each second first')
    for name, f in (('durations as listed', lambda d: d), ('0.1 s more each', lambda d: d + .1), ('0.83 s each', lambda d: .83)):
        for how in ('by product', 'by pull'): show(name + ', ' + how, by_time(T, {t: sum(map(f, c)) for t, c in calls.items()}, how))
    print('B. Test 2 at other places, mean over dolphins (95%)')
    P = collections.defaultdict(list); pieces = 0
    for t, x in clicks.items():
        R = [(a, b) for a, b in m.runs_of(x) if b - a >= m.MINRUN and a >= 3 and not np.any(x[a - 3:a] < m.CUT) and not np.any(x[a:b] == 0)]
        if len(R) < m.MINTAG: continue
        pieces += len(R); n = np.log([b - a for a, b in R]); n -= n.mean()
        for name, f in (('gaps 1 to 10', lambda y: y[:10]), ('gaps 11 to 20', lambda y: y[10:20]), ('last ten gaps', lambda y: y[-10:]), ('whole piece', lambda y: y)):
            P[name].append(n @ np.array([f(np.log(x[a:b])).mean() for a, b in R]) / (n @ n))
    for name, v in P.items(): print('  %s: %+.3f (%+.3f to %+.3f)' % ((name,) + m.ci(v)), '| dolphins', len(v), 'pieces', pieces)


if __name__ == '__main__':
    main()
