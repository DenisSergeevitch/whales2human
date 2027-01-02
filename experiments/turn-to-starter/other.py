"""Is the faint train before a beginning the same whale, or another one from the same side? The same whale keeps its rhythm across the beginning, another one does not. Run from the root of the repository

    python3 other.py cut  LIST.json FOLDER JOBS                         fetch the minute after each beginning (LIST.json from gate.py pick)
    python3 other.py run  CLICKS LIST.json BEFORE AFTER OUT JOBS        BEFORE: folder of gate.py cut, AFTER: folder of other.py cut
    python3 other.py tell OUT                                           OUT also holds the tables of gate.py and beside.py"""
import collections, json, multiprocessing, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).parent)]
import gate, train
from gate import LIMIT, SPOT, rows, unit, week, write
from tracks import angle, recordings

FS, STEPS, NEAR, LATER = train.FS, 4, .15, 20.0       # steps between the last faint and the first loud click, at most; steps off a whole number that still count as one row; s after the beginning at which the loud train is cut in two
QUIET, LEAD, LONGEST = .06, .03, 1.4                  # s left out after and before each loud click; a longer pause than this many steps may hide a click of the beginner and is left out


def cut(list_, out, jobs):
    import inputs
    L, out, need = json.load(open(list_)), pathlib.Path(out), {}; out.mkdir(parents=True, exist_ok=True)
    for r in L["beginnings"]: need.setdefault(r["recording"], []).append((f"a-{r['recording']}-{r['begin']:.2f}", r["begin"] - 2, r["begin"] + 61))
    F = {k.split(".")[1]: v for k, v in inputs.listing(gate.SOUND).items() if "." in k}; todo = [(n, sorted(F[n], key=lambda f: not f[0].endswith(".flac"))[0], c, out) for n, c in sorted(need.items())]
    with multiprocessing.Pool(int(jobs)) as p: bad = [x for x in p.imap_unordered(gate.fetch, todo) if x]
    print(len(todo), "recordings, problems", len(bad), bad[:5])


def chain(y, v, pace, first, last, open_=None):
    """train.find between two seconds of this sound, if asked only inside the pieces of time `open_`: its times, or nothing if no train is found by the rule of the gate; and its times without that rule"""
    F, rest = train.ratio(y, v); F = F[:int(last * FS)].copy(); F[:int(first * FS)] = 0; k = train.peaks(F, train.LEAST, int(.02 * FS)); k = k[rest[k] < train.OTHER]; t = k / FS; none = np.zeros(0)
    if open_ is not None: k = k[np.any([(t > a) & (t < b) for a, b in open_], 0)] if open_ else k[:0]
    if len(k) < 3: return none, none
    t = k / FS; best, back = train.link(t, np.minimum(train.SLOPE * np.log(F[k]) - train.COST, 4.0), pace, train.WIDTH, train.SKIP, train.GAP); i = int(best.argmax()); s, on = best[i], []
    while i >= 0: on.append(i); i = back[i]
    t = t[on[::-1]]; return (t if s >= LIMIT and train.points(y, t, v) <= SPOT else none), t


def step(t, pace):
    """middle interval of these clicks, those of two or three steps divided"""
    d = np.diff(t); d = d[d > .2]; m = np.maximum(1, np.round(d / pace)); d = (d / m)[m <= 3]; return np.median(d) if len(d) >= 3 else np.nan


def rhythm(a, b, pace):
    """from the last click of a to the first of b, in steps: 1 if it is near a whole number, -1 if half a step or less, else 0. The step comes from the last 7 clicks of a and the first 7 of b"""
    s = np.sqrt(step(a[-7:], pace) * step(b[:7], pace)); d = (b[0] - a[-1]) / s if np.isfinite(s) else 0
    return None if not 0 < d < STEPS + .5 else -1 if d <= .5 else int(abs(d - max(1, round(d))) < NEAR)


def swapped(a, b, pace, g):
    """another whale would begin at any moment of the faint train: the loud clicks start up to 5 steps earlier, and faint ones after that moment are dropped. Mean of 40 tries"""
    s = step(b[:7], pace); r = []
    for u in g.uniform(0, 5 * s, 40) if np.isfinite(s) else ():
        c = a[a < b[0] - u - .05]; x = rhythm(c, b - u, pace) if len(c) > 6 else None
        if x is not None: r.append(x)
    return round(float(np.mean(r)), 3) if r else ""


def between(loud, pace):
    """the pieces of time between two loud clicks in a row, s"""
    d = np.diff(loud); out = []
    for i in range(len(d)):
        w = d[max(0, i - 3):i + 4]; w = w[abs(np.log(w / pace)) < .4]; s = np.median(w) if len(w) >= 3 else pace
        if .35 < d[i] < LONGEST * min(s, pace * 1.2): out.append((loud[i] + QUIET, loud[i + 1] - LEAD))
    return out


