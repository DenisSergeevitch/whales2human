"""Chosen after the score. Why does the authors' list look deaf at 1 to 2 s on both sides of an entry?
  python3 -I after_placed.py LISTS
Counts where the fifth recorder's entries fall around the time due, and repeats part 2 with a wider reach and tighter places."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import placed as p
np = p.np
def load(L): return [p.entries(os.path.join(L, d + '.selections.txt')) for d in p.days(L)]
def show(E, title):
    D = [p.rows(e) for e in E]; D = [d for d in D if len(d)]; print('\n' + title); p.count(D, nb=1000)
    A = np.concatenate(D); out = []
    for u, v in p.BINS:
        q = (A[:, 1] >= u) & (A[:, 1] < v); w = (A[:, 2] >= u) & (A[:, 2] < v); out.append('%.3f / %.3f' % (A[q, 3].mean(), A[w, 3].mean()) if q.any() and w.any() else 'none')
    print('  listed, after / before:', ', '.join(out))
if __name__ == '__main__':
    E = load(sys.argv[1]); h = np.zeros(24, int); n = 0
    for e in E:
        for x in range(5):
            q = p.sets(e, x)
            if len(q) < 20 or len(e[x]) < 20: continue
            m = (e[x][None] - q[:, None]).ravel(); m = m[np.abs(m) < 2.5]; g = np.arange(-2, 2.01, .1)
            if len(m) < 10: continue
            s = g[np.argmax([np.sum(np.abs(m - v) < .5) for v in g])]; m = (e[x][None] - q[:, None] - s).ravel(); h += np.histogram(m, np.arange(-6, 6.01, .5))[0]; n += len(q)
    print('entries of the fifth recorder in half-second steps from -6 to 6 s around the time due, per 100 placed calls:', (100 * h / n).round(1).tolist(), '| placed calls', n)
    for near, fit in ((1.0, .3), (1.5, .3), (2.0, .3), (1.5, .15)): p.NEAR, p.FIT = near, fit; show(E, 'reach %.1f s, places within %.2f s' % (near, fit))
