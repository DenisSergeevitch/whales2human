"""T-339 · Does a feeding buzz forecast another whale's next minute?

Pools every pair of separately tagged Norwegian sperm whales and places the
result between whales tagged on different dates and two tags on one animal.
Plan: experiments/buzz-copy-plan.md. Inputs stay outside the checkout.

    python3 -I experiments/buzz_copy.py D [--details] [--explore] [--fast]

D holds the unchanged S148M `Manuscript_mtab_etab.Rd` and S160W
`Supplementary_data.Rdata`. Needs numpy and rdata.
"""
import argparse
import hashlib
import sys
import warnings
from pathlib import Path

import numpy as np

FILES = {
    "S148M": ("Manuscript_mtab_etab.Rd",
              "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
    "S160W": ("Supplementary_data.Rdata",
              "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"),
}
# date, source, recipients (also callers), callers only
DATES = [
    ("2005-07-18", "S148M", ["sw05_199a", "sw05_199b", "sw05_199c"], []),
    ("2017-07-01", "S148M", ["sw17_182a", "sw17_182b"], []),
    ("2017-07-05", "S148M", ["sw17_186a", "sw17_186b"], []),
    ("2019-08-29", "S160W", ["sw19_241a", "sw19_241b"], []),
    ("2019-09-02", "S160W", ["sw19_244a", "sw19_245a"], []),
    ("2019-09-12", "S160W", ["sw19_254a", "sw19_255b", "sw19_255c"], ["sw19_255d"]),
    ("2019-09-16", "S160W", ["sw19_259a", "sw19_259b"], []),
]
SAME_ANIMAL = [("2019-09-05", "S160W", "sw19_248a", "sw19_248b"),
               ("2019-09-07", "S160W", "sw19_250a", "sw19_250b")]
SEED = 20261220
GRID = [0.0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15, 0.20]
EPS = 1e-6
REASONS = ["no own history", "own buzz or depth unknown", "no cue row",
           "cue buzz unknown", "not baseline", "eligible"]


class Tag:
    """One deployment on its own 60 s grid."""

    def __init__(self, name, t, buzz, depth, base, rng_km=None):
        order = np.argsort(t)
        self.name = name
        self.t = np.asarray(t, float)[order]
        self.b = np.asarray(buzz, float)[order]
        self.z = np.asarray(depth, float)[order]
        self.base = np.asarray(base, bool)[order]
        self.km = None if rng_km is None else np.asarray(rng_km, float)[order]
        if np.any(np.abs(np.diff(self.t) - 60.0) > 0.5):
            raise ValueError(f"{name}: rows are not on a 60 s grid")
        self.n = len(self.t)
        self.date = np.datetime64(int(self.t[0]), "s").astype("datetime64[D]")

    def moved(self, seconds):
        """A copy placed at another time, for the stranger comparison."""
        return Tag(self.name, self.t + seconds, self.b, self.z, self.base)


def load(folder):
    import rdata
    tags = {}
    for source, (name, digest) in FILES.items():
        path = Path(folder) / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name}: unexpected SHA-256")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            data = rdata.conversion.convert(rdata.parser.parse_file(path))
        m = data["mtab"]
        if source == "S148M":
            who = m["Tag_ID"].astype(str).to_numpy()
            t = m["Start_UTC"].to_numpy(float)
            n = m["nBUZZ"].to_numpy(float)
            buzz = np.where(np.isnan(n), np.nan, (n > 0).astype(float))
            base = m["Session"].astype(str).to_numpy() == "Baseline"
            km = None
        else:
            who = m["ind"].astype(str).to_numpy()
            t = m["datetime"].to_numpy(float)
            buzz = m["BUZZ_pres"].to_numpy(float)
            base = np.asarray(data["fitBool_baseline"]).astype(bool)
            km = m["SL_hrange_min"].to_numpy(float)
        z = m["depth_first"].to_numpy(float)
        for tag in sorted(set(who)):
            pick = who == tag
            tags[tag] = (source, Tag(tag, t[pick], buzz[pick], z[pick], base[pick],
                                     None if km is None else km[pick]))
    return tags


def cue_index(u, t0, lag):
    """Row of the caller for target start u. lag 1 is the latest finished minute."""
    if lag >= 1:
        return np.floor((u - 60.0 * lag - t0) / 60.0 + EPS).astype(int)
    if lag == 0:
        return np.floor((u + 30.0 - t0) / 60.0 + EPS).astype(int)
    return np.ceil((u - 60.0 * lag - t0) / 60.0 - EPS).astype(int)


def strata(b, z, depth=True):
    """Stratum code from the recipient's own state. Entry i uses rows i, i-1, i-2."""
    code = np.full(len(b), -1)
    h1, h2 = b[1:-1], b[:-2]
    ok = ~np.isnan(b[2:]) & ~np.isnan(h1) & ~np.isnan(h2)
    c = np.zeros(len(b) - 2, int)
    c[ok] = (h1[ok] * 2 + h2[ok]).astype(int)
    if depth:
        z1, z0 = z[2:], z[1:-1]
        ok &= ~np.isnan(z1) & ~np.isnan(z0)
        step = np.where(ok, z1 - z0, 0.0)
        trend = np.where(step > 10, 1, np.where(step < -10, 2, 0))
        c = (c * 2 + np.where(ok, z1 >= 20, False).astype(int)) * 3 + trend
    code[2:] = np.where(ok, c, -1)
    return code


