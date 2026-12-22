"""T-373 · Does a whale time its next dive by another whale's dive rhythm?

Forecasts the length of a tagged sperm whale's next dive cycle from where it
stands in another tagged whale's cycle, against its own clock. Each date is
held out in turn. Plan: experiments/dive-phase-plan.md.

    python3 -I experiments/dive_phase.py D [--details] [--explore] [--fast]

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
DATES = [
    ("2005-07-18", "S148M", ["sw05_199a", "sw05_199b", "sw05_199c"]),
    ("2017-07-01", "S148M", ["sw17_182a", "sw17_182b"]),
    ("2017-07-05", "S148M", ["sw17_186a", "sw17_186b"]),
    ("2019-08-29", "S160W", ["sw19_241a", "sw19_241b"]),
    ("2019-09-02", "S160W", ["sw19_244a", "sw19_245a"]),
    ("2019-09-12", "S160W", ["sw19_254a", "sw19_255b", "sw19_255c"]),
    ("2019-09-16", "S160W", ["sw19_259a", "sw19_259b"]),
]
SKIP = {"sw19_255d"}            # left out by the plan; see the review section
SEED = 20261221
GRID = [0, 1, 2, 3, 5, 8, 12]   # planted largest shift per cycle, minutes
FLOOR = 8                       # cases for a date to score
EPS = 1e-6
REASONS = ["fewer than two earlier cycles", "depth missing", "caller not recording",
           "no caller reference", "caller period unknown", "caller off rhythm",
           "not baseline", "eligible"]
BANDS = [2, 4, 6, 9, 13, 21]    # minutes since surfacing, upper edges


def submergences(z):
    """First row and length of each run at 20 m or deeper that follows a known shallow row."""
    deep = z >= 20
    known_shallow = z < 20
    start = np.flatnonzero(deep[1:] & known_shallow[:-1]) + 1
    stop = np.flatnonzero(deep[:-1] & ~deep[1:]) + 1
    stop = np.append(stop, len(z)) if deep[-1] else stop
    length = np.array([stop[np.searchsorted(stop, i, "right")] - i for i in start], int)
    return start, length


class Tag:
    """One deployment on its own 60 s grid."""

    def __init__(self, name, t, depth, base, clicks=None):
        order = np.argsort(t)
        self.name = name
        self.t = np.asarray(t, float)[order]
        self.z = np.asarray(depth, float)[order]
        self.base = np.asarray(base, bool)[order]
        self.rc = None if clicks is None else np.asarray(clicks, float)[order]
        if np.any(np.abs(np.diff(self.t) - 60.0) > 0.5):
            raise ValueError(f"{name}: rows are not on a 60 s grid")
        self.n = len(self.t)
        self.date = np.datetime64(int(self.t[0]), "s").astype("datetime64[D]")

    def moved(self, seconds):
        return Tag(self.name, self.t + seconds, self.z, self.base)


class Caller:
    """The other whale's submergences, for looking up its phase at any time."""

    def __init__(self, tag, rot=0):
        z, base = (np.roll(tag.z, rot), np.roll(tag.base, rot)) if rot else (tag.z, tag.base)
        first, length = submergences(z)
        self.t0, self.t1 = tag.t[0], tag.t[-1] + 60.0
        self.base = base
        long = length >= 10
        self.ls, self.lrow = tag.t[first[long]], first[long]
        self.ss, self.srow = tag.t[first[~long]], first[~long]
        self.se = self.ss + 60.0 * length[~long]
        gaps = np.diff(self.ls) / 60.0
        self.period = np.full(len(self.ls) + 1, np.nan)
        for m in range(2, len(self.ls) + 1):
            self.period[m] = np.median(gaps[max(0, m - 4):m - 1])

    def reference(self, u):
        """Latest submergence start at or before u that lasted ten rows or is under way,
        the period known at u, the reference row and whether the record covers u."""
        u = np.atleast_1d(np.asarray(u, float))
        a = np.full(len(u), -np.inf)
        row = np.full(len(u), -1)
        if len(self.ls):
            j = np.searchsorted(self.ls, u + EPS, "right") - 1
            a = np.where(j >= 0, self.ls[np.maximum(j, 0)], a)
            row = np.where(j >= 0, self.lrow[np.maximum(j, 0)], row)
        if len(self.ss):
            j = np.searchsorted(self.ss, u + EPS, "right") - 1
            k = np.maximum(j, 0)
            on = (j >= 0) & (self.se[k] > u + EPS) & (self.ss[k] > a)
            a = np.where(on, self.ss[k], a)
            row = np.where(on, self.srow[k], row)
        confirmed = np.searchsorted(self.ls, u - 600.0 + EPS, "right")
        covered = (u >= self.t0 - EPS) & (u < self.t1 + EPS)
        return a, self.period[confirmed], row, covered


