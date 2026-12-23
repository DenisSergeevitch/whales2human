"""Usage: python3 -I experiments/in_step.py DATA_DIR [--gate | --worlds SEEDS | --test] [--procs N]

Whales near a tag often start codas together. Is that set by the last round of calling, or does the current one matter?
Implements in-step-plan.md. DATA_DIR is the one of T-1085's coda_end.py, plus that script itself, unchanged, as
t1085/coda_end.py (checked by SHA-256). Needs numpy and xlrd. Nothing is written.

--gate prints the parents' anchors and the exposure, --worlds scores simulated listeners, --test runs the self-tests,
and no flag prints the gate and then scores.
"""

import argparse
import hashlib
import importlib.util
import itertools
import multiprocessing
from pathlib import Path

import numpy as np

PARENT = "7fb81b9d80a870080df4656d6bd6c8c002bbed09e988e7b29fba19e11b5d764f"
ROUND = 1.5  # s; starts this close to the listener's own last start belong to the last round
FAR = 12.0  # s; a longer interval is a pause, not a rhythm
STEADY = (0.25, 0.6)  # s between the last two intervals: steady, middling, unsteady
CLOCK = (-2.5, -1.6, -1, -0.55, -0.25, 0, 0.25, 0.55, 1, 1.6, 2.5)  # s before or after the moment a clock forecasts
SINCE = (0, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7, 8, 10, 12)  # s since the others' last start in the last round
NOW = (0, 1, 2, 3, np.inf)  # s since the others' latest start in the current round
FAST = (0, 0.15, 1, 2, 3, np.inf)  # the same, with starts too soon to be reactions apart
CAP = 8.0  # s after the listener's last start; later starts count as "not yet" in the regression
SAME_CLICK, SAME_GAPS = 0.001, 0.003  # s; two rows with a common click, or with all gaps alike, are one coda
SHUFFLES, BLOCK, SEED, RIDGE, SMOOTH = 4999, 10, 20261222, 1.0, 0.05
LEFT = 1.25  # hazard ratio that worlds without any effect of the current round stay below
FAMILIES = ("wearer listens", "others listen")
KINDS = ("no interval", "only one", "steady", "middling", "unsteady")


def parent(data):
    path = data / "t1085/coda_end.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != PARENT:
        raise SystemExit(f"SHA-256 mismatch for {path.name}")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.RIDGE = RIDGE
    return mod


# ---------------------------------------------------------------- which rows are two codas by two whales


def one_coda(x, y):
    """Do two rows (click times) describe the same coda, or the coda and its echo?"""
    if np.abs(np.subtract.outer(x, y)).min() <= SAME_CLICK:
        return True
    return len(x) == len(y) and abs(x[0] - y[0]) <= ROUND and np.abs(np.diff(x) - np.diff(y)).max() <= SAME_GAPS


def screened(ce, views, parents, clear):
    """The parent's views without the others' codas that are one with a coda of the listener. Each remaining one is
    marked as clear or not: its pulse interval differs from the wearer's. When others listen, the wearer's codas are
    all clear, and `clear starts` holds the listeners' own codas that are. The 2018 tags count as clear."""
    far, out = {(v["cohort"], v["tag"]): v for v in clear}, []
    for v in views:
        lib, _, ctx, flagged = parents[v["cohort"]]
        rows = [(r, np.array([float(c) / lib.U for c in r["clicks"]])) for r in ctx[v["tag"]]["group"]]
        wearer = v["family"] == ce.WEARER
        mine = [x for r, x in rows if r["focal"] == int(wearer) and (wearer or r["line"] not in flagged)]
        theirs = [x for r, x in rows if r["focal"] == int(not wearer) and r["complete"]
                  and (wearer or r["line"] not in flagged)]  # fmt: skip
        assert np.allclose(sorted(x[0] for x in theirs), sorted(c[0] for c in v["cues"]))
        mine.sort(key=lambda x: x[0])
        first = np.array([x[0] for x in mine])
        copies = {round(x[0], 6) for x in theirs if any(
            one_coda(x, y) for y in mine[np.searchsorted(first, x[0] - 8) : np.searchsorted(first, x[-1] + 0.01)])}  # fmt: skip
        known = far.get((v["cohort"], v["tag"]))
        if v["cohort"] == "S04 wearer" or (known and not wearer):
            sure = {round(c[0], 6) for c in v["cues"]}
        else:
            sure = {round(c[0], 6) for c in known["cues"]} if known else set()
        starts = known["own"] if known and not wearer else v["own"] if wearer else []
        cues = [(*c[:3], round(c[0], 6) in sure) for c in v["cues"] if round(c[0], 6) not in copies]
        out.append(dict(v, cues=cues, copies=len(v["cues"]) - len(cues),
                        **{"clear starts": {round(t, 6) for x in starts for t in x}}))  # fmt: skip
    return out


# ---------------------------------------------------------------- the last round, one entry per silence