def depth_class(z):
    """0 near the surface, 1 to 3 by thirds of the tag's own submerged depths."""
    cut = np.nanquantile(z[z >= 20], [1 / 3, 2 / 3])
    cls = np.where(z < 20, 0, 1 + np.searchsorted(cut, z))
    return np.where(np.isnan(z), -1, cls)


def view(a, b, lag=1, baseline=True, depth=True, rot=0, last3=False,
         a_buzz=None, b_buzz=None, cdepth=False):
    """Eligible targets of recipient b with cue from caller a.

    Returns stratum code, cue, outcome and the first failed reason per b row.
    rot rotates the caller's rows. b_buzz replaces the recipient's buzz series.
    cdepth adds the caller's depth class at the cue minute to the strata.
    """
    ab = a.b if a_buzz is None else a_buzz
    abase = a.base
    if rot:
        ab, abase = np.roll(ab, rot), np.roll(abase, rot)
    bb = b.b if b_buzz is None else b_buzz
    code = strata(bb, b.z, depth)
    j = cue_index(b.t, a.t[0], lag)
    inside = (j >= 0) & (j < a.n)
    if last3:
        inside &= j >= 2
    jj = np.where(inside, j, 0)
    x = ab[jj]
    xbase = abase[jj]
    if last3:
        x3 = np.stack([ab[jj], ab[jj - 1], ab[jj - 2]])
        x = np.where(np.isnan(x3).any(0), np.nan, x3.max(0))
        xbase = abase[jj] & abase[jj - 1] & abase[jj - 2]
    if cdepth:
        cls = depth_class(a.z)
        cls = (np.roll(cls, rot) if rot else cls)[jj]
        x = np.where(cls < 0, np.nan, x)
        code = np.where(code < 0, -1, code * 4 + np.maximum(cls, 0))
    reason = np.full(b.n, 5)
    own_base = b.base.copy()
    own_base[1:] &= b.base[:-1]
    own_base[2:] &= b.base[:-2]
    if baseline:
        reason[~(own_base & xbase)] = 4
    reason[np.isnan(x)] = 3
    reason[~inside] = 2
    reason[code < 0] = 1
    reason[:2] = 0
    ok = reason == 5
    return code[ok], x[ok].astype(int), bb[ok].astype(int), reason


def mh(code, x, y):
    """Mantel-Haenszel numerator and weight plus the 2 x 2 counts."""
    size = int(code.max()) + 1 if len(code) else 1
    n1 = np.bincount(code[x == 1], minlength=size).astype(float)
    n0 = np.bincount(code[x == 0], minlength=size).astype(float)
    y1 = np.bincount(code[(x == 1) & (y == 1)], minlength=size).astype(float)
    y0 = np.bincount(code[(x == 0) & (y == 1)], minlength=size).astype(float)
    use = (n1 > 0) & (n0 > 0)
    w = np.where(use, n1 * n0 / np.where(use, n1 + n0, 1), 0.0)
    num = np.sum(w[use] * (y1[use] / n1[use] - y0[use] / n0[use]))
    table = np.array([y1.sum(), n1.sum() - y1.sum(), y0.sum(), n0.sum() - y0.sum()])
    return num, w.sum(), table


def ordered_pairs(tags):
    """[(date, caller, recipient)] for the seven dates."""
    out = []
    for date, _, both, callers in DATES:
        for b in both:
            for a in both + callers:
                if a != b:
                    out.append((date, tags[a][1], tags[b][1]))
    return out


def score(pairs, rots=None, **kw):
    """Per-date numerator, weight and counts. rots maps caller name to rotation."""
    dates = [d[0] for d in DATES]
    num = np.zeros(len(dates))
    den = np.zeros(len(dates))
    tab = np.zeros((len(dates), 4))
    for date, a, b in pairs:
        rot = 0 if rots is None else rots[a.name]
        code, x, y, _ = view(a, b, rot=rot, **kw)
        n, w, t = mh(code, x, y)
        i = dates.index(date)
        num[i] += n
        den[i] += w
        tab[i] += t
    return num, den, tab


def ratio(num, den):
    return float(num / den) if den > 0 else float("nan")


def draw_rots(rng, pairs):
    names = sorted({a.name: a for _, a, _ in pairs}.items())
    return {name: int(rng.integers(30, a.n - 29)) for name, a in names}


def null_draws(pairs, draws, seed, lags=(1,), **kw):
    """Shared-day null: rotate each caller. Returns num, den [lag, draw, date]."""
    rng = np.random.default_rng(seed)
    num = np.zeros((len(lags), draws, len(DATES)))
    den = np.zeros_like(num)
    for r in range(draws):
        rots = draw_rots(rng, pairs)
        for i, lag in enumerate(lags):
            num[i, r], den[i, r], _ = score(pairs, rots, lag=lag, **kw)
    return num, den