class Recipient:
    """One whale's dive starts, cycle lengths and own clock."""

    def __init__(self, tag, own="median3", starts=None):
        first, length = submergences(tag.z)
        long = length >= 10
        self.rows, self.len = first[long], length[long]
        self.d = tag.t[self.rows] if starts is None else starts
        self.surf = self.d + 60.0 * self.len
        self.cycle = np.diff(self.d) / 60.0
        self.wait = (self.d[1:] - self.surf[:-1]) / 60.0
        n = len(self.cycle)
        nan = np.concatenate([[0], np.cumsum(np.isnan(tag.z))])
        off = np.concatenate([[0], np.cumsum(~tag.base)])
        r = self.rows
        self.clean = np.array([i >= 2 and nan[r[i + 1]] == nan[r[max(i - 2, 0)]] for i in range(n)], bool)
        self.early = np.arange(n) < 2
        self.base_cycle = np.array([off[r[i + 1]] == off[r[i]] for i in range(n)], bool)
        self.base_wait = np.array([off[r[i + 1]] == off[r[i] + self.len[i]] for i in range(n)], bool)
        self.own = self.clock(self.cycle, own)
        self.own_wait = self.clock(self.wait, own)

    @staticmethod
    def clock(x, own):
        out = np.full(len(x), np.nan)
        for i in range(2, len(x)):
            out[i] = x[i - 1] if own == "last" else np.median(x[max(0, i - 3):i])
        return out


def build(caller, rec, baseline=True, when="dive"):
    """Cases for one ordered pair: outcome y, phase and the first failed reason per cycle."""
    n = len(rec.cycle)
    u = rec.d[:-1] if when == "dive" else rec.surf[:-1]
    y = (rec.cycle - rec.own) if when == "dive" else (rec.wait - rec.own_wait)
    a, period, row, covered = caller.reference(u) if n else (np.zeros(0),) * 4
    lag = (u - a) / 60.0
    reason = np.full(n, 7)
    if baseline:
        own_base = rec.base_cycle if when == "dive" else rec.base_wait
        reason[~(own_base & caller.base[np.maximum(row, 0)])] = 6
    with np.errstate(invalid="ignore"):
        reason[lag > 1.5 * period + EPS] = 5
    reason[np.isnan(period)] = 4
    reason[~np.isfinite(a)] = 3
    reason[~covered] = 2
    reason[~rec.clean] = 1
    reason[rec.early] = 0
    ok = reason == 7
    phase = 2 * np.pi * lag[ok] / period[ok]
    return y[ok], phase, reason, (u[ok], lag[ok], period[ok])


def planted_starts(caller, rec, k):
    """Rebuild the recipient's dive starts with a pull of up to k minutes per cycle
    toward diving together with the caller."""
    d = np.empty(len(rec.d))
    d[0] = rec.d[0]
    for i, c in enumerate(rec.cycle):
        a, period, _, covered = caller.reference(d[i])
        shift = 0.0
        if covered[0] and np.isfinite(a[0]) and not np.isnan(period[0]):
            lag = (d[i] - a[0]) / 60.0
            if lag <= 1.5 * period[0]:
                shift = k * np.sin(2 * np.pi * lag / period[0])
        d[i + 1] = d[i] + 60.0 * max(c - shift, 1.0)
    return d


def held_out(g, y, phase, groups, drop=None):
    """Squared and absolute errors per date with each date predicted from the others.

    Returns arrays [date, 4]: SSE without phase, SSE with phase, SAE without, SAE with,
    plus the count of cases where phase brought the forecast closer and where it did not.
    """
    out = np.zeros((groups, 4))
    wins = np.zeros((groups, 2), int)
    keep = np.ones(len(y), bool) if drop is None else g != drop
    x = np.column_stack([np.ones(len(y)), np.sin(phase), np.cos(phase)])
    for d in range(groups):
        test = keep & (g == d)
        train = keep & (g != d)
        if not test.any() or train.sum() < 10:
            continue
        coef, *_ = np.linalg.lstsq(x[train], y[train], rcond=None)
        e0 = y[test] - y[train].mean()
        e1 = y[test] - x[test] @ coef
        out[d] = [np.sum(e0 ** 2), np.sum(e1 ** 2), np.sum(np.abs(e0)), np.sum(np.abs(e1))]
        wins[d] = [np.sum(np.abs(e1) < np.abs(e0)), np.sum(np.abs(e1) > np.abs(e0))]
    return out, wins


def skill(errors, sel=None):
    e = errors if sel is None else errors[sel]
    return float(1 - e[:, 1].sum() / e[:, 0].sum()) if e[:, 0].sum() > 0 else float("nan")


def gather(pairs, callers, recs, **kw):
    """Stack cases over ordered pairs. pairs holds (date index, caller name, recipient name)."""
    g, y, ph = [], [], []
    for d, a, b in pairs:
        yy, pp, _, _ = build(callers[a], recs[b], **kw)
        g.append(np.full(len(yy), d))
        y.append(yy)
        ph.append(pp)
    return np.concatenate(g), np.concatenate(y), np.concatenate(ph)


