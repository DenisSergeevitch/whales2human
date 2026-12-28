"""Second program for "Do hunting buzzes end as unevenly in the sound as in the tables?", written from the words of plan.md
and series.csv only. No code of the first program was seen when this was written.

    python3 -I second.py signs   LIST WAVDIR OUT        the four signs of every series (yes/no, share of open places)
    python3 -I second.py rulers  LIST WAVDIR SIGNS OUT  planted ends read by this program, one line per planted end
    python3 -I second.py shares  RULERS                 the two rulers
    python3 -I second.py power   RULERS                 made-up truths through the reading rule
    python3 -I second.py read    LIST WAVDIR SIGNS RULERS --i-have-published-the-plan     THE REAL ENDS. Shares, intervals,
                                                        reading, one yes/no per end. Nothing else is printed or stored.

CHOICES, wherever the words leave room
 C1 filter      gain = 1/sqrt(1+(2500/f)^8) * 1/sqrt(1+(f/7800)^8), the analog formula, applied once. Not said: analog or digital, once or twice.
 C2 window      57.6 and 86.4 samples of 96 kHz do not exist: 58 before to 86 after, both ends included, 145 samples.
 C3 loudest     "loudest moments": largest sum of squares of the four channels at one sample of 96 kHz.
 C4 about 40    of the up to 400 moments, in order of loudness, every (n/40)th is tried. Ties of "most places" go to the louder one.
 C5 heights     when a moment is tried: within 12 dB of its own height.
 C6 places      "places" of a shape are picked by the rule of the deaf time: first that qualifies, then the highest that qualifies within
                the deaf time after it, then on from a deaf time after that one.
 C7 rounds      new shape = mean of the raw windows, scaled to energy 1. The median height is that of the present places under the new shape.
 C8 limit       10% point with linear interpolation. "From the fifth on": the fifth click has four before it.
 C9 going on    starts from the last five clicks of the middle third as the four rounds left them.
 C10 12 dB      from the median height of the last five clicks, all measured with the present shape. Not said: median, mean, or each of them.
 C11 highest    among the places that qualify. Not said whether a higher place that is not alike could win.
 C12 0.2785 s   the click itself has to come earlier than that.
 C13 middle     the median gap is that of the clicks of the four rounds. "12 or more after it": clicks found by going on.
 C14 silence    from a deaf time after the last click to 1 s after it, same limit of likeness, no limit of height at all, quiet ones count too.
 C15 agreement  one of ours within 12 ms of end_s, and our last not earlier than end_s - 12 ms. That end_s is the searcher's last click is
                nowhere said.
 C16 open       copy = window of the last click (1.5 ms) scaled to the median height of the last six. Places every 3 ms in each of the five
                gaps, from a deaf time after a click to a deaf time before the next. Found = going on from the click before gives a
                click within 1 ms of the copy. If no place is left, the end counts as open.
 C17 hole       the part after the click is at most 0.8 of the gap to the next one. Filled with pieces of sound from 10 ms to 0.9 s after the last click,
                drawn at random for every planted end, same moment in all channels, no fading.
 C18 planted    from 58 samples before to 4 ms after, but the part after at most half the shortest new gap. Height: the product of the
                real window with the shape it gets. Neighbours only within the twelve.
 C19 pace       of this buzz: median gap of its middle third as read by this program, both for squeezing and for "finished".
 C20 ruler      share per (day, date or whale) cell, then mean over dates or whales, then over days. Not said in which order.
 C21 interval   one draw of days serves the real ends and the ruler, dates or whales are drawn beside it. 2.5% and 97.5% points.
 C23 days       the ruler keeps all days with a readable end, also those on which no real end turns out to be finished.
 C22 reading    pairs of intervals that the table does not name are "open".
"""
import os
for k in ('OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[k] = '1'
import sys, csv, json, wave, zlib, collections
import multiprocessing as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tables

FS, UP = 16000, 6
HI = FS * UP
PRE, POST = 58, 86
DB12 = 10 ** (12 / 20)
END = int(.2785 * HI)
SEC = HI
WAYS = ('mean', 'beside', 'own')


class Sealed(list):
    """click places of a real series: cannot be printed or written by accident"""
    def __repr__(self): return '<sealed>'
    __str__ = __repr__
    def __reduce__(self): raise TypeError('sealed')


def ms(x): return int(round(x * HI / 1000))


def load(path):
    with wave.open(path) as w:
        n = w.getnframes()
        b = np.frombuffer(w.readframes(n), np.uint8).reshape(n, w.getnchannels(), 3).astype(np.int32)
    x = b[..., 0] | b[..., 1] << 8 | b[..., 2] << 16
    return np.where(x >= 1 << 23, x - (1 << 24), x).T / 2 ** 23


def clean(x):
    """band 2.5 to 7.8 kHz, zero phase, then six times finer"""
    x = x - x.mean(1, keepdims=True)
    n = x.shape[1]
    m = n
    while True:                                                # a length the FFT likes
        k = m
        for p in (2, 3, 5):
            while k % p == 0: k //= p
        if k == 1 and m % 2 == 0: break
        m += 1
    X = np.fft.rfft(x, m)
    f = np.fft.rfftfreq(m, 1 / FS)
    f[0] = 1e-9
    X *= 1 / np.sqrt(1 + (2500 / f) ** 8) / np.sqrt(1 + (f / 7800) ** 8)
    X[:, -1] /= 2
    Y = np.zeros((x.shape[0], m * UP // 2 + 1), complex)
    Y[:, :X.shape[1]] = X
    return (np.fft.irfft(Y, m * UP)[:, :n * UP] * UP).astype(np.float32)


class Sound:
    def __init__(self, y):
        self.y = y
        self.E = np.concatenate([[0], np.cumsum((y.astype(np.float64) ** 2).sum(0))])
        self.lo, self.hi = PRE, y.shape[1] - POST - 1          # places with a whole window

    def window(self, t): return self.y[:, t - PRE:t + POST + 1]

    def scores(self, shape, a, b):
        """height and likeness at the places a .. b-1"""
        s = self.y[:, a - PRE:b + POST]
        h = sum(np.correlate(s[c], shape[c], 'valid') for c in range(len(s))).astype(np.float64)
        e = self.E[a + POST + 1:b + POST + 1] - self.E[a - PRE:b - PRE]
        return h, h / np.sqrt(np.maximum(e, 1e-30))


def unit(w): return (w / np.sqrt((w.astype(np.float64) ** 2).sum())).astype(np.float32)


def pick(h, l, lim, lo, hi, deaf):
    idx = np.flatnonzero((l >= lim) & (h >= lo) & (h <= hi))
    out, i = [], 0
    while i < len(idx):
        j = np.searchsorted(idx, idx[i] + deaf, 'right')
        k = idx[i + int(np.argmax(h[idx[i:j]]))]
        out.append(int(k))
        i = np.searchsorted(idx, k + deaf, 'left')
    return np.array(out, int)


def first_shape(S, a, b, deaf):
    """the most frequent shape between the places a and b, and its places"""
    p = (S.y[:, a:b] ** 2).sum(0)
    q, moments = p.copy(), []
    half = max(1, deaf // 2)
    for _ in range(400):
        k = int(np.argmax(q))
        if q[k] <= 0: break
        moments.append(a + k)
        q[max(0, k - half + 1):k + half] = 0
    step = max(1, len(moments) // 40)
    best = None
    for t in moments[::step]:
        w = S.window(t)
        u, own = unit(w), float(np.sqrt((w.astype(np.float64) ** 2).sum()))
        h, l = S.scores(u, a, b)
        pl = pick(h, l, .6, own / DB12, own * DB12, deaf)
        if best is None or len(pl) > len(best): best = pl
    pl = best
    for _ in range(4):
        if len(pl) == 0: break
        u = unit(np.mean([S.window(a + t) for t in pl], 0))
        h, l = S.scores(u, a, b)
        med = float(np.median(h[pl]))
        pl = pick(h, l, .7, med / DB12, med * DB12, deaf)
    return [a + int(t) for t in pl]


def limit(S, pl):
    v = []
    W = [S.window(t) for t in pl]
    for i in range(4, len(W)):
        u = unit(np.mean(W[max(0, i - 5):i], 0))
        v.append(float((W[i] * u).sum() / np.sqrt((W[i].astype(np.float64) ** 2).sum())))
    return float(np.clip(np.percentile(v, 10) - .2, .55, .9)) if v else .9


def shape_of(hist):
    """shape and median height of the last five clicks; hist: list of windows"""
    five = hist[-5:]
    u = unit(np.mean(five, 0))
    return u, float(np.median([(w * u).sum() for w in five]))


def step(S, last, hist, lim, deaf, until=None):
    """the next click after `last`, or None"""
    u, med = shape_of(hist)
    a, b = last + deaf, min(last + END, S.hi)
    if until is not None: b = min(b, until)
    B = ms(25)
    for s in range(a, b, B):
        h, l = S.scores(u, s, min(s + B, b))
        ok = np.flatnonzero((l >= lim) & (h >= med / DB12) & (h <= med * DB12))
        if len(ok):
            f = s + int(ok[0])
            h, l = S.scores(u, f, min(f + deaf + 1, b))
            ok = (l >= lim) & (h >= med / DB12) & (h <= med * DB12)
            return f + int(np.argmax(np.where(ok, h, -np.inf)))
    return None


def go_on(S, last, hist, lim, deaf):
    """all clicks after `last`"""
    out, hist = [], list(hist)
    while True:
        t = step(S, last, hist, lim, deaf)
        if t is None: return out, hist
        out.append(t)
        hist.append(S.window(t).copy())
        last = t


def is_silent(S, last, hist, lim, deaf):
    if last + SEC > S.hi: return False
    u, _ = shape_of(hist)
    _, l = S.scores(u, last + deaf, last + SEC)
    return not bool((l >= lim).any())


def open_share(S, T, lim, deaf):
    """share of the places between the last six clicks where a copy of the last click is found. Only the share leaves this function"""
    six = T[-6:]
    u, _ = shape_of([S.window(t) for t in T[-5:]])
    w = S.window(T[-1])
    heights = [float((S.window(t) * u).sum()) for t in six]
    copy = w * (np.median(heights) / heights[-1])
    found = n = 0
    for i in range(len(T) - 6, len(T) - 1):
        hist = [S.window(t) for t in T[max(0, i - 4):i + 1]]
        for t in range(T[i] + deaf, T[i + 1] - deaf + 1, ms(3)):
            a = T[i] - 10
            y = S.y[:, a:t + deaf + POST + 400].copy()
            y[:, t - PRE - a:t + POST + 1 - a] += copy
            z = step(Sound(y), T[i] - a, hist, lim, deaf, until=t + deaf - a)
            n += 1
            found += z is not None and abs(z + a - t) <= ms(1)
    return found / n if n else 1.


class Series:
    def __init__(self, row, wavdir):
        self.id, self.row = row['id'], row
        first = int(row['first_sample'])
        self.S = Sound(clean(load(os.path.join(wavdir, row['id'] + '.wav'))))
        self.start = float(row['start_s']) * HI - first * UP
        self.stop = float(row['end_s']) * HI - first * UP
        self.gap = float(row['middle_gap_ms'])
        self.deaf = ms(min(16., max(6., self.gap / 2)))
        third = (self.stop - self.start) / 3
        a, b = int(self.start + third), int(self.start + 2 * third)
        self.mid = first_shape(self.S, a, b, self.deaf)
        self.pace = float(np.median(np.diff(self.mid))) if len(self.mid) > 1 else float('nan')      # in samples
        self.lim = limit(self.S, self.mid)
        self.T = Sealed()
        self.after = 0
        if len(self.mid) >= 12:
            hist = [self.S.window(t).copy() for t in self.mid[-5:]]
            more, _ = go_on(self.S, self.mid[-1], hist, self.lim, self.deaf)
            self.after = len(more)
            self.T = Sealed(self.mid + more)

    def signs(self):
        """four yes/no and the share of open places, nothing else"""
        middle = len(self.mid) >= 12 and self.after >= 12 and abs(self.pace / HI * 1000 / self.gap - 1) <= .15
        if len(self.mid) < 12 or len(self.T) < 6:
            return dict(middle=False, silence=False, agreement=False, open=False, share=0.)
        T = self.T
        hist = [self.S.window(t) for t in T[-5:]]
        near = min(abs(t - self.stop) for t in T) <= ms(12)
        share = open_share(self.S, T, self.lim, self.deaf)
        return dict(middle=bool(middle), silence=is_silent(self.S, T[-1], hist, self.lim, self.deaf),
                    agreement=bool(near and T[-1] >= self.stop - ms(12)), open=share >= .85, share=round(share, 2))


# ---------------------------------------------------------------- planting

def rhythms():
    """(set, group, last 12 gaps in units of the pace)"""
    out = [('calls', d, g[-12:] / tables.call_pace(g)) for d, g in tables.calls() if len(g) >= 15]
    out += [('buzzes', w, g[-12:] / tables.buzz_pace(g)) for w, g in tables.five_each(tables.buzzes()[0])]
    return out


class Planter:
    """takes the last twelve clicks out of a series and puts them in at other times. Only planted times leave this class"""
    def __init__(self, s, seed=0):
        self.s = s
        T = s.T
        self.anchor = T[-13]
        self.hist = [s.S.window(t).copy() for t in T[:-12][-5:]]
        self.off = self.anchor - ms(2)                         # local window: from just before the anchor on
        self.y = s.S.y[:, self.off:]
        self.rng = np.random.default_rng(zlib.crc32(s.id.encode()) + seed)
        twelve = T[-12:]
        post = ms(4)
        raw = np.array([s.S.y[:, t - PRE:t + post + 1] for t in twelve])
        n = PRE + POST + 1
        self.wave = {'own': raw}
        for way in ('mean', 'beside'):
            out = []
            for i in range(12):
                m = raw.mean(0) if way == 'mean' else raw[max(0, i - 1):i + 2].mean(0)
                u = unit(m[:, :n])
                out.append(m * float((raw[i][:, :n] * u).sum()) / np.sqrt(float((m[:, :n].astype(np.float64) ** 2).sum())))
            self.wave[way] = np.array(out, np.float32)
        gaps = np.append(np.diff(twelve), 10 ** 9)
        self.holes = [(t - ms(1) - self.off, t + int(min(ms(8), .8 * g)) - self.off) for t, g in zip(twelve, gaps)]
        self.quiet = (twelve[-1] + ms(10) - self.off, twelve[-1] + ms(900) - self.off)

    def fits(self, gaps_s):
        g = np.asarray(gaps_s)
        return g.min() >= 1.2 * self.s.deaf / HI and g.max() <= .27

    def sound(self, gaps, way):
        """sound with the twelve clicks at the anchor plus the sums of gaps (samples)"""
        at = self.anchor - self.off + np.cumsum(gaps)
        need = int(max(at[-1], self.holes[-1][1])) + END + SEC + 4 * self.s.deaf + 2 * POST
        y = self.y[:, :need].copy()
        for a, b in self.holes:
            c = int(self.rng.integers(self.quiet[0], self.quiet[1] - (b - a)))
            y[:, a:b] = self.y[:, c:c + b - a]
        post = min(ms(4), int(gaps.min() // 2))
        for t, w in zip(at, self.wave[way]):
            y[:, t - PRE:t + post + 1] += w[:, :PRE + post + 1]
        return Sound(y), at

    def read(self, gaps_s, way, want_open=False):
        """what the program makes of a planted end"""
        gaps = np.round(np.asarray(gaps_s) * HI).astype(int)
        S, at = self.sound(gaps, way)
        s = self.s
        a = self.anchor - self.off
        got, hist = go_on(S, a, self.hist, s.lim, s.deaf)
        before = [t - self.off for t in s.T[:-12][-6:]]
        chain = before + got
        silent = is_silent(S, chain[-1], hist[-5:], s.lim, s.deaf)
        d = np.diff(chain)
        hit = [min((abs(t - x) for t in got), default=10 ** 9) <= ms(1) for x in at]
        extra = sum(min(abs(t - x) for x in at) > ms(1) for t in got)
        r = dict(silent=silent, finished=bool(d[-1] >= 2.5 * s.pace), steady=tables.steady(d), found=int(sum(hit)), extra=int(extra),
                 last=bool(hit[-1]), hits=''.join('01'[int(h)] for h in hit))
        if want_open:
            r['open'] = open_share_planted(S, chain, self, s.lim, s.deaf) >= .85 if len(got) >= 5 else False
        self.got = [t - a for t in got]                        # planted times as read, from the anchor on
        return r


def open_share_planted(S, chain, P, lim, deaf):
    """like open_share, for a planted end; the windows before the anchor come from the untouched series"""
    k = len(chain)
    W = [P.s.S.window(t + P.off) if i < 6 else S.window(t) for i, t in enumerate(chain)]
    u, _ = shape_of(W[-5:])
    heights = [float((w * u).sum()) for w in W[-6:]]
    copy = W[-1] * (np.median(heights) / heights[-1])
    found = n = 0
    for i in range(k - 6, k - 1):
        for t in range(chain[i] + deaf, chain[i + 1] - deaf + 1, ms(3)):
            a = max(0, chain[i] - 10)
            y = S.y[:, a:t + deaf + POST + 400].copy()
            y[:, t - PRE - a:t + POST + 1 - a] += copy
            z = step(Sound(y), chain[i] - a, W[max(0, i - 4):i + 1], lim, deaf, until=t + deaf - a)
            n += 1
            found += z is not None and abs(z + a - t) <= ms(1)
    return found / n if n else 1.


# ---------------------------------------------------------------- score

def rows_of(path): return list(csv.DictReader(open(path)))


def day_of(row): return row['station'] + ' ' + row['date']


def cells(R, days, groups):
    """steady share per (day, group) from planted outcomes; R: list of (day, group, steady)"""
    n = np.zeros((len(days), len(groups))); k = n.copy()
    di, gi = {d: i for i, d in enumerate(days)}, {g: i for i, g in enumerate(groups)}
    for d, g, s in R:
        n[di[d], gi[g]] += 1; k[di[d], gi[g]] += s
    return np.where(n > 0, k / np.maximum(n, 1), np.nan)


def ruler_mean(c, wd=None, wg=None):
    """groups equal within a day, then days equal; wd, wg: how often each was drawn"""
    wd = np.ones(c.shape[0]) if wd is None else wd
    wg = np.ones(c.shape[1]) if wg is None else wg
    ok = ~np.isnan(c)
    a = np.where(ok, c, 0) @ wg
    b = ok @ wg
    use = b > 0
    return float((a[use] / b[use] * wd[use]).sum() / wd[use].sum())


def drawn(n, draws, rng):
    """how often each of n things is drawn, once per row"""
    return np.stack([np.bincount(rng.integers(n, size=n), minlength=n) for _ in range(draws)]).astype(float)


def ruler_draws(c, WD, WG):
    ok = ~np.isnan(c)
    a, b = np.where(ok, c, 0) @ WG.T, ok @ WG.T                # days x draws
    use = b > 0
    return (np.where(use, a / np.maximum(b, 1e-9), 0) * WD.T).sum(0) / np.maximum((use * WD.T).sum(0), 1e-9)


def verdict(real, C, B, days, draws=10000, seed=5):
    """real: {day: list of 0/1}; C, B: cells of the two rulers over the same days. Returns shares, intervals, reading"""
    rng = np.random.default_rng(seed)
    r = np.array([np.mean(real[d]) if len(real.get(d, ())) else np.nan for d in days])
    ok = ~np.isnan(r)
    pt = float(r[ok].mean())
    c0, b0 = ruler_mean(C), ruler_mean(B)
    WD = drawn(len(days), draws, rng)
    x = (np.where(ok, r, 0) * WD).sum(1) / np.maximum((ok * WD).sum(1), 1e-9)
    dc = x - ruler_draws(C, WD, drawn(C.shape[1], draws, rng))
    db = x - ruler_draws(B, WD, drawn(B.shape[1], draws, rng))
    ic, ib, ir = (np.quantile(v, [.025, .975]) for v in (dc, db, x))
    return dict(share=pt, share_ci=ir.tolist(), calls=c0, buzzes=b0, less_calls=pt - c0, less_calls_ci=ic.tolist(),
                less_buzzes=pt - b0, less_buzzes_ci=ib.tolist(), reading=reading(ic, ib))


def reading(ic, ib):
    side = lambda i: -1 if i[1] < 0 else 1 if i[0] > 0 else 0
    c, b = side(ic), side(ib)
    if c < 0 and b <= 0: return 'uneven'
    if c >= 0 and b > 0: return 'steady'
    if c < 0 and b > 0: return 'between'
    return 'open'


def final(v1, v2, finished):
    """the two ways of planting together"""
    r = v1['reading'] if v1['reading'] == v2['reading'] else 'open'
    if r == 'uneven' and finished < .75: r = 'open'
    return r


# ---------------------------------------------------------------- commands

def job_signs(a):
    row, wavdir = a
    s = Series(row, wavdir)
    r = s.signs()
    return dict(id=row['id'], **{k: (int(v) if k != 'share' else v) for k, v in r.items()},
                pace_ms=round(s.pace / HI * 1000, 2), limit=round(s.lim, 3), middle_clicks=len(s.mid))


def job_plant(a):
    row, wavdir, ways, want_open = a
    s = Series(row, wavdir)
    P = Planter(s)
    out = []
    for i, (kind, group, g) in enumerate(rhythms()):
        gaps = g * s.pace / HI
        if not P.fits(gaps): continue
        for way in ways:
            r = P.read(gaps, way, want_open)
            out.append(dict(id=s.id, day=day_of(row), rhythm=i, kind=kind, group=group, way=way, true=int(tables.steady(g)),
                            true_finished=int(g[-1] >= 2.5), **{k: (v if k == 'hits' else int(v)) for k, v in r.items()}))
    return out


def job_read(a):
    """THE REAL END: only yes/no leaves this function"""
    row, wavdir = a
    s = Series(row, wavdir)
    d = np.diff(np.array(s.T[-6:]))
    return row['id'], day_of(row), bool(d[-1] >= 2.5 * s.pace), tables.steady(d)


def pool(f, jobs, n=4):
    with mp.get_context('spawn').Pool(n) as p:
        for i, r in enumerate(p.imap(f, jobs, chunksize=1)):
            print(f'\r{i + 1}/{len(jobs)}', end='', file=sys.stderr, flush=True)
            yield r
    print(file=sys.stderr)


def write(path, rows):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)


def readable(path): return {r['id'] for r in rows_of(path) if all(r[k] == '1' for k in ('middle', 'silence', 'agreement', 'open'))}


def ruler_cells(R, way, days, need=lambda r: r['silent'] == '1' and r['finished'] == '1'):
    out = []
    for kind in ('calls', 'buzzes'):
        q = [(r['day'], r['group'], int(r['steady'])) for r in R if r['kind'] == kind and r['way'] == way and need(r)]
        out.append(cells(q, days, sorted(set(g for _, g, _ in q))))
    return out


def shares(R):
    days = sorted(set(r['day'] for r in R))
    print(len(set(r['id'] for r in R)), 'ends,', len(days), 'days')
    needs = [('silent and finished (the rule)', lambda r: r['silent'] == '1' and r['finished'] == '1'), ('silent, unfinished ones too', lambda r: r['silent'] == '1')]
    if 'open' in R[0]:
        needs.append(('silent, finished and open like the real ones', lambda r: r['silent'] == '1' and r['finished'] == '1' and r['open'] == '1'))
    for name, need in needs:
        print(name)
        for way in WAYS:
            C, B = ruler_cells(R, way, days, need)
            print(f'   {way:7s} calls {ruler_mean(C):.1%}  buzzes {ruler_mean(B):.1%}')
    for way in WAYS:
        for kind in ('calls', 'buzzes'):
            q = [r for r in R if r['kind'] == kind and r['way'] == way]
            u = [r for r in q if r['silent'] == '1' and r['finished'] == '1']
            t, st = np.array([int(r['true']) for r in u]), np.array([int(r['steady']) for r in u])
            line = f"{way:7s} {kind:6s} planted {len(q)}, silent {np.mean([r['silent'] == '1' for r in q]):.1%}, finished if silent {np.mean([r['finished'] == '1' for r in q if r['silent'] == '1']):.1%}, " \
                   f"clicks found {np.mean([int(r['found']) for r in q]) / 12:.1%}, truly steady {t.mean():.1%}, read as steady: steady ones {st[t == 1].mean():.1%}, uneven ones {st[t == 0].mean():.1%}"
            if 'open' in R[0]: line += f", silent and open: steady ones {np.mean([r['silent'] == r['open'] == '1' for r in q if r['true'] == '1']):.0%}, uneven ones {np.mean([r['silent'] == r['open'] == '1' for r in q if r['true'] == '0']):.0%}"
            print(line)


def power(R, runs=1000, draws=1000, seed=3):
    """made-up truths: every day gets one date of the calls or one Dominica whale, every end one of its planted ends (silent ones, either voting way)"""
    rng = np.random.default_rng(seed)
    days = sorted(set(r['day'] for r in R))
    ruler = {way: ruler_cells(R, way, days) for way in WAYS[:2]}
    P = collections.defaultdict(list)
    for r in R:
        if r['silent'] == '1' and r['way'] != 'own': P[r['id'], r['kind'], r['group']].append((r['finished'] == '1', int(r['steady'])))
    ids = collections.defaultdict(list)
    for i, d in sorted(set((r['id'], r['day']) for r in R)): ids[d].append(i)
    G = {k: sorted(set(r['group'] for r in R if r['kind'] == k)) for k in ('calls', 'buzzes')}
    out = {}
    for share in (1, .75, .5, .25, 0):
        n = collections.Counter()
        for _ in range(runs):
            real, fin = collections.defaultdict(list), []
            for d in days:
                k = 'calls' if rng.random() < share else 'buzzes'
                g = G[k][rng.integers(len(G[k]))]
                for i in ids[d]:
                    if not P[i, k, g]: continue
                    f, st = P[i, k, g][rng.integers(len(P[i, k, g]))]
                    fin.append(f)
                    if f: real[d].append(st)
            v = [verdict(real, *ruler[w], days, draws, int(rng.integers(1 << 30))) for w in WAYS[:2]]
            n[final(v[0], v[1], np.mean(fin))] += 1
        out[share] = n
        print(f'{share:.0%} of the days like the calls:', ', '.join(f'{k} {n[k] / runs:.0%}' for k in ('steady', 'uneven', 'between', 'open')), flush=True)
    return out


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == 'signs':
        L, wavdir, out = args[:3]
        write(out, list(pool(job_signs, [(r, wavdir) for r in rows_of(L)])))
    elif cmd == 'rulers':
        L, wavdir, signs, out = args[:4]
        ids = readable(signs)
        ways = WAYS if len(args) < 5 else tuple(args[4].split(','))
        jobs = [(r, wavdir, ways, len(args) > 5) for r in rows_of(L) if r['id'] in ids]
        write(out, [q for rows in pool(job_plant, jobs) for q in rows])
    elif cmd == 'shares': shares(rows_of(args[-1]))
    elif cmd == 'power': power(rows_of(args[-1]))
    elif cmd == 'read':
        L, wavdir, signs, rulers = args[:4]
        if '--i-have-published-the-plan' not in args:
            sys.exit('This reads the real ends. It runs only with --i-have-published-the-plan, after the plan is public.')
        ids = readable(signs)
        rows = [r for r in rows_of(L) if r['id'] in ids]
        got = list(pool(job_read, [(r, wavdir) for r in rows]))
        fin = float(np.mean([f for _, _, f, _ in got]))
        real = collections.defaultdict(list)
        for _, d, f, st in got:
            if f: real[d].append(st)
        R = rows_of(rulers)
        days = sorted(set(d for _, d, _, _ in got))            # C23
        print(f'{len(got)} readable ends on {len(days)} days, finished {fin:.0%}, finished ends on {len(real)} days')
        V = {}
        for way in WAYS:
            V[way] = v = verdict(real, *ruler_cells(R, way, days), days)
            print(f"{way:7s} real {v['share']:.0%} ({v['share_ci'][0]:.0%} to {v['share_ci'][1]:.0%}) | calls {v['calls']:.0%}, less {v['less_calls']:+.2f} "
                  f"({v['less_calls_ci'][0]:+.2f} to {v['less_calls_ci'][1]:+.2f}) | buzzes {v['buzzes']:.0%}, less {v['less_buzzes']:+.2f} "
                  f"({v['less_buzzes_ci'][0]:+.2f} to {v['less_buzzes_ci'][1]:+.2f}) | {v['reading']}" + ('  (no vote)' if way == 'own' else ''))
        print('READING:', final(V['mean'], V['beside'], fin))
        print('steady? one answer per end')
        for i, _, f, st in got: print(i, 'yes' if st else 'no', '' if f else '(not finished, not counted)')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