def tail(null, obs):
    return (1 + int(np.sum(null >= obs - 1e-12))) / (1 + len(null))


def synchrony(a, b, draws, seed):
    """Depth correlation at overlapping baseline minutes and its rotation tail."""
    j = cue_index(b.t, a.t[0], 0)
    ok = (j >= 0) & (j < a.n)
    jj = np.where(ok, j, 0)

    def corr(rot):
        az, ab = np.roll(a.z, rot)[jj], np.roll(a.base, rot)[jj]
        use = ok & ab & b.base & ~np.isnan(az) & ~np.isnan(b.z)
        if use.sum() < 30 or az[use].std() == 0 or b.z[use].std() == 0:
            return np.nan, int(use.sum())
        return float(np.corrcoef(az[use], b.z[use])[0, 1]), int(use.sum())

    obs, n = corr(0)
    rng = np.random.default_rng(seed)
    null = np.array([corr(int(rng.integers(30, a.n - 29)))[0] for _ in range(draws)])
    null = null[~np.isnan(null)]
    return obs, n, (1 + int(np.sum(np.abs(null) >= abs(obs)))) / (1 + len(null))


def dive_starts(tag):
    """Start times and lengths in minutes of runs of at least ten minutes at 20 m
    or deeper that lie inside the record."""
    deep = np.nan_to_num(tag.z, nan=0.0) >= 20
    edge = np.flatnonzero(np.diff(np.concatenate([[False], deep, [False]]).astype(int)))
    runs = [(tag.t[i], j - i) for i, j in zip(edge[::2], edge[1::2])
            if j - i >= 10 and i > 0 and j < tag.n]
    return np.array([r[0] for r in runs]), np.array([r[1] for r in runs])


def planted(pairs, c, draws, seed):
    """Pooled RD when the recipient copies a rotated caller with probability c."""
    rng = np.random.default_rng(seed)
    out = np.zeros(draws)
    for r in range(draws):
        rots = draw_rots(rng, pairs)
        num = den = 0.0
        for _, a, b in pairs:
            ab = np.roll(a.b, rots[a.name])
            j = cue_index(b.t, a.t[0], 1)
            inside = (j >= 0) & (j < a.n)
            x = np.where(inside, ab[np.where(inside, j, 0)], np.nan)
            copy = (rng.random(b.n) < c) & ~np.isnan(x) & ~np.isnan(b.b)
            fake = np.where(copy, x, b.b)
            code, xs, ys, _ = view(a, b, rot=rots[a.name], b_buzz=fake)
            n, w, _ = mh(code, xs, ys)
            num += n
            den += w
        out[r] = ratio(num, den)
    return out


def strangers(tags, min_targets=100):
    """Each recipient with callers recorded at least two days away, same clock time."""
    rows = []
    num = den = 0.0
    for date, source, both, _ in DATES:
        for bname in both:
            b = tags[bname][1]
            for aname, (asource, a) in sorted(tags.items()):
                gap = abs((a.date - b.date).astype(int))
                if asource != source or gap < 2:
                    continue
                days = np.round(((b.t[0] + b.t[-1]) - (a.t[0] + a.t[-1])) / 2 / 86400.0)
                code, x, y, _ = view(a.moved(days * 86400.0), b)
                if len(x) < min_targets:
                    continue
                n, w, _ = mh(code, x, y)
                if w > 0:
                    rows.append((aname, bname, len(x), n / w))
                    num += n
                    den += w
    return rows, ratio(num, den)


def lag0_agreement(a, b, baseline):
    code, x, y, _ = view(a, b, lag=0, baseline=baseline)
    n, w, t = mh(code, x, y)
    p1 = t[0] / max(t[0] + t[1], 1)
    p0 = t[2] / max(t[2] + t[3], 1)
    return len(x), p1, p0, ratio(n, w)


def separation(a, b):
    """Sonar sessions shared by two tags: minutes, closest source approach to each
    whale so far (km) at the last shared minute, and the largest gap between the two.

    SL_hrange_min is stored as 25 km minus the minimum source distance since the
    session began, and is 0 outside sessions. When the source was closest to the
    nearer whale, the other whale was at least its own minimum away, so the gap
    is a lower bound on the distance between the whales at that moment.
    """
    j = cue_index(b.t, a.t[0], 0)
    ok = (j >= 0) & (j < a.n)
    va, vb = np.where(ok, a.km[np.where(ok, j, 0)], 0.0), b.km
    both = (va > 0) & (vb > 0)
    edge = np.flatnonzero(np.diff(np.concatenate([[False], both, [False]]).astype(int)))
    out = []
    for i, k in zip(edge[::2], edge[1::2]):
        da, db = 25.0 - va[i:k], 25.0 - vb[i:k]
        out.append((k - i, da[-1], db[-1], float(np.max(np.abs(da - db)))))
    return out