def load(folder, skip=SKIP):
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
            base = m["Session"].astype(str).to_numpy() == "Baseline"
            rc = m["RC_prop"].to_numpy(float)
        else:
            who = m["ind"].astype(str).to_numpy()
            t = m["datetime"].to_numpy(float)
            base = np.asarray(data["fitBool_baseline"]).astype(bool)
            rc = None
        z = m["depth_first"].to_numpy(float)
        for tag in sorted(set(who) - set(skip)):
            pick = who == tag
            tags[tag] = (source, Tag(tag, t[pick], z[pick], base[pick],
                                     None if rc is None else rc[pick]))
    return tags


def follow_cells(caller, tag, rec, baseline, reverse, lasted=False):
    """Rows where B is shallow between dives. Did B dive at the next row, by whether A's
    reference began in the last three minutes (or A's next dive starts in the three after)?
    lasted keeps as a cue only the starts of submergences that went on for ten rows."""
    cells = {}
    for i in range(len(rec.cycle)):
        first, last = rec.rows[i] + rec.len[i], rec.rows[i + 1] - 1
        r = np.arange(first, last + 1)
        if not len(r) or np.isnan(tag.z[r]).any():
            continue
        r = r[tag.z[r] < 20]
        u = tag.t[r]
        if reverse:
            j = np.searchsorted(caller.ls, u + 60.0 - EPS, "left")
            nxt = np.where(j < len(caller.ls), caller.ls[np.minimum(j, len(caller.ls) - 1)], np.inf) \
                if len(caller.ls) else np.full(len(u), np.inf)
            x = nxt < u + 240.0 - EPS
            ok = (u + 240.0 < caller.t1) & (u >= caller.t0)
        else:
            a, _, _, covered = caller.reference(u)
            if lasted:
                j = np.searchsorted(caller.ls, u + EPS, "right") - 1
                a = np.where(j >= 0, caller.ls[np.maximum(j, 0)], -np.inf) \
                    if len(caller.ls) else np.full(len(u), -np.inf)
            x = a > u - 180.0 + EPS
            ok = covered & (u - 180.0 >= caller.t0)
        if baseline:
            ok &= tag.base[r] & tag.base[np.minimum(r + 1, tag.n - 1)]
        y = r == last
        band = np.searchsorted(BANDS, r - first, "right")
        for bb, xx, yy in zip(band[ok], x[ok], y[ok]):
            c = cells.setdefault(int(bb), [0, 0, 0, 0])
            c[0 if xx else 2] += 1
            c[1 if xx else 3] += int(yy)
    return cells


def planted_following(caller, tag, rec, f, rng):
    """A copy of the recipient that, with probability f, dives one to three minutes after a
    caller dive start falling in its time at the surface. Surface rows are removed to do so."""
    keep = np.ones(tag.n, bool)
    cut = 0
    for i in range(len(rec.cycle)):
        first, last = rec.rows[i] + rec.len[i], rec.rows[i + 1] - 1
        if last < first:
            continue
        now = tag.t[first:last + 1] - 60.0 * cut
        j = np.searchsorted(caller.ls, now[0] - EPS, "left")
        if j >= len(caller.ls) or caller.ls[j] > now[-1] + EPS or rng.random() >= f:
            continue
        target = caller.ls[j] + 60.0 * rng.integers(1, 4)
        gone = np.flatnonzero(now >= target - EPS) + first
        keep[gone] = False
        cut += len(gone)
    z = tag.z[keep]
    return Tag(tag.name, tag.t[0] + 60.0 * np.arange(len(z)), z, tag.base[keep])


def mantel_haenszel(cell_sets):
    num = den = 0.0
    table = np.zeros(4)
    for cells in cell_sets:
        for n1, y1, n0, y0 in cells.values():
            table += [y1, n1 - y1, y0, n0 - y0]
            if n1 and n0:
                w = n1 * n0 / (n1 + n0)
                num += w * (y1 / n1 - y0 / n0)
                den += w
    return (num / den if den else float("nan")), table


def merge_cells(cell_sets):
    """One set of cells by band, summed over ordered pairs."""
    merged = {}
    for cells in cell_sets:
        for band, values in cells.items():
            cell = merged.setdefault(band, [0, 0, 0, 0])
            for i in range(4):
                cell[i] += values[i]
    return [merged]


def case_keys(pairs, callers, recs):
    """Date index, outcome, phase and the recipient cycle (tag, dive start) of every case."""
    g, y, ph, key = [], [], [], []
    for d, a, b in pairs:
        yy, pp, _, (u, _, _) = build(callers[a], recs[b])
        g.append(np.full(len(yy), d))
        y.append(yy)
        ph.append(pp)
        key += [(b, float(v)) for v in u]
    return np.concatenate(g), np.concatenate(y), np.concatenate(ph), key


def cycle_weights(key):
    """One unit of weight per recipient cycle, split among the cases that share it."""
    times = {}
    for k in key:
        times[k] = times.get(k, 0) + 1
    return np.array([1.0 / times[k] for k in key])