def rhythm(starts, k, apart=0.0):
    """The interval that ends at start k (nan if none) and how steady the last two are, an index of KINDS. Earlier
    starts less than `apart` s away count as the same round."""
    gaps = []
    for _ in range(2):
        j = np.searchsorted(starts, starts[k] - apart, "right" if apart else "left") - 1
        if j < 0 or starts[k] - starts[j] >= FAR:
            break
        gaps.append(starts[k] - starts[j])
        k = j
    kind = len(gaps) if len(gaps) < 2 else 2 + int(np.digitize(abs(gaps[0] - gaps[1]), STEADY))
    return (gaps or [np.nan])[0], kind


def nearest(starts, t):
    """Offset of the start nearest to t, nan if none is within a round of it."""
    k = np.searchsorted(starts, t)
    near = starts[max(k - 1, 0) : k + 1] - t
    near = near[np.abs(near) <= ROUND]
    return near[np.abs(near).argmin()] if len(near) else np.nan


def rank_regression(X, y, seen, group):
    """Censored linear regression without an error distribution (Gehan's rank estimator). Minimises the sum of
    max(0, r_j - r_i) over pairs of one group where start i was seen, r = y - X b, with the corner smoothed over SMOOTH
    and a ridge that only matters for terms with a handful of silences."""
    pairs = [(np.flatnonzero((group == g) & seen), np.flatnonzero(group == g)) for g in np.unique(group)]

    def value(b):
        r = y - X @ b
        spare = sum(np.logaddexp(0, np.subtract.outer(r[j], r[i]) / SMOOTH).sum() for i, j in pairs)
        return SMOOTH * spare + RIDGE * b @ b / 2

    b = np.linalg.lstsq(X, y, rcond=None)[0]
    now, m = value(b), X.shape[1]
    for _ in range(200):
        r, grad, H = y - X @ b, RIDGE * b, RIDGE * np.eye(m)
        for i, j in pairs:
            above = 1 / (1 + np.exp(np.clip(-np.subtract.outer(r[j], r[i]) / SMOOTH, -500, 500)))
            grad += above.sum(0) @ X[i] - above.sum(1) @ X[j]
            near = above * (1 - above) / SMOOTH
            cross = X[j].T @ near @ X[i]
            H += (X[j].T * near.sum(1)) @ X[j] + (X[i].T * near.sum(0)) @ X[i] - cross - cross.T
        step, size = -np.linalg.solve(H, grad), 1.0
        while (then := value(b + size * step)) > now and size > 1e-6:
            size /= 2
        if size <= 1e-6 or np.abs(size * step).max() < 1e-5:
            return b
        b, now = b + size * step, then
    raise ArithmeticError("no convergence")


def median_left(r, seen):
    """Median of censored residuals (Kaplan-Meier), or the last one seen if fewer than half are."""
    k = np.lexsort((~seen, r))
    left = np.cumprod(1 - seen[k] / np.arange(len(k), 0, -1))
    down = np.flatnonzero(left <= 0.5)
    return r[k][down[0]] if len(down) else r[seen].max(initial=0.0)