def real(a):
    b, before, after, loud = a; v, pace, g = train.axes(unit(b["bearing"], b["height"]), b["recording"]), b["pace"], np.random.default_rng(int(b["begin"] * 100))
    y = gate.before(before, b); z = train.band(np.load(after / f"a-{b['recording']}-{b['begin']:.2f}.npy"))[:, FS:]          # both: second 1 is 60 s before the first loud click, and that click
    had = chain(y, v, pace, 1, 51)[0]; r = dict(recording=b["recording"], begin=b["begin"], loud=b["loud"], before="yes" if len(had) else "no", rhythm="", swapped="", later="", open_s="", between="", between_added="")
    faint, on = chain(y, v, pace, 1, 60.95)[0], chain(z, v, pace, .99, 51)[1]                                                # the search before ends 0.05 s before the first loud click and cannot use it
    if len(faint) > 6 and len(on) > 6 and on[0] < 1.5:
        x = rhythm(faint - 60, on, pace)
        if x is not None: r.update(rhythm=x, swapped=swapped(faint - 60, on, pace, g))
    c = [x for x in loud if x >= 1 + LATER][:1]                                                                            # the same for a whale that surely is one: the loud train cut at one of its clicks
    if c:
        faint, on = chain(z, v, pace, .99, c[0] - .05)[0], chain(z, v, pace, c[0] - .01, 51)[1]
        if len(faint) > 6 and len(on) > 6 and on[0] < c[0] + .5: x = rhythm(faint, on, pace); r["later"] = "" if x is None else x
    w = between(loud, pace); r["open_s"] = round(sum(max(0, q - p) for p, q in w), 1); r["between"] = "yes" if len(chain(z, v, pace, 1, 51, w)[0]) else "no"; more = z.copy()
    for t in had:                                                                                                          # as if the faint whale had clicked on: its clicks, cut out before, put into the minute after
        k = int(round(t * FS)) - gate.PRE
        if k > 0: more[:, k:k + len(gate.TAPER)] += y[:, k:k + len(gate.TAPER)] * gate.TAPER
    r["between_added"] = "yes" if len(chain(more, v, pace, 1, 51, w)[0]) else "no"; return r


def run(clicks, list_, before, after, out, jobs):
    L, before, after, out = json.load(open(list_)), pathlib.Path(before), pathlib.Path(after), pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    want = {b["recording"] for b in L["beginnings"]}; T = {n: (t, u) for n, t, u, w, l, slow, kind in recordings(pathlib.Path(clicks), gate.NAME) if n in want}
    def loud(b): t, u = T[b["recording"]]; k = (t >= b["begin"] - .001) & (t < b["begin"] + 52); return (t[k][angle(u[k], unit(b["bearing"], b["height"])) < 6] - b["begin"] + 1).tolist()
    with multiprocessing.Pool(int(jobs)) as pool: write(out / "rhythm.csv.gz", pool.map(real, [(b, before, after, loud(b)) for b in L["beginnings"]], chunksize=4))


def tell(out):
    out = pathlib.Path(out); R = rows(out / "rhythm.csv.gz"); key = lambda r: (r["recording"], round(float(r["begin"]), 2)); off = {key(r): float(r["off"]) for r in rows(out / "beginnings.csv.gz") if r["turned"] == "0"}; noisy = {key(r): int(r["noisy_s"]) >= 10 for r in rows(out / "beside.csv.gz")}
    g = np.random.default_rng(0); W = np.array([week(r["recording"]) for r in R]); by = [np.flatnonzero(W == w) for w in np.unique(W)]; draws = [np.concatenate([by[i] for i in g.integers(len(by), size=len(by))]) for _ in range(4000)]; num = lambda k: np.array([float(r[k] or "nan") for r in R])
    x, s, l = num("rhythm"), num("swapped"), num("later"); x[np.isnan(s)] = np.nan; s[np.isnan(x)] = np.nan; yes = lambda k: np.array([r[k] == "yes" for r in R]); had, q, m = yes("before"), yes("between"), yes("between_added"); o, z = np.array([off[key(r)] for r in R]), np.array([noisy[key(r)] for r in R])
    say = lambda v: f"{np.mean(v == 1):.0%} in one row, {np.mean(v == -1):.0%} half a step or less, mean {np.mean(v):+.2f} of {len(v)}"; ok = lambda v: v[~np.isnan(v)]; ci = lambda f: "{:.0%} to {:.0%}".format(*np.nanpercentile([f(d) for d in draws], (2.5, 97.5)))
    print(f"From the last faint click to the first loud one:\n   the same whale (its loud train cut {LATER:.0f} s after the beginning): {say(ok(l))}\nThe same whale, as a share of the faint trains whose rhythm can be read (95% over weeks):")
    for name, k in (("all", x < 9), ("not after a noise", ~z), ("faint train within 3 degrees", had & (o <= 3)), ("faint train 3 to 5 degrees off", had & (o > 3)), ("found only in the last 10 s, not counted by the gate", ~had)):
        f = lambda i: (np.nanmean(x[i[k[i]]]) - np.nanmean(s[i[k[i]]])) / (np.nanmean(l[i]) - np.nanmean(s[i[k[i]]])); print(f"   {name}: {f(np.arange(len(R))):.0%} ({ci(f)}). {say(ok(x[k]))}, another whale (loud clicks moved) {np.nanmean(s[k]):+.2f}")
    f = lambda i: (q[i[had[i]]].mean() - q[i[~had[i]]].mean()) / (m[i[had[i]]].mean() - q[i[~had[i]]].mean())
    print(f"\nNo vote. A second train between the loud clicks, middle one {np.median(num('open_s')):.0f} of 50 s searched: with a faint train before {q[had].mean():.0%} of {had.sum()}, without {q[~had].mean():.0%} of {(~had).sum()}. If the faint whale had clicked on: {m[had].mean():.0%}\n   so clicking on beside the beginner: {f(np.arange(len(R))):.0%} of the faint trains ({ci(f)})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["cut"]: cut(*a[1:])
    elif a[:1] == ["run"]: run(*a[1:])
    elif a[:1] == ["tell"]: tell(a[1])
    else: sys.exit(__doc__)