def weighted_skill(g, y, phase, w, groups):
    """Held-out skill with weights in both the fit and the squared error."""
    x = np.column_stack([np.ones(len(y)), np.sin(phase), np.cos(phase)])
    sse = np.zeros(2)
    for d in range(groups):
        test, train = g == d, g != d
        if not test.any() or train.sum() < 10:
            continue
        root = np.sqrt(w[train])
        coef, *_ = np.linalg.lstsq(x[train] * root[:, None], y[train] * root, rcond=None)
        mean = np.sum(w[train] * y[train]) / np.sum(w[train])
        sse += [np.sum(w[test] * (y[test] - mean) ** 2), np.sum(w[test] * (y[test] - x[test] @ coef) ** 2)]
    return float(1 - sse[1] / sse[0]) if sse[0] > 0 else float("nan")


def tail(null, obs):
    null = null[~np.isnan(null)]
    return (1 + int(np.sum(null >= obs - 1e-12))) / (1 + len(null))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true", help="every scored case")
    parser.add_argument("--explore", action="store_true", help="post hoc checks, labeled")
    parser.add_argument("--fast", action="store_true", help="fewer draws, different tails")
    args = parser.parse_args()
    n_null, n_plant, n_side = (200, 60, 100) if args.fast else (2000, 500, 500)
    tags = load(args.folder)
    dates = [d[0] for d in DATES]
    G = len(dates)
    names = [n for _, _, both in DATES for n in both]
    pairs = [(i, a, b) for i, (_, _, both) in enumerate(DATES) for b in both for a in both if a != b]
    callers = {n: Caller(tags[n][1]) for n in names}
    recs = {n: Recipient(tags[n][1]) for n in names}

    def rotated(rng):
        return {n: Caller(tags[n][1], int(rng.integers(30, tags[n][1].n - 29))) for n in names}

    print(f"{len(pairs)} ordered pairs")
    print("== inventory of recipient cycles by first failed check")
    print("date", *[r.replace(" ", "_") for r in REASONS])
    total = np.zeros(8, int)
    for i, date in enumerate(dates):
        count = np.zeros(8, int)
        for d, a, b in pairs:
            if d == i:
                count += np.bincount(build(callers[a], recs[b])[2], minlength=8)
        total += count
        print(date, *count)
    print("all", *total)

    g, y, ph = gather(pairs, callers, recs)
    err, wins = held_out(g, y, ph, G)
    count = np.bincount(g, minlength=G)
    scoring = count >= FLOOR
    print("\n== primary: next cycle length at a dive start, baseline rows, each date held out")
    print("date cases rmse_own rmse_phase mae_own mae_phase closer farther skill status")
    for i, date in enumerate(dates):
        c = max(count[i], 1)
        print(date, count[i], f"{np.sqrt(err[i, 0] / c):.3f}", f"{np.sqrt(err[i, 1] / c):.3f}",
              f"{err[i, 2] / c:.3f}", f"{err[i, 3] / c:.3f}", *wins[i],
              f"{skill(err[[i]]):+.4f}", "scores" if scoring[i] else "below floor")
    obs = skill(err)
    n = len(y)
    print("pooled", n, f"{np.sqrt(err[:, 0].sum() / n):.3f}", f"{np.sqrt(err[:, 1].sum() / n):.3f}",
          f"{err[:, 2].sum() / n:.3f}", f"{err[:, 3].sum() / n:.3f}", *wins.sum(0), f"{obs:+.4f}")
    print(f"own clock alone: mean outcome {y.mean():+.3f} min, sd {y.std():.3f} min")

    if args.details:
        print("\n== cases: date caller recipient dive_start_utc cycle_min own_clock_min "
              "lag_min caller_period_min phase_deg")
        for d, a, b in pairs:
            yy, pp, _, (u, lag, per) = build(callers[a], recs[b])
            for k in range(len(yy)):
                own = recs[b].own[np.searchsorted(recs[b].d[:-1], u[k])]
                print("case", dates[d], a, b, np.datetime64(int(u[k]), "s"), f"{yy[k] + own:.0f}",
                      f"{own:.1f}", f"{lag[k]:.1f}", f"{per[k]:.1f}", f"{np.degrees(pp[k]) % 360:.0f}")

    rng = np.random.default_rng(SEED)
    null = np.zeros(n_null)
    null_drop = np.zeros((G, n_null))
    null_err = np.zeros((n_null, G, 4))
    for r in range(n_null):
        gg, yy, pp = gather(pairs, rotated(rng), recs)
        null_err[r] = held_out(gg, yy, pp, G)[0]
        null[r] = skill(null_err[r])
        for d in np.flatnonzero(scoring):
            null_drop[d, r] = skill(held_out(gg, yy, pp, G, drop=d)[0])
    p = tail(null, obs)
    q95 = np.nanquantile(null, 0.95)
    print(f"\n== shared-day null, {n_null} rotations")
    print(f"null mean {np.nanmean(null):+.4f} sd {np.nanstd(null):.4f} "
          f"q5 {np.nanquantile(null, .05):+.4f} q95 {q95:+.4f}")
    print(f"observed {obs:+.4f} one-sided p {p:.4f}")

    positive = int(sum(skill(err[[i]]) > 0 for i in np.flatnonzero(scoring)))
    print(f"\n== consistency: {int(scoring.sum())} dates score, {positive} with positive held-out skill")
    drop_ok = True
    for d in np.flatnonzero(scoring):
        o = skill(held_out(g, y, ph, G, drop=d)[0])
        pd_ = tail(null_drop[d], o)
        drop_ok &= o > 0 and pd_ <= 0.05
        print(f"without {dates[d]} skill {o:+.4f} p {pd_:.4f}")

    print("\n== strangers: callers recorded at least two days away, same clock time")
    sg, sy, sp = [], [], []
    n_str = n_far = 0
    for i, (_, source, both) in enumerate(DATES):
        for b in both:
            tb = tags[b][1]
            for aname, (asource, ta) in sorted(tags.items()):
                if asource != source or abs((ta.date - tb.date).astype(int)) < 2:
                    continue
                days = np.round(((tb.t[0] + tb.t[-1]) - (ta.t[0] + ta.t[-1])) / 2 / 86400.0)
                yy, pp, _, _ = build(Caller(ta.moved(days * 86400.0)), recs[b])
                n_far += 1
                if len(yy):
                    n_str += 1
                    sg.append(np.full(len(yy), i))
                    sy.append(yy)
                    sp.append(pp)
    sg, sy, sp = map(np.concatenate, (sg, sy, sp))
    stranger = skill(held_out(sg, sy, sp, G)[0])
    print(f"{n_str} stranger pairs, {len(sy)} cases, skill {stranger:+.4f}")

    print(f"\n== planted coupling on rotated callers, {n_plant} draws each")
    print("largest_shift_min mean_skill q05 q95 detection")
    rows = []
    plant_err = np.zeros((len(GRID), n_plant, G, 4))
    plant_rest = np.zeros((len(GRID), n_plant))
    for j, k in enumerate(GRID):
        rngp = np.random.default_rng(SEED + 1000 + j)
        out = np.zeros(n_plant)
        for r in range(n_plant):
            rot = rotated(rngp)
            gg, yy, pp = [], [], []
            for d, a, b in pairs:
                fake = Recipient(tags[b][1], starts=planted_starts(rot[a], recs[b], k))
                v, w, _, _ = build(rot[a], fake)
                gg.append(np.full(len(v), d))
                yy.append(v)
                pp.append(w)
            stacked = tuple(map(np.concatenate, (gg, yy, pp)))
            plant_err[j, r] = held_out(*stacked, G)[0]
            plant_rest[j, r] = skill(held_out(*stacked, G, drop=0)[0])
            out[r] = skill(plant_err[j, r])
        rows.append((k, np.nanmean(out), np.nanquantile(out, .05), np.nanquantile(out, .95),
                     float(np.nanmean(out > q95))))
        print(k, f"{rows[-1][1]:+.4f}", f"{rows[-1][2]:+.4f}", f"{rows[-1][3]:+.4f}", f"{rows[-1][4]:.3f}")
    k_up = None
    for j in range(len(GRID) - 1, -1, -1):
        if obs < rows[j][2]:
            k_up = GRID[j]
        else:
            break
    limit = next((k for k, *_, det in rows if k > 0 and det >= 0.8), None)
    det3 = rows[GRID.index(3)][4]
    print("95% upper bound on the largest shift:",
          "above the grid" if k_up is None else f"{k_up} min")
    print(f"detection at 3 min: {det3:.3f}; smallest grid value detected at 0.80 or more: {limit}")

    print("\n== listed in advance, not used for the verdict")

    def side(label, sel_dates=None, own="median3", **kw):
        rr = recs if own == "median3" else {n: Recipient(tags[n][1], own) for n in names}
        use = [pr for pr in pairs if sel_dates is None or pr[0] in sel_dates]
        gg, yy, pp = gather(use, callers, rr, **kw)
        o = skill(held_out(gg, yy, pp, G)[0])
        rngs = np.random.default_rng(SEED + 7)
        nl = np.array([skill(held_out(*gather(use, rotated(rngs), rr, **kw), G)[0])
                       for _ in range(n_side)])
        print(f"{label}: cases {len(yy)} skill {o:+.4f} one-sided p {tail(nl, o):.4f} "
              f"null q95 {np.nanquantile(nl, .95):+.4f}")

    side("all rows, sonar periods included", baseline=False)
    side("without 2005-07-18", sel_dates=set(range(1, G)))
    side("at surfacing, wait until the next dive", when="surface")
    side("own clock = last cycle", own="last")

    x = np.column_stack([np.ones(n), np.sin(ph), np.cos(ph)])
    coef, *_ = np.linalg.lstsq(x, y, rcond=None)
    amp = float(np.hypot(coef[1], coef[2]))
    short = float(np.degrees(np.arctan2(coef[1], coef[2]) + np.pi) % 360)
    print(f"fit on all cases: sin {coef[1]:+.3f} cos {coef[2]:+.3f} min, largest shift "
          f"{amp:.3f} min, cycle shortest at phase {short:.0f} deg (90 = a quarter cycle after the caller)")

    band_only = {}
    for label, reverse in (("caller began a dive in the last three minutes", False),
                           ("caller's next dive starts in the three minutes after", True)):
        def rd(cl, base=True):
            sets = [follow_cells(cl[a], tags[b][1], recs[b], base, reverse) for _, a, b in pairs]
            return mantel_haenszel(sets) + (mantel_haenszel(merge_cells(sets))[0],)
        o, table, o_band = rd(callers)
        rngf = np.random.default_rng(SEED + 9)
        both_nulls = np.array([rd(rotated(rngf))[::2] for _ in range(n_side)])
        nl = both_nulls[:, 0]
        band_only[reverse] = (o_band, both_nulls[:, 1])
        if not reverse:
            follow_obs, follow_null = o, nl
        t = table.astype(int)
        print(f"following, {label}: after it B dived {t[0]} of {t[0] + t[1]} rows, otherwise "
              f"{t[2]} of {t[2] + t[3]}, risk difference {o:+.4f} one-sided p {tail(nl, o):.4f}")

    print("phase locking by ordered pair (mean resultant length of phase, shared-day tail)")
    rngl = np.random.default_rng(SEED + 11)
    rots = [rotated(rngl) for _ in range(n_side)]
    valid = []
    for d, a, b in pairs:
        pp = build(callers[a], recs[b])[1]
        if len(pp) < 4:
            continue
        lock = float(np.abs(np.exp(1j * pp).mean()))
        nl = np.array([np.abs(np.exp(1j * q).mean()) if len(q) >= 4 else np.nan
                       for q in (build(rr[a], recs[b])[1] for rr in rots)])
        enough = np.sum(~np.isnan(nl)) >= 50
        valid.append((dates[d], a, b, len(pp), int(np.sum(~np.isnan(nl)))))
        print(" ", dates[d], a, b, len(pp), f"{lock:.3f}", f"{tail(nl, lock):.3f}" if enough else "n/a")

    hit = tot = 0
    for name in names:
        tag = tags[name][1]
        if tag.rc is None:
            continue
        for row in recs[name].rows:
            v = tag.rc[row:row + 2]
            if not np.isnan(v).any():
                tot += 1
                hit += int((v > 0).any())
    print(f"clicks at the dive start, 2005 and 2017 tags: regular clicking in the start "
          f"minute or the next for {hit} of {tot} dives with known values")

    print("\n== verdict by the frozen rule")
    supported = (obs > 0 and p <= 0.01 and scoring.sum() >= 4
                 and positive >= 2 * scoring.sum() / 3 and drop_ok and stranger < q95)
    if supported:
        verdict = "COUPLING SUPPORTED"
    elif k_up is not None and k_up <= 3 and det3 >= 0.8:
        verdict = "REFUTED AT 3 MINUTES"
    elif k_up is not None and limit is not None and det3 < 0.8 and k_up <= limit:
        verdict = f"REFUTED AT {limit} MINUTES"
    else:
        verdict = "INCONCLUSIVE"
    print(verdict)

    if not args.explore:
        return 0
    print("\n== EXPLORATORY, added after the first score. Not part of the frozen plan.")
    print("-- size of the outcome by date: |cycle minus own clock| in minutes")
    print("date cases median p90 max share_of_pooled_squared_error")
    for i, date in enumerate(dates):
        v = np.abs(y[g == i])
        print(date, len(v), f"{np.median(v):.1f}", f"{np.quantile(v, .9):.1f}", f"{v.max():.1f}",
              f"{err[i, 0] / err[:, 0].sum():.3f}")

    def bound(label, observed, null_values, planted_values):
        q = np.nanquantile(null_values, 0.95)
        print(f"{label}: observed {observed:+.4f}, null mean {np.nanmean(null_values):+.4f} "
              f"sd {np.nanstd(null_values):.4f}, one-sided p {tail(null_values, observed):.4f}")
        print("  largest_shift_min mean q05 detection")
        table = []
        for j, k in enumerate(GRID):
            v = planted_values[j]
            table.append((np.nanquantile(v, .05), float(np.nanmean(v > q))))
            print(" ", k, f"{np.nanmean(v):+.4f}", f"{table[-1][0]:+.4f}", f"{table[-1][1]:.3f}")
        up = None
        for j in range(len(GRID) - 1, -1, -1):
            if observed < table[j][0]:
                up = GRID[j]
            else:
                break
        first = next((k for k, (_, det) in zip(GRID, table) if k > 0 and det >= 0.8), None)
        print(f"  95% upper bound: {'above the grid' if up is None else f'{up} min'}; "
              f"smallest shift detected at 0.80 or more: {first}")

    def date_mean(e):
        with np.errstate(invalid="ignore", divide="ignore"):
            per = 1 - e[..., 1] / e[..., 0]
        return np.nanmean(np.where(scoring, per, np.nan), axis=-1)

    print("-- each scoring date weighted equally (mean of held-out skill by date)")
    bound("equal-date skill", float(date_mean(err)), date_mean(null_err), date_mean(plant_err))
    print("-- without 2005-07-18, pooled over the other six dates (listed in advance; the bound is new)")
    bound("skill without 2005", skill(held_out(g, y, ph, G, drop=0)[0]), null_drop[0], plant_rest)

    print("-- how much following within three minutes could the listed check have shown?")
    print(f"observed risk difference {follow_obs:+.4f}, shared-day null mean {np.nanmean(follow_null):+.4f} "
          f"sd {np.nanstd(follow_null):.4f} q95 {np.nanquantile(follow_null, .95):+.4f}")
    print("planted_follow_probability mean_risk_difference q05 detection")
    shares = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5]
    plant_band = np.zeros((len(shares), n_plant))
    table = []
    for j, f in enumerate(shares):
        rngq = np.random.default_rng(SEED + 3000 + j)
        out = np.zeros(n_plant)
        for r in range(n_plant):
            rot = rotated(rngq)
            sets = []
            for _, a, b in pairs:
                fake = planted_following(rot[a], tags[b][1], recs[b], f, rngq)
                sets.append(follow_cells(rot[a], fake, Recipient(fake), True, False))
            out[r] = mantel_haenszel(sets)[0]
            plant_band[j, r] = mantel_haenszel(merge_cells(sets))[0]
        table.append((np.nanquantile(out, .05), float(np.nanmean(out > np.nanquantile(follow_null, .95)))))
        print(f"{f:.2f} {np.nanmean(out):+.4f} {table[-1][0]:+.4f} {table[-1][1]:.3f}")
    up = None
    for j in range(len(shares) - 1, -1, -1):
        if follow_obs < table[j][0]:
            up = shares[j]
        else:
            break
    first = next((f for f, (_, det) in zip(shares, table) if f > 0 and det >= 0.8), None)
    print(f"95% upper bound on the follow probability: {'above the grid' if up is None else up}; "
          f"smallest value detected at 0.80 or more: {first}")

    print("\n== REVIEW, added after the reviews of 8a5977b. Not part of the frozen plan.")
    print("-- cases that share a recipient cycle (one cycle of B scored once for each A)")
    print("date cases distinct_recipient_cycles cycles_scored_twice")
    _, _, _, key = case_keys(pairs, callers, recs)
    seen = 0
    for i, date in enumerate(dates):
        part = [k for k, gi in zip(key, g) if gi == i]
        seen += len(set(part))
        print(date, len(part), len(set(part)), len(part) - len(set(part)))
    print("all", len(key), seen, len(key) - seen)

    def variant(label, use, weigh, cl=callers, rc=recs, names_=names, tags_=tags, seed=13):
        gg, yy, pp, kk = case_keys(use, cl, rc)
        ww = cycle_weights(kk) if weigh else np.ones(len(yy))
        o = weighted_skill(gg, yy, pp, ww, G)
        rngv = np.random.default_rng(SEED + seed)
        nl = np.zeros(n_side)
        for r in range(n_side):
            turned = {n_: Caller(tags_[n_][1], int(rngv.integers(30, tags_[n_][1].n - 29)))
                      for n_ in names_}
            g2, y2, p2, k2 = case_keys(use, turned, rc)
            nl[r] = weighted_skill(g2, y2, p2, cycle_weights(k2) if weigh else np.ones(len(y2)), G)
        print(f"{label}: cases {len(yy)} distinct cycles {len(set(kk))} skill {o:+.4f} "
              f"null mean {np.nanmean(nl):+.4f} sd {np.nanstd(nl):.4f} one-sided p {tail(nl, o):.4f}")

    print(f"-- sensitivity asked for at review, {n_side} rotations each")
    variant("frozen score recomputed", pairs, False)
    variant("each recipient cycle weighted once, in the fit and in the error", pairs, True)
    apart = [pr for pr in pairs if "sw19_254a" not in pr[1:]]
    variant("without the pairs that include sw19_254a", apart, False)
    variant("without those pairs, each recipient cycle weighted once", apart, True)

    print("-- sw19_255d, left out by the plan")
    full = load(args.folder, skip=())
    extra = full["sw19_255d"][1]
    first, length = submergences(extra.z)
    print(f"rows {extra.n} baseline rows {int(extra.base.sum())} rows without depth "
          f"{int(np.isnan(extra.z).sum())} deepest {np.nanmax(extra.z):.0f} m, submergences of",
          *length, "rows")
    names_d = names + ["sw19_255d"]
    cl_d = {n_: Caller(full[n_][1]) for n_ in names_d}
    rc_d = {n_: Recipient(full[n_][1]) for n_ in names_d}
    trio = DATES[5][2]
    as_caller = [(5, "sw19_255d", b) for b in trio]
    variant("with sw19_255d as a caller", pairs + as_caller, False, cl_d, rc_d, names_d, full)
    variant("with sw19_255d as a caller and a recipient",
            pairs + as_caller + [(5, a, "sw19_255d") for a in trio], False, cl_d, rc_d, names_d, full)

    print("-- following within three minutes: the scorer compared within ordered pair and band, "
          "the plan's text names bands only")
    for reverse, label in ((False, "caller began a submergence in the last three minutes"),
                           (True, "caller's next dive starts in the three minutes after")):
        o_band, nl_band = band_only[reverse]
        print(f"bands only, pooled over pairs, {label}: risk difference {o_band:+.4f} "
              f"null mean {np.nanmean(nl_band):+.4f} sd {np.nanstd(nl_band):.4f} "
              f"one-sided p {tail(nl_band, o_band):.4f}")

    def lasted_rd(cl, pool):
        sets = [follow_cells(cl[a], tags[b][1], recs[b], True, False, lasted=True) for _, a, b in pairs]
        return mantel_haenszel(merge_cells(sets) if pool else sets)
    for pool in (False, True):
        o, t = lasted_rd(callers, pool)
        rngk = np.random.default_rng(SEED + 9)
        nl = np.array([lasted_rd(rotated(rngk), pool)[0] for _ in range(n_side)])
        t = t.astype(int)
        print(f"cue only from starts that lasted ten rows, {'bands only' if pool else 'pair and band'}: "
              f"B dived {t[0]} of {t[0] + t[1]} rows, otherwise {t[2]} of {t[2] + t[3]}, "
              f"risk difference {o:+.4f} one-sided p {tail(nl, o):.4f}")
    o_band, nl_band = band_only[False]
    q95b = np.nanquantile(nl_band, 0.95)
    print("planted following scored with bands only: planted_follow_probability mean q05 detection")
    tb = []
    for j, f in enumerate(shares):
        v = plant_band[j]
        tb.append((np.nanquantile(v, 0.05), float(np.nanmean(v > q95b))))
        print(f"{f:.2f} {np.nanmean(v):+.4f} {tb[-1][0]:+.4f} {tb[-1][1]:.3f}")
    up = None
    for j in range(len(shares) - 1, -1, -1):
        if o_band < tb[j][0]:
            up = shares[j]
        else:
            break
    print(f"grid bound with bands only: {'above the grid' if up is None else up}; smallest value "
          f"detected at 0.80 or more: {next((f for f, (_, det) in zip(shares, tb) if f > 0 and det >= 0.8), None)}")

    print("-- counts behind lines of the first output")
    print(f"strangers: {n_far} recipient and caller pairs recorded at least two days apart, "
          f"{n_str} of them with at least one case")
    print(f"phase locking, rotated draws with the four cases needed, of {n_side}:")
    for row in valid:
        print(" ", *row)
    print("clicks at the dive start, by tag: dives, both click values known, regular clicking")
    for name in names:
        tag = tags[name][1]
        if tag.rc is None:
            continue
        known = [not np.isnan(tag.rc[row:row + 2]).any() for row in recs[name].rows]
        heard = [bool((tag.rc[row:row + 2] > 0).any()) for row in recs[name].rows]
        print(" ", name, len(known), sum(known), sum(h for h, k in zip(heard, known) if k))
    starts = sorted({k for k in key if tags[k[0]][1].rc is not None})
    rows_ = [(tags[b][1], int(np.searchsorted(tags[b][1].t, u))) for b, u in starts]
    known = [not np.isnan(t.rc[r:r + 2]).any() for t, r in rows_]
    heard = [bool((t.rc[r:r + 2] > 0).any()) for (t, r), k in zip(rows_, known) if k]
    print(f"  dive starts behind the eligible 2005 and 2017 cases: {len(starts)} distinct, "
          f"{sum(known)} with both values known, regular clicking at {sum(heard)}")

    def before_coverage(open_end):
        total = 0
        for _, a, b in pairs:
            c, r = callers[a], recs[b]
            end = c.se.copy()
            if open_end and len(end) and tags[a][1].z[-1] >= 20 and abs(end[-1] - c.t1) < 1:
                end[-1] = np.inf
            for n_ in np.flatnonzero(~r.early & r.clean):
                u = r.d[n_]
                j = np.searchsorted(c.ls, u + EPS, "right") - 1
                ref, row = (c.ls[j], c.lrow[j]) if j >= 0 else (-np.inf, 0)
                k = np.searchsorted(c.ss, u + EPS, "right") - 1
                if k >= 0 and end[k] > u + EPS and c.ss[k] > ref:
                    ref, row = c.ss[k], c.srow[k]
                per = c.period[np.searchsorted(c.ls, u - 600.0 + EPS, "right")]
                if (u >= c.t0 and np.isfinite(ref) and not np.isnan(per)
                        and (u - ref) / 60.0 <= 1.5 * per + EPS and r.base_cycle[n_] and c.base[row]):
                    total += 1
        return total
    print(f"cases without the coverage rule: {before_coverage(False)}; if a caller submergence cut "
          f"short by the end of its record also counts as under way: {before_coverage(True)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