class Rounds:
    """What the listener could know when its silence begins. d is the parent's Data; silences that end within the last
    round are left out."""

    def __init__(self, d):
        own = [d.of(i, "own")[d.listener[i]] for i in range(len(d.E))]
        at = np.array([np.searchsorted(x, e, "right") - 1 for x, e in zip(own, d.E, strict=True)])
        begin = np.array([x[k] for x, k in zip(own, at, strict=True)])
        keep = np.flatnonzero(d.E + d.L - begin >= ROUND)
        self.dropped, self.d, self.begin, self.at = len(begin) - len(keep), d, begin[keep], at[keep]
        for name in ("view", "E", "L", "event", "stratum", "listener"):
            setattr(d, name, getattr(d, name)[keep])
        self.dur, self.whole = d.E - self.begin, d.E + d.L - self.begin
        self.cohort = np.array([d.of(i, "cohort") for i in range(len(keep))])
        self.kind = np.array([rhythm(own[i], at[i])[1] for i in keep])
        self.date = np.array([d.of(i, "date") for i in range(len(keep))])

        self.who = list(zip(d.view.tolist(), d.listener.tolist(), strict=True))  # one listener on one tag
        self.own = {w: d.views[w[0]]["own"][w[1]] for w in set(self.who)}
        self.offsets = {w: np.array([nearest(d.start[d.views[w[0]]["slice"]], t) for t in x])
                        for w, x in self.own.items()}  # fmt: skip
        self.offset = np.array([self.offsets[w][k] for w, k in zip(self.who, self.at, strict=True)])
        self.partner = np.isfinite(self.offset)
        self.set_clear()

        n = len(keep)
        self.last, self.step, self.first = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.inf)
        self.other_kind = np.zeros(n, int)
        for i, t in enumerate(self.begin):
            others = d.start[d.of(i, "slice")]
            k = np.searchsorted(others, t + ROUND, "right") - 1
            if k >= 0 and t - others[k] < FAR:
                self.last[i], (self.step[i], self.other_kind[i]) = others[k], rhythm(others, k, ROUND)
            if k + 1 < len(others):
                self.first[i] = others[k + 1] - t  # the others' first start of the current round
        self.set_own_terms()

    def set_clear(self):
        """Which of the others' codas, and which next starts, are surely not a second row of the same whale's coda; and
        the offsets of rounds where that holds."""
        d, sure = self.d, [{round(t, 6) for t in v["clear starts"]} for v in self.d.views]
        self.clear_cue = np.array([c[3] for v in d.views for c in sorted(v["cues"], key=lambda c: c[0])], bool)
        self.clear_next = np.array([round(t, 6) in sure[v] for t, v in zip(d.E + d.L, d.view, strict=True)])
        self.clear_offsets = {}
        for w, x in self.own.items():
            own, cut = np.array([round(t, 6) in sure[w[0]] for t in x]), d.views[w[0]]["slice"]
            others = d.start[cut][self.clear_cue[cut]]
            self.clear_offsets[w] = np.where(own, [nearest(others, t) for t in x], np.nan)

    def set_own_terms(self):
        """The listener's own past: its usual interval so far (median, from five on) and its last two, by kind."""
        ok = self.d.event & (self.whole < FAR)
        typical = {c: np.median(self.whole[ok & (self.cohort == c)]) for c in np.unique(self.cohort)}
        self.usual, gaps = np.empty(len(self.begin)), np.zeros((len(self.begin), 2))
        for i, (w, k) in enumerate(zip(self.who, self.at, strict=True)):
            steps = np.diff(self.own[w][: k + 1])
            rhythmic = steps[steps < FAR]
            self.usual[i] = np.median(rhythmic) if len(rhythmic) >= 5 else typical[self.cohort[i]]
            m = min(self.kind[i], 2)
            gaps[i, :m] = steps[::-1][:m] - self.usual[i]
        is_kind = np.eye(len(KINDS))[self.kind]
        self.own_terms = np.column_stack([is_kind[:, 1:] * gaps[:, :1], is_kind[:, 2:] * gaps[:, 1:], self.dur])
        self.group = 10 * np.unique(self.cohort, return_inverse=True)[1] + self.kind

    def offset_terms(self, offsets):
        """The other's offset in the last round and in the two before it, 0 without a partner."""
        out = np.zeros((len(self.at), 3))
        for i, (w, k) in enumerate(zip(self.who, self.at, strict=True)):
            x = np.nan_to_num(offsets[w][max(0, k - 2) : k + 1][::-1])
            out[i, : len(x)] = x
        return out


class Clock:
    """The listener's next start-to-start interval, from its own past alone or with the others' offsets. Fitted where
    `use` is true. A silence is followed until its start, the others' first start of the current round, its end or CAP,
    whichever comes first, so that nothing here depends on how the listener reacts to the current round."""

    def __init__(self, s, use, offsets=None, L=None, event=None):
        L, event = (s.d.L, s.d.event) if L is None else (L, event)
        whole, stop = L + s.dur, np.minimum(s.first, CAP)
        X = s.own_terms if offsets is None else np.column_stack([s.own_terms, s.offset_terms(offsets)])
        y, seen = np.minimum(whole, stop) - s.usual, event & (whole <= stop)
        b = rank_regression(X[use], y[use], seen[use], s.group[use])
        self.pull, self.forecast = b[-3], s.usual + X @ b
        for g in np.unique(s.group):
            k = s.group == g
            fitted = k & use
            self.forecast[k] += median_left((y - X @ b)[fitted], seen[fitted]) if fitted.any() else 0


# ---------------------------------------------------------------- risk rows and models


def risk_rows(s, L=None, event=None, strict=False):
    """One row per start and silence at risk: every silence of the same listener that lasted at least as long. `now` is
    the time since the others' latest start in the current round, infinite before it. With `strict`, `now` counts clear
    codas only, `unclear` the others, and a next start that is not clear ends the silence without counting."""
    d = s.d
    L, event = (d.L, d.event) if L is None else (L, event)
    event = event & s.clear_next if strict else event
    out, n = [], 0

    def since(others, t, at):
        latest = np.append(others, -np.inf)[np.searchsorted(others, t, "right") - 1]
        return np.where(latest > s.begin[at] + ROUND, t - latest, np.inf)

    for who in np.unique(d.stratum):
        idx = np.flatnonzero(d.stratum == who)
        others, sure = (x[d.of(idx[0], "slice")] for x in (d.start, s.clear_cue))
        for i in idx[event[idx]]:
            at = idx[L[idx] >= L[i]]
            t = d.E[at] + L[i]
            row = {"start": np.full(len(at), n), "is_start": at == i, "silence": at, "t": t}
            row["now"] = since(others[sure] if strict else others, t, at)
            if strict:
                row["unclear"] = since(others[~sure], t, at)
            out.append(row)
            n += 1
    return {k: np.concatenate([x[k] for x in out]) for k in out[0]}


