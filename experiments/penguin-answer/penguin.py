"""Do penguins that answer a played call then come?  See plan.md.
python3 -I penguin.py TABLE count        margins only, never answer against approach
python3 -I penguin.py TABLE trial N      N made-up sets a row, on the real groups and dates
python3 -I penguin.py TABLE score        the one planned score
"""
import csv, hashlib, sys
from collections import Counter
import numpy as np

SHA = '1480671419ace67d8e94d819c758f2954550a7a40cba92ad43fd9ffa392a61a5'
LEAD = 1.0                 # an answer counts at time t if it began at least this many seconds before t
HALF = 1.5                 # half of the geese's link, in log odds (22 of 28 against 5 of 32 is 3.0)
MARK = 5.0                 # moment of the forecast, seconds after the sound began
GRID = np.round(np.arange(-4, 8.01, .1), 1)


np.seterr(invalid='ignore')


def load(path):
    raw = open(path, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == SHA, 'other version of the table'
    return list(csv.DictReader(raw.decode('latin1').splitlines()))


def num(s): return float(s) if s not in ('', 'NA') else np.nan


class Data:
    def __init__(s, rows, typ='call'):
        r = s.rows = [x for x in rows if x['Type'] == typ]; s.n = len(r)
        s.date = np.unique([x['Date'] for x in r], return_inverse=True)[1]; s.nd = s.date.max() + 1
        s.call = np.array([x['CallType'] for x in r]); s.ctx = np.array([x['Context'] for x in r])
        s.size = np.log([num(x['Npenguins']) for x in r]); s.dist = np.log([num(x['Distance']) for x in r])
        s.before = np.array([num(x['VocalNcallsBefore']) > 0 for x in r], float)
        t = lambda k, y: np.array([num(x[k]) if x[y] == '1' else np.inf for x in r])
        s.ans, s.come, s.head = t('VocalLatency', 'VocalYesNo'), t('ApproachLatency', 'ApproachYesNo'), t('HeadsUpLatency', 'HeadsUpYesNo')
        s.Z = s.std(np.c_[s.call == 'flat', s.call == 'mod', s.ctx == 'commuting', s.ctx == 'searching', s.size, s.dist, s.before])
    @staticmethod
    def std(Z): Z = Z - Z.mean(0); return Z / np.where(Z.std(0) > 0, Z.std(0), 1)


def risk(ans, come, lead=LEAD, back=False):
    """one line per approach: who had not come before it (R), who had answered by then (X), who came (i).
    back: the mirror, one line per ANSWER, X = had already come"""
    a, b = (come, ans) if back else (ans, come)
    ev = [i for i in np.argsort(b, kind='stable') if np.isfinite(b[i])]
    R = np.array([b >= b[i] for i in ev], float); X = np.array([a <= b[i] - lead for i in ev], float)
    return np.array(ev), R, X


def fit(ev, R, X, Z, b):
    """what is held equal, fitted with the link fixed at b (soft limit 1 on each weight). Gives weights within each line."""
    g = np.zeros(Z.shape[1]); k = np.arange(len(ev))
    for _ in range(8):
        W = R * np.exp(np.clip(Z @ g + b * X, -30, 30)); W /= W.sum(1, keepdims=True)
        m = W @ Z; H = np.einsum('ei,ij,ik->jk', W, Z, Z) - m.T @ m + np.eye(len(g))
        d = np.linalg.solve(H, (Z[ev] - m).sum(0) - g); g += np.clip(d, -2, 2)
        if np.abs(d).max() < 1e-5: break
    return W


SIGN = np.array([[1 - 2 * ((i >> j) & 1) for j in range(12)] for i in range(4096)], float)   # every sign of 12 dates
def at(b, ev, R, X, Z, date):
    """sum by date of (had the comer answered? minus the share due if the link were b), and p from the signs of dates"""
    W = fit(ev, R, X, Z, b); u = X[np.arange(len(ev)), ev] - (W * X).sum(1)
    d = np.bincount(date[ev], u, minlength=12); T = d.sum()
    return T, np.mean(np.abs(SIGN[:, :len(d)] @ d) >= abs(T) - 1e-9)


def full(ev, R, X, Z, date):
    """best link, p for no link, and the links that are not refused at 5%"""
    r = [at(b, ev, R, X, Z, date) for b in GRID]; T = np.array([q[0] for q in r]); p = np.array([q[1] for q in r])
    best = GRID[np.argmin(np.abs(T))]; ok = GRID[p >= .05]
    lo, hi = (ok.min(), ok.max()) if len(ok) else (np.nan, np.nan)      # nan: every (or no) comer had answered, no range can be given
    return best, at(0, ev, R, X, Z, date), lo, hi


def gain(d, ans, come, mark=MARK, each=False):
    """groups that have not come by MARK seconds: who comes later? Each date forecast from the others by a straight line,
    with and without 'answered by then'. Share of squared error taken off by the answer."""
    k = come > mark; y = np.isfinite(come[k]).astype(float); x = (ans[k] <= mark).astype(float); dt = d.date[k]
    Z = np.c_[np.ones(k.sum()), d.Z[k]]; A = np.c_[Z, x]; e = np.zeros((d.nd, 2))
    for q in range(d.nd):
        te = dt == q
        for j, M in enumerate((Z, A)):
            c = np.linalg.lstsq(M[~te], y[~te], rcond=None)[0]; e[q, j] = np.sum((np.clip(M[te] @ c, 0, 1) - y[te]) ** 2)
    g = 1 - e[:, 1].sum() / e[:, 0].sum()
    return (g, e, (int(k.sum()), int(y.sum()), int(x.sum()))) if each else g


def verdict(best, p0, refused_half):
    return 'yes' if best > 0 and p0 < .05 else 'no' if refused_half else 'undecided'


# ---------------------------------------------------------------- made-up answers and approaches
def made_up(rng, d, link=0., alert=0., day=0., near=0., back=0., slip=0.):
    """Groups, dates and the list of the 76 answer times and 23 approach times are real; WHO answered and WHO came is drawn anew.
    alert: a hidden state of the group that makes it answer, answer early and come (sd, log odds). day: days differ.
    near: near groups do both. link: an answer already given makes the next approach exp(link) times as likely.
    slip: error of the noted approach time (sd, s)."""
    n = d.n; L = lambda v: np.log(v / (1 - v)); q = rng.normal(0, 1, n); dd = rng.normal(0, day, d.nd)[d.date] if day else 0
    zz = (d.dist - d.dist.mean()) / d.dist.std()
    A = {'flat': 26 / 48, 'mod': 16 / 33, 'tv': 34 / 58, 'commuting': .41, 'searching': .85, 'after': .47}    # published shares
    B = {'flat': 4 / 48, 'mod': 8 / 33, 'tv': 11 / 58, 'commuting': .12, 'searching': .26, 'after': .13}
    ea = np.array([L(A[a]) + L(A[b]) for a, b in zip(d.call, d.ctx)]) + alert * q + dd - near * zz
    eb = np.array([L(B[a]) + L(B[b]) for a, b in zip(d.call, d.ctx)]) + alert * q + dd - near * zz
    t = np.sort(d.ans[np.isfinite(d.ans)]); who = np.argsort(-(ea + rng.logistic(size=n)))[:len(t)]
    speed = alert * q[who] + rng.gumbel(size=len(t)) if alert else rng.random(len(t))
    ans = np.full(n, np.inf); ans[who[np.argsort(-speed)]] = t
    come = np.full(n, np.inf)
    for s in np.sort(d.come[np.isfinite(d.come)]):
        w = np.exp(eb + link * (ans <= s - LEAD)) * ~np.isfinite(come); come[rng.choice(n, p=w / w.sum())] = s
    if slip: come = np.where(np.isfinite(come), np.maximum(0, come + np.round(rng.normal(0, slip, n))), come)
    return ans, come


def trial(d, N):
    rows = [('no link', {}), ('no link, days differ (1)', dict(day=1.)), ('no link, near groups do both (0.7)', dict(near=.7)),
            ('no link, approach times 2 s off', dict(slip=2.)),
            ('ARTEFACT hidden alertness 0.5', dict(alert=.5)), ('ARTEFACT hidden alertness 1', dict(alert=1.)), ('ARTEFACT hidden alertness 2', dict(alert=2.)),
            ('link 1.0', dict(link=1.)), ('link 1.5, HALF THE GEESE', dict(link=1.5)), ('link 1.5, days differ (1)', dict(link=1.5, day=1.)),
            ('link 2.0', dict(link=2.)), ('link 3.0, as the geese', dict(link=3.))]
    for name, k in rows:
        rng = np.random.default_rng(11); V = Counter(); g = []; m = []; pts = []
        for _ in range(N):
            ans, come = made_up(rng, d, **k); a = risk(ans, come)
            T0, p0 = at(0, *a, d.Z, d.date); Th, ph = at(HALF, *a, d.Z, d.date)
            V[verdict(T0, p0, Th < 0 and ph < .05)] += 1; g.append(gain(d, ans, come))
            Tm, pm = at(0, *risk(ans, come, back=True), d.Z, d.date); m.append(Tm > 0 and pm < .05)
            c = np.isfinite(come); h = np.isfinite(ans); pts.append((c[h].mean(), c[~h].mean()))
        a, b = np.mean(pts, 0)
        print(f"{name:36s} yes {V['yes']/N:4.0%}  no {V['no']/N:4.0%}  undecided {V['undecided']/N:4.0%} | mirror yes {np.mean(m):4.0%} | forecast better {np.mean(np.array(g)>0):4.0%}, median {np.median(g):+.1%} | came: answered {a:.0%}, silent {b:.0%}", flush=True)


def count(rows):
    for typ in ('call', 'control'):
        d = Data(rows, typ); print(typ, 'groups', d.n, 'dates', d.nd, 'answered', np.isfinite(d.ans).sum(), 'came', np.isfinite(d.come).sum(), 'heads up', np.isfinite(d.head).sum(), 'called before', int(d.before.sum()))
        print('   missing times', sum(np.isnan(v).sum() for v in (d.ans, d.come, d.head)), '| dates with an approach', len(set(d.date[np.isfinite(d.come)])))


def show(name, d, a, Z=None):
    if len(a[0]) < 2: print(f'{name:52s} approaches {len(a[0])}: too few'); return
    b, (T, p), lo, hi = full(*a, d.Z if Z is None else Z, d.date); ev, R, X = a
    k = X[np.arange(len(ev)), ev]; due = (R * X).sum(1) / R.sum(1)
    print(f"{name:52s} had answered {int(k.sum())} of {len(ev)}, waiting groups {due.sum():.1f} | link {b:+.1f} ({lo:+.1f} to {hi:+.1f}), times {np.exp(b):.1f} | p {p:.4f}")
    return b, p, lo, hi


def score(rows):
    d = Data(rows); a = risk(d.ans, d.come)
    b, p, lo, hi = show('PLANNED: answer at least 1 s before the approach', d, a)
    T, ph = at(HALF, *a, d.Z, d.date); print('VERDICT', verdict(b, p, T < 0 and ph < .05), '| link of half the geese refused:', bool(T < 0 and ph < .05), f'p {ph:.4f}')
    g, e, m = gain(d, d.ans, d.come, each=True); rng = np.random.default_rng(3); k = rng.integers(0, d.nd, (4000, d.nd)); q = 1 - e[k, 1].sum(1) / np.maximum(e[k, 0].sum(1), 1e-9)
    print(f'FORECAST at {MARK:.0f} s on left-out dates: groups {m[0]}, came later {m[1]}, answered by then {m[2]} | error taken off {g:+.1%} ({np.percentile(q,2.5):+.1%} to {np.percentile(q,97.5):+.1%})')
    print('\nno vote'); h, c = np.isfinite(d.ans), np.isfinite(d.come)
    print('groups: answered and came', (h & c).sum(), '| answered, stayed', (h & ~c).sum(), '| silent, came', (~h & c).sum(), '| silent, stayed', (~h & ~c).sum())
    print('of the groups that did both: answer first by 1 s or more', int(((d.come - d.ans >= LEAD) & h & c).sum()), '| within 1 s', int((np.abs(np.where(h & c, d.come, 0) - np.where(h & c, d.ans, 0)) < LEAD)[h & c].sum()), '| approach first', int((d.ans - np.where(c, d.come, np.inf) >= LEAD)[h & c].sum()))
    show('MIRROR: approach before the answer', d, risk(d.ans, d.come, back=True))
    show('answer at least 0 s before', d, risk(d.ans, d.come, 0.)); show('answer at least 3 s before', d, risk(d.ans, d.come, 3.))
    show('nothing held equal', d, a, np.zeros((d.n, 1)))
    show('head lifted in place of the answer', d, risk(d.head, d.come))
    show('ALERTNESS ROW: answer, with head lifted held equal', d, a, np.c_[d.Z, Data.std(np.isfinite(d.head)[:, None].astype(float))])
    k = d.before == 0; S = Data([r for r, z in zip(d.rows, k) if z]); show('groups silent in the minute before', S, risk(S.ans, S.come))
    k = np.exp(d.size) > 1.5; S = Data([r for r, z in zip(d.rows, k) if z]); show('groups of two or more', S, risk(S.ans, S.come))
    for c0 in ('flat', 'mod', 'tv'): S = Data([r for r in d.rows if r['CallType'] == c0]); show('played call: ' + c0, S, risk(S.ans, S.come))
    for c0 in ('commuting', 'searching', 'after'): S = Data([r for r in d.rows if r['Context'] == c0]); show('birds were: ' + c0, S, risk(S.ans, S.come))
    first = {}
    for r in rows: first.setdefault(r['expID'], r['Type'])            # rows stand in the order played
    for c0 in ('call', 'control'): S = Data([r for r in d.rows if first[r['expID']] == c0]); show('played first: ' + c0, S, risk(S.ans, S.come))
    k = np.exp(d.size) < 1.5; print('single birds:', int(k.sum()), 'answered and came', int((k & h & c).sum()), '| answered, stayed', int((k & h & ~c).sum()), '| silent, came', int((k & ~h & c).sum()), '| silent, stayed', int((k & ~h & ~c).sum()))
    ev, R, X = a; W = fit(ev, R, X, d.Z, 0); u = X[np.arange(len(ev)), ev] - (W * X).sum(1)
    print('by date, approaches and excess of answered:', ' '.join(f"{sorted({r['Date'] for r in d.rows})[q]}:{(d.date[ev]==q).sum()}/{u[d.date[ev]==q].sum():+.1f}" for q in range(d.nd)))
    for q in range(d.nd):
        if (d.date[ev] == q).any():
            k = d.date != q; S = Data([r for r, z in zip(d.rows, k) if z]); T, p = at(0, *risk(S.ans, S.come), S.Z, S.date); print(f"  without {d.rows[int(np.argmax(d.date==q))]['Date']}: p {p:.4f}, direction {'+' if T>0 else '-'}")
    rng = np.random.default_rng(5); T0 = at(0, *a, d.Z, d.date)[0]; s = []
    for _ in range(2000):
        o = np.lexsort((rng.random(d.n), d.date)); i = np.argsort(d.date, kind='stable'); x = np.empty(d.n); x[i] = d.ans[o]; s.append(at(0, *risk(x, d.come), d.Z, d.date)[0])
    print(f'answers shuffled among groups of the same date: p {(1 + np.sum(np.array(s) >= T0 - 1e-9)) / 2001:.4f}, one-sided')


if __name__ == '__main__':
    rows = load(sys.argv[1])
    if sys.argv[2] == 'count': count(rows)
    elif sys.argv[2] == 'trial': trial(Data(rows), int(sys.argv[3]))
    elif sys.argv[2] == 'score': score(rows)