def rolled(tag, rot):
    """The whole tag rotated in place, so that both roles of a pair see one alignment."""
    return Tag(tag.name, tag.t, np.roll(tag.b, rot), np.roll(tag.z, rot), np.roll(tag.base, rot))


def swap_overlap(pairs):
    """Per date: forward minute pairs, backward minute pairs, and forward pairs that
    recur backward with the roles swapped (same two rows, cue and outcome exchanged)."""
    by_name = {(a.name, b.name): (a, b) for _, a, b in pairs}
    out = {}

    def rows(a, b, lag):
        r = np.flatnonzero(view(a, b, lag=lag)[3] == 5)
        return r, cue_index(b.t[r], a.t[0], lag)

    for date, a, b in pairs:
        r, j = rows(a, b, 1)
        cell = out.setdefault(date, [0, 0, 0])
        cell[0] += len(r)
        cell[1] += len(rows(a, b, -1)[0])
        if (b.name, a.name) in by_name:
            r2, j2 = rows(b, a, -1)             # recipient a, cue from b's first later minute
            back = dict(zip(r2.tolist(), j2.tolist()))
            cell[2] += sum(back.get(int(jj)) == int(rr) for rr, jj in zip(r, j))
    return out


def both_cues(a, b):
    """Recipient b held fixed. Forward and reversed Mantel-Haenszel pieces on the targets
    that are eligible with either cue: minutes, forward num and weight, reversed num and weight."""
    cf, xf, yf, rf = view(a, b, lag=1)
    cr, xr, yr, rr = view(a, b, lag=-1)
    of, orr = rf == 5, rr == 5
    common = of & orr
    kf, kr = common[of], common[orr]
    nf, wf, _ = mh(cf[kf], xf[kf], yf[kf])
    nr, wr, _ = mh(cr[kr], xr[kr], yr[kr])
    return int(common.sum()), nf, wf, nr, wr


def fixed_recipient(get):
    """One row per ordered pair of DATES from the tags returned by get(name):
    [minutes, forward num, weight, reversed num, weight, primary forward num, weight]."""
    out = []
    for _, _, both, callers in DATES:
        for bname in both:
            for aname in both + callers:
                if aname != bname:
                    a, b = get(aname), get(bname)
                    code, x, y, _ = view(a, b)
                    n, w, _ = mh(code, x, y)
                    out.append(list(both_cues(a, b)) + [n, w])
    return np.array(out, float)


def lead_summary(rows):
    """Forward minus reversed per ordered pair, the weighted mean of its absolute value,
    and the pooled forward minus reversed on the same minutes."""
    with np.errstate(invalid="ignore", divide="ignore"):
        d = rows[:, 1] / rows[:, 2] - rows[:, 3] / rows[:, 4]
    ok = ~np.isnan(d)
    s = float(np.sum(rows[ok, 2] * np.abs(d[ok])) / np.sum(rows[ok, 2]))
    pooled = ratio(rows[:, 1].sum(), rows[:, 2].sum()) - ratio(rows[:, 3].sum(), rows[:, 4].sum())
    return d, s, pooled