def pick(r, starts):
    """The rows of the starts where the mask is true, renumbered."""
    rows = starts[r["start"]]
    out = {k: x[rows] for k, x in r.items()}
    out["start"] = (np.cumsum(starts) - 1)[out["start"]]
    return out


def bins(x, edges):
    """One column per bin, open below and closed above; the first bin includes its lower edge."""
    with np.errstate(invalid="ignore"):
        return np.column_stack([(x > a) & (x <= b) if k else (x >= a) & (x <= b)
                                for k, (a, b) in enumerate(itertools.pairwise(edges))])  # fmt: skip


def lateness(x, kind, n=5):
    """Time before or after a clock's forecast, one block per steadiness class: weights of the two nearest knots, so
    that the fitted log hazard is continuous and piecewise linear."""
    x, m = np.clip(x, CLOCK[0], CLOCK[-1]), len(CLOCK)
    k = np.clip(np.searchsorted(CLOCK, x, "right") - 1, 0, m - 2)
    lo, hi = np.take(CLOCK, k), np.take(CLOCK, k + 1)
    X, row = np.zeros((len(x), n * m)), np.arange(len(x))
    X[row, kind * m + k] = (hi - x) / (hi - lo)
    X[row, kind * m + k + 1] = (x - lo) / (hi - lo)
    return X


def current(r, lags=NOW):
    parts = [bins(r["now"], lags[:-1] + (1e9,))]
    if "unclear" in r:
        parts.append(bins(r["unclear"], NOW[:-1] + (1e9,)))
    return np.column_stack(parts).astype(float)


def own_clock(s, r, forecast):
    """Time before or after the forecast of the listener's own next start."""
    i = r["silence"]
    return np.column_stack([s.dur[i] - s.dur.mean(), lateness(r["t"] - s.begin[i] - forecast[i], s.kind[i])])


def others_clock(s, r, forecast):
    """Everything about the others' last rounds: time since, their clock, and how both forecasts agree."""
    i = r["silence"]
    since, known = r["t"] - s.last[i], np.isfinite(s.step[i])
    mine, theirs = r["t"] - s.begin[i] - forecast[i], np.where(known, since - s.step[i], 1e9)
    both = [(np.abs(mine) < w) & (np.abs(theirs) < w) for w in (0.25, 0.5, 1)]
    return np.column_stack([
        s.partner[i], bins(since, SINCE), lateness(theirs, s.other_kind[i]) * known[:, None],
        lateness((mine + theirs) / 2, s.kind[i]) * known[:, None], *both,
    ])  # fmt: skip


def fit(ce, X, r):
    """(coefficients, log partial likelihood of each start)."""
    used = X.any(0)
    beta = np.zeros(X.shape[1])
    beta[used] = ce.fit(X[:, used], r)[0]
    return beta, loglik(X, r, beta)


def loglik(X, r, beta):
    eta, first = X @ beta, np.flatnonzero(np.diff(r["start"], prepend=-1))
    top, size = np.maximum.reduceat(eta, first), np.diff(np.append(first, len(X)))
    return eta[r["is_start"]] - top - np.log(np.add.reduceat(np.exp(eta - np.repeat(top, size)), first))


# ---------------------------------------------------------------- the three tests


def estimates(ce, s, r, use, L=None, event=None):
    """Pull, and the log hazard ratios of the current round under four descriptions of the past. r holds the rows of
    the silences in `use`."""
    alone, both = Clock(s, use, None, L, event), Clock(s, use, s.offsets, L, event)
    now, own, pulled = current(r), own_clock(s, r, alone.forecast), own_clock(s, r, both.forecast)
    pasts = [now, [now, own], [now, pulled], [now, pulled, others_clock(s, r, both.forecast)]]
    logs = [fit(ce, x if k == 0 else np.column_stack(x), r)[0][:3] for k, x in enumerate(pasts)]
    return np.concatenate([[both.pull], np.ravel(logs)])


def fast(ce, s, r, use, L=None, event=None):
    """Log hazard ratios 0-0.15 s and 0.15-1 s after another start, given everything about the last rounds."""
    f = Clock(s, use, s.offsets, L, event).forecast
    return fit(ce, np.column_stack([current(r, FAST), own_clock(s, r, f), others_clock(s, r, f)]), r)[0][:2]


def held_out(ce, s, r, left):
    """Gain in log likelihood from the offsets, summed over the starts of the silences in `left`, fitted without them."""
    starts, out = left[r["silence"][r["is_start"]]], []
    train, test = pick(r, ~starts), pick(r, starts)
    for offsets in (None, s.offsets):
        f = Clock(s, ~left, offsets).forecast
        beta = fit(ce, np.column_stack([current(train), own_clock(s, train, f)]), train)[0]
        out.append(loglik(np.column_stack([current(test), own_clock(s, test, f)]), test, beta).sum())
    return out[1] - out[0]