def one_way(tags, c, rng):
    """Every tag rotated; on each date one whale leads and the others copy its last
    finished minute with probability c. The leader copies nobody."""
    cur = {}
    for _, _, both, callers in DATES:
        every = both + callers
        lead = every[int(rng.integers(len(every)))]
        for name in every:
            cur[name] = rolled(tags[name][1], int(rng.integers(30, tags[name][1].n - 29)))
        top = cur[lead]
        for name in every:
            if name == lead:
                continue
            t = cur[name]
            j = cue_index(t.t, top.t[0], 1)
            inside = (j >= 0) & (j < top.n)
            x = np.where(inside, top.b[np.where(inside, j, 0)], np.nan)
            copy = (rng.random(t.n) < c) & ~np.isnan(x) & ~np.isnan(t.b)
            cur[name] = Tag(t.name, t.t, np.where(copy, x, t.b), t.z, t.base)
    return cur


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true", help="per ordered pair and stratum")
    parser.add_argument("--explore", action="store_true", help="post hoc checks, labeled")
    parser.add_argument("--fast", action="store_true", help="200 null and 100 planted draws")
    args = parser.parse_args()
    n_null, n_plant, n_side = (200, 100, 100) if args.fast else (2000, 500, 500)
    tags = load(args.folder)
    pairs = ordered_pairs(tags)
    dates = [d[0] for d in DATES]

    unique = sum(len(set().union(*[np.flatnonzero(view(a, b)[3] == 5).tolist()
                                    for d, a, b in pairs if b.name == name]))
                 for name in sorted({b.name for _, _, b in pairs}))
    print(f"{len(pairs)} ordered pairs, {unique} distinct recipient minutes eligible")
    print("== inventory of recipient minutes by first failed check")
    print("date", *[r.replace(" ", "_") for r in REASONS])
    total = np.zeros(6, int)
    for date in dates:
        count = np.zeros(6, int)
        for d, a, b in pairs:
            if d == date:
                count += np.bincount(view(a, b)[3], minlength=6)
        total += count
        print(date, *count)
    print("all", *total)

    num, den, tab = score(pairs)
    print("\n== primary: caller's latest finished minute, baseline rows")
    print("date targets cue_buzz:buzz cue_buzz:none no_cue:buzz no_cue:none RD status")
    status = []
    for i, date in enumerate(dates):
        t = tab[i].astype(int)
        short = t.sum() < 100 or t[0] + t[1] < 10 or t[2] + t[3] < 10
        status.append("abstain" if short else "scored")
        print(date, t.sum(), *t, f"{ratio(num[i], den[i]):+.4f}", status[-1])
    keep = np.array([s == "scored" for s in status])
    obs = ratio(num[keep].sum(), den[keep].sum())
    t = tab[keep].sum(0).astype(int)
    print("pooled", t.sum(), *t, f"{obs:+.4f}")
    print(f"raw rates: after a cue buzz {t[0] / (t[0] + t[1]):.4f}, "
          f"after none {t[2] / (t[2] + t[3]):.4f}")
    equal = float(np.mean([ratio(num[i], den[i]) for i in np.flatnonzero(keep)]))
    print(f"equal-date mean RD {equal:+.4f}")

    if args.details:
        print("\n== ordered pairs")
        print("date caller recipient targets cue_buzz:buzz cue_buzz:none no_cue:buzz no_cue:none RD")
        for date, a, b in pairs:
            code, x, y, _ = view(a, b)
            n, w, tt = mh(code, x, y)
            print(date, a.name, b.name, len(x), *tt.astype(int), f"{ratio(n, w):+.4f}")

    nnum, nden = null_draws(pairs, n_null, SEED, lags=(1, -1))
    null = nnum[0][:, keep].sum(1) / nden[0][:, keep].sum(1)
    p = tail(null, obs)
    q = np.quantile(null, [0.025, 0.05, 0.5, 0.95, 0.975])
    print(f"\n== shared-day null, {n_null} rotations")
    print(f"null mean {null.mean():+.4f} sd {null.std():.4f} "
          f"q2.5 {q[0]:+.4f} q5 {q[1]:+.4f} q95 {q[3]:+.4f} q97.5 {q[4]:+.4f}")
    two = min(1.0, 2 * min(p, tail(-null, -obs)))
    print(f"observed {obs:+.4f} one-sided p {p:.4f} two-sided p {two:.4f}")

    positive = int(sum(ratio(num[i], den[i]) > 0 for i in np.flatnonzero(keep)))
    print(f"\n== consistency: RD > 0 on {positive} of {len(dates)} dates "
          f"({int(keep.sum())} scored)")
    lodo_ok = True
    for i in np.flatnonzero(keep):
        rest = keep.copy()
        rest[i] = False
        o = ratio(num[rest].sum(), den[rest].sum())
        pn = tail(nnum[0][:, rest].sum(1) / nden[0][:, rest].sum(1), o)
        lodo_ok &= o > 0 and pn <= 0.05
        print(f"without {dates[i]} RD {o:+.4f} p {pn:.4f}")

    rnum, rden, _ = score(pairs, lag=-1)
    rev = ratio(rnum[keep].sum(), rden[keep].sum())
    nrev = nnum[1][:, keep].sum(1) / nden[1][:, keep].sum(1)
    pdiff = tail(null - nrev, obs - rev)
    print("\n== time reversed: caller's first minute after the target ends")
    print(f"reversed RD {rev:+.4f} (null p {tail(nrev, rev):.4f}); "
          f"forward minus reversed {obs - rev:+.4f} p {pdiff:.4f}")

    print(f"\n== planted copy on rotated callers, {n_plant} draws each")
    print("copy_fraction mean_RD q05 q95 detection")
    q95 = np.quantile(null, 0.95)
    rows = []
    for k, c in enumerate(GRID):
        r = planted(pairs, c, n_plant, SEED + 1000 + k)
        rows.append((c, r.mean(), np.quantile(r, 0.05), np.quantile(r, 0.95),
                     float(np.mean(r > q95))))
        print(f"{c:.3f} {rows[-1][1]:+.4f} {rows[-1][2]:+.4f} {rows[-1][3]:+.4f} "
              f"{rows[-1][4]:.3f}")
    c_up = None
    for k in range(len(GRID) - 1, -1, -1):
        if obs < rows[k][2]:
            c_up = GRID[k]
        else:
            break
    limit = next((c for c, *_, det in rows if c > 0 and det >= 0.8), None)
    det05 = rows[GRID.index(0.05)][4]
    print(f"95% upper bound on the copy fraction: "
          f"{'above the grid' if c_up is None else f'{c_up:.3f}'}")
    print(f"detection at 0.05: {det05:.3f}; smallest grid value detected "
          f"at 0.80 or more: {limit}")

    print("\n== strangers: callers recorded at least two days away, same clock time")
    srows, spooled = strangers(tags)
    sv = np.array([r[3] for r in srows])
    print(f"{len(srows)} stranger pairs, pooled RD {spooled:+.4f}, mean {sv.mean():+.4f}, "
          f"sd {sv.std():.4f}, central 95% {np.quantile(sv, .025):+.4f} to "
          f"{np.quantile(sv, .975):+.4f}")
    if args.details:
        for row in srows:
            print("stranger", row[0], row[1], row[2], f"{row[3]:+.4f}")

    print("\n== same animal: two tags on one whale, all rows")
    print("date caller recipient lag0_n P(buzz|buzz) P(buzz|none) lag0_raw_diff "
          "lag1_n lag1_raw_diff lag1_RD lag1_weight")
    for date, _, one, two_ in SAME_ANIMAL:
        for a, b in ((tags[one][1], tags[two_][1]), (tags[two_][1], tags[one][1])):
            n0, p1, p0, _ = lag0_agreement(a, b, False)
            code, x, y, _ = view(a, b, baseline=False)
            n, w, t1 = mh(code, x, y)
            raw = t1[0] / max(t1[0] + t1[1], 1) - t1[2] / max(t1[2] + t1[3], 1)
            print(date, a.name, b.name, n0, f"{p1:.4f}", f"{p0:.4f}", f"{p1 - p0:+.4f}",
                  len(x), f"{raw:+.4f}", f"{ratio(n, w):+.4f}", f"{w:.1f}")
    print("separate whales, same reference values, baseline rows")
    for raw_lag in (0, 1):
        t0 = score(pairs, lag=raw_lag)[2][keep].sum(0)
        print(f"lag {raw_lag}: targets {int(t0.sum())} P(buzz|buzz) {t0[0] / (t0[0] + t0[1]):.4f} "
              f"P(buzz|none) {t0[2] / (t0[2] + t0[3]):.4f} "
              f"raw diff {t0[0] / (t0[0] + t0[1]) - t0[2] / (t0[2] + t0[3]):+.4f}")
    if args.details:
        for date, a, b in pairs:
            n0, p1, p0, rd0 = lag0_agreement(a, b, True)
            print("lag0", date, a.name, b.name, n0, f"{p1:.4f}", f"{p0:.4f}", f"{rd0:+.4f}")

    print("\n== listed in advance, not used for the verdict")

    def side(label, sel=None, **kw):
        use = keep if sel is None else sel
        n1, d1, t1 = score(pairs, **kw)
        o = ratio(n1[use].sum(), d1[use].sum())
        nn, nd = null_draws(pairs, n_side, SEED + 7, **kw)
        nl = nn[0][:, use].sum(1) / nd[0][:, use].sum(1)
        print(f"{label}: targets {int(t1[use].sum())} RD {o:+.4f} one-sided p {tail(nl, o):.4f} "
              f"null q95 {np.quantile(nl, .95):+.4f}")

    side("all rows with known buzz", sel=np.ones(len(dates), bool), baseline=False)
    no2005 = keep.copy()
    no2005[0] = False
    side("without 2005-07-18", sel=no2005)
    side("strata from own buzz history only", depth=False)
    side("cue = any buzz in last three finished minutes", last3=True)

    print("lag profile, baseline rows (lag in minutes, positive = caller earlier)")
    lags = list(range(-15, 16))
    pn, pd_ = null_draws(pairs, n_side, SEED + 11, lags=tuple(lags))
    print("lag targets RD null_q2.5 null_q97.5")
    for i, lag in enumerate(lags):
        n1, d1, t1 = score(pairs, lag=lag)
        nl = pn[i][:, keep].sum(1) / pd_[i][:, keep].sum(1)
        print(lag, int(t1[keep].sum()), f"{ratio(n1[keep].sum(), d1[keep].sum()):+.4f}",
              f"{np.quantile(nl, .025):+.4f}", f"{np.quantile(nl, .975):+.4f}")

    print("separation audit, 2019, sonar sessions shared by both tags (corrected, see plan log 6)")
    print("date first second minutes closest_to_first_km closest_to_second_km apart_at_least_km")
    seen = set()
    for date, a, b in pairs:
        key = tuple(sorted((a.name, b.name)))
        if a.km is None or b.km is None or key in seen:
            continue
        seen.add(key)
        one, two_ = tags[key[0]][1], tags[key[1]][1]
        sessions = separation(one, two_)
        for n, da, db, gap in sessions:
            print(date, *key, n, f"{da:.2f}", f"{db:.2f}", f"{gap:.2f}")
        if not sessions:
            print(date, *key, 0)

    print("\n== verdict by the frozen rule")
    cue = p <= 0.01 and positive >= 5 and lodo_ok and obs - rev > 0 and pdiff <= 0.05
    if cue:
        verdict = "CUE SUPPORTED"
    elif p <= 0.01:
        verdict = "TIMING ASSOCIATION WITHOUT A CUE"
    elif c_up is not None and c_up <= 0.05 and det05 >= 0.8:
        verdict = "REFUTED AT THE 5% SCALE"
    elif c_up is not None and limit is not None and c_up <= limit:
        verdict = f"REFUTED AT COPY FRACTION {limit}"
    else:
        verdict = "INCONCLUSIVE"
    if obs < 0 and two <= 0.01:
        verdict += " (unpredicted reversal, exploratory)"
    print(verdict)

    if not args.explore:
        return 0
    print("\n== EXPLORATORY, added after the first score. Not part of the frozen plan.")
    print("-- do the two whales dive in step? depth correlation, overlapping baseline minutes")
    print("date pair minutes depth_r rotation_p")
    in_step = set()
    done = set()
    for date, a, b in pairs:
        key = tuple(sorted((a.name, b.name)))
        if key in done or "sw19_255d" in key:
            continue
        done.add(key)
        r, n, pr = synchrony(a, b, n_side * 2, SEED + 21)
        if r > 0 and pr <= 0.01:
            in_step.add(date)
        print(date, "+".join(key), n, f"{r:+.3f}", f"{pr:.4f}")
    step = np.array([d in in_step for d in dates])
    print("dates with a positive depth correlation at p <= .01:", sorted(in_step))
    print("dive starts of the second tag minus the nearest start of the first, minutes")
    for one, two_ in (("sw19_241a", "sw19_241b"), ("sw19_259a", "sw19_259b"),
                      ("sw19_254a", "sw19_255b")):
        a, b = tags[one][1], tags[two_][1]
        lo, hi = max(a.t[0], b.t[0]), min(a.t[-1], b.t[-1])
        (sa, la), (sb, lb) = [(x[(x >= lo) & (x <= hi)], n[(x >= lo) & (x <= hi)])
                              for x, n in (dive_starts(a), dive_starts(b))]
        lags = [float(sb[np.argmin(np.abs(sb - x))] - x) / 60 for x in sa]
        print(one, two_, f"dives {len(sa)} and {len(sb)},",
              f"median length {np.median(la):.0f} and {np.median(lb):.0f} min,",
              f"median start to start {np.median(np.diff(sa)) / 60:.0f} and "
              f"{np.median(np.diff(sb)) / 60:.0f} min:", *[f"{v:+.0f}" for v in lags])

    def block(label, sel, sub=None, **kw):
        use_pairs = pairs if sub is None else sub
        n1, d1, t1 = score(use_pairs, **kw)
        o = ratio(n1[sel].sum(), d1[sel].sum())
        nn, nd = null_draws(use_pairs, n_null, SEED + 31, **kw)
        nl = nn[0][:, sel].sum(1) / nd[0][:, sel].sum(1)
        print(f"{label}: targets {int(t1[sel].sum())} RD {o:+.4f} one-sided p {tail(nl, o):.4f} "
              f"null sd {nl.std():.4f}")
        return o, nl, n1, d1

    print("-- split by diving in step")
    block("dates diving in step", keep & step)
    o_rest, nl_rest, _, _ = block("all other dates", keep & ~step)
    rest_pairs = [pr_ for pr_ in pairs if pr_[0] not in in_step]
    q95r = np.quantile(nl_rest, 0.95)
    print("planted copy on the other dates only: copy_fraction mean_RD q05 detection")
    upper = None
    table = []
    for k, c in enumerate(GRID):
        r = planted(rest_pairs, c, n_plant, SEED + 2000 + k)
        table.append((c, r.mean(), np.quantile(r, 0.05), float(np.mean(r > q95r))))
        print(f"{c:.3f} {table[-1][1]:+.4f} {table[-1][2]:+.4f} {table[-1][3]:.3f}")
    for k in range(len(GRID) - 1, -1, -1):
        if o_rest < table[k][2]:
            upper = GRID[k]
        else:
            break
    print("95% upper bound on the copy fraction, other dates:",
          "above the grid" if upper is None else f"{upper:.3f}")

    print("-- add the caller's depth class at the cue minute to the strata (255d cannot call)")
    deep_pairs = [pr_ for pr_ in pairs if pr_[1].name != "sw19_255d"]
    _, _, n1, d1 = block("all dates", keep, deep_pairs, cdepth=True)
    for i in np.flatnonzero(keep):
        print(" ", dates[i], f"RD {ratio(n1[i], d1[i]):+.4f}")
    block("dates diving in step", keep & step, deep_pairs, cdepth=True)
    rn, rd_, _ = score(deep_pairs, cdepth=True, lag=-1)
    print(f"time reversed with caller depth: all {ratio(rn[keep].sum(), rd_[keep].sum()):+.4f} "
          f"in step {ratio(rn[keep & step].sum(), rd_[keep & step].sum()):+.4f}")
    _, _, n0, d0 = block("same pairs without caller depth", keep, deep_pairs)

    print("-- lag profile by date, baseline rows (RD; lag positive = caller earlier)")
    print("lag", *dates)
    for lag in range(-15, 16):
        n1, d1, _ = score(pairs, lag=lag)
        print(lag, *[f"{ratio(n1[i], d1[i]):+.3f}" for i in range(len(dates))])
    with np.errstate(invalid="ignore", divide="ignore"):
        print("null sd at lag 1 by date", *[f"{np.nanstd(nnum[0][:, i] / nden[0][:, i]):.3f}"
                                             for i in range(len(dates))])
    print("-- forward and time reversed by date")
    print("date forward reversed")
    for i in range(len(dates)):
        print(dates[i], f"{ratio(num[i], den[i]):+.4f}", f"{ratio(rnum[i], rden[i]):+.4f}")

    print("\n== REVIEW, added after the maintainer's review of f5739c3. Not part of the frozen plan.")
    print("-- the pooled time reversal reuses the forward minute pairs with the roles swapped")
    print("date forward_pairs backward_pairs forward_pairs_also_backward_with_roles_swapped")
    over = swap_overlap(pairs)
    for date in dates:
        print(date, *over[date])
    tot = np.sum([over[d_] for d_ in dates], axis=0)
    print("all", *tot, f"share {tot[2] / tot[0]:.4f}")

    print("-- recipient held fixed: the same minutes of B, cue from A's latest finished minute "
          "or from A's first minute after B's ends")
    order = [(d_, a_, b_) for d_, _, both, callers in DATES for b_ in both
             for a_ in both + callers if a_ != b_]
    seen_rows = fixed_recipient(lambda name: tags[name][1])
    d_obs, s_obs, pooled_obs = lead_summary(seen_rows)
    every = sorted({name for _, _, both, callers in DATES for name in both + callers})
    rngr = np.random.default_rng(SEED + 41)
    null_d = np.zeros((n_null, len(order)))
    null_s = np.zeros(n_null)
    null_pool = np.zeros(n_null)
    for r in range(n_null):
        turned = {name: rolled(tags[name][1], int(rngr.integers(30, tags[name][1].n - 29)))
                  for name in every}
        null_d[r], null_s[r], null_pool[r] = lead_summary(fixed_recipient(lambda name: turned[name]))
    print("date caller recipient minutes forward reversed forward_minus_reversed null_sd two_sided_p")
    low = 0
    for k, (date, aname, bname) in enumerate(order):
        nd = null_d[:, k][~np.isnan(null_d[:, k])]
        p2 = (1 + int(np.sum(np.abs(nd) >= abs(d_obs[k]) - 1e-12))) / (1 + len(nd))
        low += p2 <= 0.05
        row = seen_rows[k]
        print(date, aname, bname, int(row[0]), f"{ratio(row[1], row[2]):+.4f}",
              f"{ratio(row[3], row[4]):+.4f}", f"{d_obs[k]:+.4f}", f"{nd.std():.4f}", f"{p2:.4f}")
    print(f"minutes {int(seen_rows[:, 0].sum())}; pooled forward "
          f"{ratio(seen_rows[:, 1].sum(), seen_rows[:, 2].sum()):+.4f} reversed "
          f"{ratio(seen_rows[:, 3].sum(), seen_rows[:, 4].sum()):+.4f} difference {pooled_obs:+.4f} "
          f"(rotated sd {null_pool.std():.4f})")
    print(f"ordered pairs with two-sided p <= .05: {low} of {len(order)}")
    s95 = np.quantile(null_s, 0.95)
    print(f"weighted mean absolute difference {s_obs:.4f}; every tag rotated, {n_null} draws: "
          f"mean {null_s.mean():.4f} sd {null_s.std():.4f} q95 {s95:.4f} one-sided p {tail(null_s, s_obs):.4f}")

    print(f"-- planted one-way copy: on each date one whale leads and the others copy its "
          f"last finished minute, {n_plant} draws each")
    print("copy_fraction primary_score_mean primary_q05 pooled_forward_minus_reversed_mean "
          "mean_absolute_difference detection_by_it")
    way = []
    for k, c in enumerate(GRID):
        rngw = np.random.default_rng(SEED + 5000 + k)
        got = np.zeros((n_plant, 3))
        for r in range(n_plant):
            cur = one_way(tags, c, rngw)
            rows_ = fixed_recipient(lambda name: cur[name])
            _, s_, pooled_ = lead_summary(rows_)
            got[r] = [ratio(rows_[:, 5].sum(), rows_[:, 6].sum()), pooled_, s_]
        way.append((np.quantile(got[:, 0], 0.05), float(np.mean(got[:, 2] > s95)),
                    np.quantile(got[:, 2], 0.05)))
        print(f"{c:.3f} {got[:, 0].mean():+.4f} {way[-1][0]:+.4f} {got[:, 1].mean():+.4f} "
              f"{got[:, 2].mean():.4f} {way[-1][1]:.3f}")

    def grid_bound(value, column):
        up_ = None
        for k in range(len(GRID) - 1, -1, -1):
            if value < way[k][column]:
                up_ = GRID[k]
            else:
                break
        return "above the grid" if up_ is None else f"{up_:.3f}"

    print("one-way grid bound from the primary score:", grid_bound(obs, 0))
    print("one-way grid bound from the mean absolute difference:", grid_bound(s_obs, 2))
    print("smallest one-way fraction the mean absolute difference detects at 0.80 or more:",
          next((c for c, w_ in zip(GRID, way) if c > 0 and w_[1] >= 0.8), None))
    return 0


if __name__ == "__main__":
    sys.exit(main())