def shuffled(s, rng):
    """Offsets permuted among about BLOCK consecutive own starts with a partner, for every listener on its own."""
    out = {}
    for w, x in sorted(s.offsets.items()):
        out[w] = x.copy()
        k = np.flatnonzero(np.isfinite(x))
        for part in np.array_split(k, max(1, round(len(k) / BLOCK))):
            out[w][part] = rng.permutation(x[part])
    return out


# ---------------------------------------------------------------- score

_JOB = {}


def _task(job):
    ce, s, r, base = (_JOB[k] for k in ("ce", "s", "r", "base"))
    what, x = job
    if what == "shuffle":
        return Clock(s, base, shuffled(s, np.random.default_rng([SEED, x]))).pull
    if what == "clear pull":
        return Clock(s, base if x is None else base & (s.date != x), s.clear_offsets).pull
    if what == "held out":
        return held_out(ce, s, r, s.date == x)
    use = base if x is None else base & (s.date != x)
    return (fast if what == "fast" else estimates)(ce, s, pick(r, use[r["silence"][r["is_start"]]]), use)


def run(jobs, procs, ce, s, r, base):
    _JOB.update(ce=ce, s=s, r=r, base=base)
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        return np.array(pool.map(_task, jobs, chunksize=max(1, len(jobs) // (20 * procs))))


def spread(left):
    return np.sqrt((len(left) - 1) / len(left) * ((left - left.mean(0)) ** 2).sum(0))


def jackknife(what, procs, ce, s, r, base=None):
    """(estimate, its values without one date at a time) for the silences in base."""
    base = np.ones(len(s.date), bool) if base is None else base
    full, *left = run([(what, x) for x in (None, *np.unique(s.date[base]))], procs, ce, s, r, base)
    return full, np.array(left)


def ratio(b, se):
    return f"{np.exp(b):.3f} ({np.exp(b - 1.96 * se):.3f} to {np.exp(b + 1.96 * se):.3f})"


def show(name, full, left):
    se = spread(left)
    print(f"  {name}: pull {full[0]:+.3f} ({full[0] - 1.96 * se[0]:+.3f} to {full[0] + 1.96 * se[0]:+.3f})")
    for k, what in enumerate(("own silence only", "+ own rhythm", "+ pull", "+ others' last rounds")):
        at = slice(1 + 3 * k, 4 + 3 * k)
        print(f"      {what:22} HR 0-1 s {ratio(full[at][0], se[at][0])}; 1-2 s {ratio(full[at][1], se[at][1])}; "
              f"2-3 s {ratio(full[at][2], se[at][2])}", flush=True)  # fmt: skip


def readings(pull, p, sides, gain, last, quick, slow):
    """The plan's three readings. last, quick and slow are (log HR, standard error)."""
    lo, hi = (np.exp(last[0] + z * last[1]) for z in (-1.96, 1.96))
    one = "the last round pulls" if p <= 0.05 and pull > 0 and min(sides) > 0 else "no pull shown"
    if one == "the last round pulls" and gain <= 0:
        one += ", without a gain on held-out dates"
    two = "the current round matters" if lo > LEFT else "the last round is enough" if hi < LEFT else "undetermined"
    q_lo, q_hi = (np.exp(quick[0] + z * quick[1]) for z in (-1.96, 1.96))
    three = "starts coincide faster than a reaction" if q_lo > LEFT else "undetermined"
    if q_hi < np.exp(slow[0]) and q_lo <= LEFT:
        three = "a reaction fits"
    return one, two, three


def score(ce, s, r, procs):
    print("== Tests 1 and 2: three cohorts pooled", flush=True)
    everyone = np.ones(len(s.date), bool)
    full, left = jackknife("estimates", procs, ce, s, r)
    show("pooled", full, left)
    share, shares = (1 - x[..., 10] / x[..., 1] for x in (full, left))
    err = 1.96 * spread(shares)
    print(
        f"  share of the 0-1 s effect that the last rounds explain: {share:.3f} ({share - err:.3f} to {share + err:.3f})"
    )
    null = run([("shuffle", k) for k in range(SHUFFLES)], procs, ce, s, r, everyone)
    p = (1 + (np.abs(null) >= abs(full[0]) - 1e-9).sum()) / (1 + SHUFFLES)
    print(f"  pull from shuffled offsets: mean {null.mean():+.4f}, SD {null.std():.4f}; p {p:.4f}")
    dates, sizes = np.unique(s.date[r["silence"][r["is_start"]]], return_counts=True)
    gains = run([("held out", x) for x in dates], procs, ce, s, r, everyone)
    gain = gains.sum() / sizes.sum()
    print(f"  offsets on held-out dates: {gain:+.5f} nats per start, positive on {(gains > 0).sum()} of {len(gains)} "
          "dates: " + ", ".join(f"{x} {g / n:+.4f} ({n})" for x, g, n in zip(dates, gains, sizes, strict=True)))  # fmt: skip
    family = np.array([s.d.of(i, "family") for i in range(len(s.date))])
    sides = [jackknife("estimates", procs, ce, s, r, family == f) for f in FAMILIES]
    for f, x in zip(FAMILIES, sides, strict=True):
        show(f, *x)

    print("== Test 3: only pairs of codas whose pulse intervals tell the two whales apart", flush=True)
    strict = risk_rows(s, strict=True)
    pair, left_pair = jackknife("fast", procs, ce, s, strict)
    err, gap = spread(left_pair), spread(left_pair[:, 0] - left_pair[:, 1])
    print(f"  {strict['start'].max() + 1} starts: HR 0-0.15 s {ratio(pair[0], err[0])}, 0.15-1 s "
          f"{ratio(pair[1], err[1])}, quotient {ratio(pair[0] - pair[1], gap)}")  # fmt: skip
    last = (full[10], spread(left)[10])
    answer = readings(full[0], p, [x[0][0] for x in sides], gain, last, *zip(pair, err, strict=True))
    for k, text in enumerate(answer, 1):
        print(f"READING {k}: {text}")

    print("== Reported, never in a reading", flush=True)
    pair, left_pair = jackknife("fast", procs, ce, s, r)
    err = spread(left_pair)
    print(f"  all pairs: HR 0-0.15 s {ratio(pair[0], err[0])}, 0.15-1 s {ratio(pair[1], err[1])}")
    show("only pairs told apart by pulse interval", *jackknife("estimates", procs, ce, s, strict))
    sure, left_sure = jackknife("clear pull", procs, ce, s, r)
    half = 1.96 * spread(left_sure)
    print(f"  pull with offsets only from such pairs: {sure:+.3f} ({sure - half:+.3f} to {sure + half:+.3f})")
    for cohort in ce.ANCHORS:
        show(cohort, *jackknife("estimates", procs, ce, s, r, s.cohort == cohort))
    busiest = dates[sizes.argmax()]
    show(f"without {busiest}", *jackknife("estimates", procs, ce, s, r, s.date != busiest))


# ---------------------------------------------------------------- gate


def gate(ce, views, parents, repeated, s):
    d = ce.Data(views)
    ce.RIDGE = 0.01  # the parent's own setting for its anchors
    ok = ce.gate(d, ce.risk_rows(d), parents, repeated)
    ce.RIDGE = RIDGE
    print("== Exposure, whether or not a start followed")
    d, o = s.d, s.offset[s.partner]
    print(f"  {sum(v['copies'] for v in d.views)} rows of the others left out as one coda with the listener's; "
          f"{len(d.start)} remain, {s.clear_cue.sum()} of them clear")  # fmt: skip
    print(f"  {len(d.E)} silences ({s.dropped} ended within the last round and are left out), {d.event.sum()} starts, "
          f"{(d.event & s.clear_next).sum()} of them clear")  # fmt: skip
    print(f"  {s.partner.sum()} silences with another start within {ROUND} s of the listener's last; offsets in "
          "quarter seconds from -1.5 s: " + " ".join(map(str, np.histogram(o, np.arange(-1.5, 1.51, 0.25))[0]))
          + f"; SD {o.std():.3f} s")  # fmt: skip
    for whose, kind in (("own", s.kind), ("others'", s.other_kind)):
        print(f"  {whose} rhythm: " + ", ".join(f"{k} {n}" for k, n in zip(KINDS, np.bincount(kind, minlength=5),
              strict=True)))  # fmt: skip
    print(f"GATE: {'pass' if ok else 'failed instrument'}")
    return ok


# ---------------------------------------------------------------- simulated listeners

WORLDS = {
    "own clock only": {},
    "pull 0.25": {"pull": 0.25},
    "pull 0.5": {"pull": 0.5},
    "aims halfway to the others' next start": {"aim": 0.5},
    "aims at the others' next start": {"aim": 1.0},
    "joins 30% of current starts after 0.15-1 s": {"join": 0.3},
    "the same with a pull of 0.5": {"pull": 0.5, "join": 0.3},
    "an unheard trigger sets off both, 20% of rounds": {"trigger": 0.2},
}


def simulate(s, rng, pull=0.0, aim=0.0, join=0.0, trigger=0.0):
    """Real silences and real other whales; the listener's next start is drawn. Returns (lengths, starts)."""
    d, ok = s.d, s.d.event & (s.whole < FAR)
    own = Clock(s, np.ones(len(s.date), bool)).forecast
    spare = {(c, k): (s.whole - own)[ok & (s.cohort == c) & (s.kind == k)]
             for c in np.unique(s.cohort) for k in range(len(KINDS))}  # fmt: skip
    mine, theirs = own + pull * np.nan_to_num(s.offset), s.last + s.step - s.begin
    L, event = d.L.copy(), d.event.copy()
    for i in np.flatnonzero(d.event):
        mean = mine[i] + (aim * (theirs[i] - mine[i]) if abs(theirs[i] - mine[i]) < 2 else 0)
        first = max(s.dur[i] + 0.05, ROUND)
        noise = mean + rng.choice(spare[s.cohort[i], s.kind[i]], 200)
        t = s.begin[i] + (noise[noise > first][0] if (noise > first).any() else first)
        others = d.start[d.of(i, "slice")]
        ahead = others[others > max(d.E[i], s.begin[i] + ROUND)][:1]
        if len(ahead) and rng.random() < trigger:
            t = max(ahead[0] + rng.normal(0, 0.3), s.begin[i] + first)
        if len(ahead) and ahead[0] < t and rng.random() < join:
            t = min(t, ahead[0] + rng.uniform(0.15, 1))
        horizon = min(d.L[i] + 8, 60)
        L[i], event[i] = min(t - d.E[i], horizon), t - d.E[i] <= horizon
    return L, event


def _world(job):
    name, seed = job
    ce, s = _JOB["ce"], _JOB["s"]
    drawn, use = simulate(s, np.random.default_rng([SEED, seed]), **WORLDS[name]), np.ones(len(s.date), bool)
    return np.concatenate([estimates(ce, s, risk_rows(s, *drawn), use, *drawn),
                           fast(ce, s, risk_rows(s, *drawn, strict=True), use, *drawn)])  # fmt: skip


def worlds(ce, s, seeds, procs):
    print(f"== {seeds} simulated data sets per world: mean (SD) of the pull and geometric means of hazard ratios")
    _JOB.update(ce=ce, s=s)
    for name in WORLDS:
        with multiprocessing.get_context("fork").Pool(procs) as pool:
            x = np.array(pool.map(_world, [(name, k) for k in range(seeds)], chunksize=1))
        hr, sd = np.exp(x.mean(0)), x.std(0)
        print(f"  {name}: pull {x[:, 0].mean():+.3f} ({sd[0]:.3f}); HR 0-1 s own silence only {hr[1]:.2f}, + own rhythm {hr[4]:.2f}, "
              f"+ pull {hr[7]:.2f}, + others' last rounds {hr[10]:.2f} (SD of log {sd[10]:.2f}); 1-2 s {hr[11]:.2f}, 2-3 s "
              f"{hr[12]:.2f}; clear pairs 0-0.15 s {hr[13]:.2f} ({sd[13]:.2f}), 0.15-1 s {hr[14]:.2f} ({sd[14]:.2f})",
              flush=True)  # fmt: skip


# ---------------------------------------------------------------- self-tests


def toy(ce, pull=0.0, other=0.0, join=0.0, n=260, tags=4, seed=0):
    """Two whales per tag in a closed loop. Each repeats its own drifting tempo with noise, makes up a share of its
    offset to the other's nearest start of the last round, and may join a start of the current round. `pull` is the
    listener's share, `other` the other whale's."""
    rng, views, share = np.random.default_rng(seed), [], (other, pull)
    for tag in range(tags):
        starts, tempo, plan = [[0.3], [0.0]], np.zeros(2), np.full(2, np.nan)

        def due(w, starts=starts, plan=plan):
            off = nearest(np.array(starts[1 - w]), starts[w][-1])
            return max(plan[w] + share[w] * np.nan_to_num(off), starts[w][-1] + ROUND)

        plan[:] = 4.7, 4.4
        while len(starts[1]) < n:
            w = int(due(1) < due(0))
            t = due(w)
            waiting = 1 - w
            if t > starts[waiting][-1] + ROUND and rng.random() < join:
                plan[waiting] += min(0, t + rng.uniform(0.2, 0.9) - due(waiting))
            starts[w].append(t)
            tempo[w] = 0.95 * tempo[w] + rng.normal(0, 0.1)
            plan[w] = t + 4.4 + tempo[w] + rng.normal(0, 0.3)
        A, B = map(np.array, starts)
        sil = [(x + 1, y - x - 1, True, f"s{tag}", 0) for x, y in itertools.pairwise(B) if y - x > 1.1]
        views.append({"cohort": "S19A wearer", "family": FAMILIES[0], "tag": f"t{tag}", "date": f"2030-01-0{tag + 1}",
                      "silences": sil, "cues": [(x, x + 1, 5, True) for x in A], "own": [B], "third": [np.array([])],
                      "clear starts": {round(x, 6) for x in B}})  # fmt: skip
    return Rounds(ce.Data(views))


def self_test(ce):
    x = np.array([0, 4, 8.1, 8.9, 13.0])
    assert rhythm(x, 0)[1] == 0
    assert rhythm(x, 1) == (4, 1)
    assert np.allclose(rhythm(x, 2), (4.1, 2))
    assert np.allclose(rhythm(x, 4, ROUND), (4.1, 4))  # 8.1 and 8.9 are one round, so the gaps are 4.1 and 4.9
    assert np.isclose(nearest(x, 8.4), -0.3)
    assert np.isnan(nearest(x, 6))
    five = np.array([0, 0.2, 0.4, 0.5, 0.6])
    assert one_coda(five, five + 0.7)  # an echo
    assert one_coda(five, np.array([0.2005, 0.9, 1.3]))  # a shared click
    assert not one_coda(five, five * 1.05 + 0.031)
    assert not one_coda(five, five + 3)

    rng = np.random.default_rng(0)
    x, group = rng.normal(0, 1, (3000, 2)), np.arange(3000) % 2
    y = x @ [1, 0.5] + group + rng.exponential(0.3 + 0.3 * group)  # skewed errors, censored later where x is larger
    stop = 1 + x[:, 1] + rng.uniform(-1, 1, 3000)
    assert np.allclose(rank_regression(x, np.minimum(y, stop), y <= stop, group), (1, 0.5), atol=0.05)
    assert median_left(np.array([3.0, 1, 2, 4, 5]), np.array([1, 1, 0, 1, 1], bool)) == 4

    s = toy(ce, pull=0.4, other=0.4)
    r = risk_rows(s)
    others = s.d.start
    for q in np.random.default_rng(1).choice(len(r["t"]), 300, replace=False):  # rows against a direct count
        i, t = r["silence"][q], r["t"][q]
        mine = others[s.d.of(i, "slice")]
        later = mine[(mine > s.begin[i] + ROUND) & (mine <= t)]
        assert np.isclose(r["now"][q], t - later[-1]) if len(later) else np.isinf(r["now"][q])
        near = np.abs(mine - s.begin[i])
        assert np.isclose(abs(s.offset[i]), near.min()) if near.min() <= ROUND else not s.partner[i]
    assert (current(r).sum(1) == np.isfinite(r["now"])).all()
    strict = risk_rows(s, strict=True)  # every coda of the toy is clear
    assert (strict["now"] == r["now"]).all()
    assert np.isinf(strict["unclear"]).all()
    assert np.allclose(own_clock(s, r, s.usual)[:, 1:].sum(1), 1)
    mixed = shuffled(s, np.random.default_rng(2))
    for w, x in s.offsets.items():
        assert (np.isfinite(mixed[w]) == np.isfinite(x)).all()
        assert sorted(mixed[w][np.isfinite(x)]) == sorted(x[np.isfinite(x)])
        assert (mixed[w] != x)[np.isfinite(x)].any()

    out = {}
    for name, kw in {
        "own clocks": {}, "only the listener corrects": {"pull": 0.4}, "only the other corrects": {"other": 0.6},
        "both correct": {"pull": 0.4, "other": 0.4}, "both join": {"join": 0.5},
    }.items():  # fmt: skip
        x = [toy(ce, seed=k, **kw) for k in range(4)]
        out[name] = np.mean([estimates(ce, y, risk_rows(y), y.dur > 0) for y in x], 0)
        print(f"  toy, {name}: pull {out[name][0]:+.3f}, HR 0-1 s {np.exp(out[name][1]):.2f}, given the last rounds "
              f"{np.exp(out[name][10]):.2f}")  # fmt: skip
        assert abs(out[name][0] - kw.get("pull", 0)) < 0.1
        assert np.exp(out[name][10]) > 1.5 if "join" in kw else np.exp(out[name][10]) < LEFT

    good = (0.3, 0.001, (0.2, 0.4), 0.01, (0.1, 0.05), (0.0, 0.1), (0.6, 0.1))
    assert readings(*good) == ("the last round pulls", "the last round is enough", "a reaction fits")
    assert readings(0.3, 0.001, (-0.1, 0.4), 0.01, (0.7, 0.05), (0.7, 0.1), (0.6, 0.1)) == (
        "no pull shown", "the current round matters", "starts coincide faster than a reaction")  # fmt: skip
    assert readings(0.3, 0.001, (0.1, 0.4), -0.01, (0.2, 0.05), (0.3, 0.2), (0.6, 0.1)) == (
        "the last round pulls, without a gain on held-out dates", "undetermined", "undetermined")  # fmt: skip
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--procs", type=int, default=1)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--worlds", type=int, metavar="SEEDS")
    mode.add_argument("--test", action="store_true")
    args = ap.parse_args()
    ce = parent(args.data)
    if args.test:
        return self_test(ce)
    views, parents, clear, repeated = ce.load(args.data)
    s = Rounds(ce.Data(screened(ce, views, parents, clear)))
    if args.worlds:
        return worlds(ce, s, args.worlds, args.procs)
    if gate(ce, views, parents, repeated, s) and not args.gate:
        score(ce, s, risk_rows(s), args.procs)


if __name__ == "__main__":
    main()
