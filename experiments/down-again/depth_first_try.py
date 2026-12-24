"""Set aside before scoring for lack of power (see plan.md). Only --plan was ever run.

After a companion's hunt with many feeding buzzes, does a whale move its next hunt toward that companion's depth?

depth_first_try.py D --plan   who qualifies and power on dealt buzz counts; the true pairing is never scored
depth_first_try.py D          the same counts, then the score and the planned checks

D holds clall.txt (S429C), Manuscript_mtab_etab.Rd (S148M) and Supplementary_data.Rdata (S160W).
Hunts follow ../companion-stop (T-1229), buzzes, clocks and baseline minutes ../stay-for-food (T-1445). Rules: plan.md
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stay-for-food"))
import stay_for_food as s  # noqa: E402

TRAVEL, FRESH, LONGEST, CLIP = 5, 3600, 4200, 1.0


def scale(x):
    """Ranks from -1 (poorest) to +1 (richest), 0 where unknown."""
    out, ok = np.zeros(len(x)), np.isfinite(x)
    v = x[ok]
    if len(v) > 1:
        rank = (v[:, None] > v).sum(1) + ((v[:, None] == v).sum(1) - 1) / 2
        out[ok] = 2 * rank / (len(v) - 1) - 1
    return out


class Tag:
    """The hunts of one tag, in order: start, end, log median depth of the usual clicks, buzzes per hour."""

    def __init__(self, t, z, minutes=None, deep=200):
        w, b = s.cs.Whale(t, z), s.buzzes(t)
        gap = np.r_[9, np.diff(t), 9]
        zu = z[(gap[:-1] > .2) & (gap[1:] > .2)]
        length = w.end - w.start
        k = np.flatnonzero(w.hunt & (length <= LONGEST))
        self.start, self.end = w.start[k], w.end[k]
        self.depth = np.array([np.log(np.nanmedian(zu[(w.t >= a) & (w.t <= e)])) for a, e in zip(self.start, self.end)])
        n = np.array([((b[:, 0] >= a) & (b[:, 1] <= e)).sum() for a, e in zip(self.start, self.end)])
        self.rate = np.where(w.whole[k], n / length[k] * 3600, np.nan)
        self.quiet = np.ones(len(k), bool)      # free of naval sonar, where that is known
        if minutes is not None:
            m, ok = minutes
            self.quiet = np.array([ok[(m > a - 60) & (m < e)].all() and ((m > a - 60) & (m < e)).any()
                                   for a, e in zip(self.start, self.end)])


def load(clicks, dates, minutes):
    return {d: {k: (Tag(*clicks[k], minutes.get(k)), o) for k, o in tags.items()} for d, tags in dates.items()}


def cases(groups, later=False, sonar=False):
    """One row per listener's next hunt and companion:
    date, listener, companion, companion's hunt, previous depth, gap to the companion's depth, own richness, next depth, weight.
    With later: the companion's first hunt that ends after the listener's next hunt has begun, buzzes not yet heard; depth stays."""
    rows, names = [], []
    for i, (date, tags) in enumerate(groups.items()):
        for b, (B, ob) in tags.items():
            own, new = scale(B.rate), []
            for k in range(len(B.start) - 1):
                if B.start[k + 1] - B.end[k] > FRESH or not (sonar or B.quiet[k] and B.quiet[k + 1]):
                    continue
                now, heard = B.start[k + 1] + ob, []
                for a, (A, oa) in tags.items():
                    if a == b or not np.isfinite(A.rate).sum() >= 4 or np.nanmedian(A.rate) == 0:
                        continue
                    j = np.flatnonzero(np.isfinite(A.rate) & (A.end + oa <= now - TRAVEL) & (A.end + oa > now - FRESH))
                    if len(j) == 0:
                        continue
                    j = cue = j[-1]
                    if later:
                        q = np.flatnonzero(np.isfinite(A.rate) & (A.end + oa > now) & (A.start + oa < now + FRESH))
                        if len(q) == 0:
                            continue
                        cue = q[0]
                    if a not in names:
                        names.append(a)
                    heard.append([i, 0, names.index(a), cue, B.depth[k], np.clip(A.depth[j] - B.depth[k], -CLIP, CLIP), own[k], B.depth[k + 1]])
                new += [h + [1 / len(heard)] for h in heard]
            if len({r[4] for r in new}) >= 3:
                if b not in names:
                    names.append(b)
                for r in new:
                    r[1] = names.index(b)
                rows += new
    return np.array(rows).reshape(-1, 9), names


def design(r, who=None):
    """The rival forecast: listener's own mean and last depth, the companion's depth, and the pull after its own good hunt."""
    who = r[:, 1] if who is None else who
    return np.c_[(who[:, None] == np.unique(who)).astype(float), r[:, 4], r[:, 5], r[:, 5] * r[:, 6]]


def fit(r, news, y=None):
    """Coefficient of gap x news given the rival forecast, and its t. news: one column per world."""
    w = np.sqrt(r[:, 8])[:, None]
    q, sv, _ = np.linalg.svd(design(r) * w, full_matrices=False)
    q = q[:, sv > 1e-9 * sv[0]]
    y = (r[:, 7] if y is None else y).reshape(len(r), -1) * w
    x = news.reshape(len(r), -1) * r[:, 5:6] * w
    x, y = x - q @ (q.T @ x), y - q @ (q.T @ y)
    b = (x * y).sum(0) / (x * x).sum(0)
    return b, b * np.sqrt((x * x).sum(0) / ((y - b * x) ** 2).sum(0) * (len(r) - q.shape[1] - 1))


def richness(groups, names):
    found = {k: scale(A.rate) for g in groups.values() for k, (A, _) in g.items()}
    whole = {k: np.isfinite(A.rate) for g in groups.values() for k, (A, _) in g.items()}
    return [found[n] for n in names], [whole[n] for n in names]


def news(r, rich, n=0, rng=None, whole=None, turn=False):
    """The companion's richness in each case, or n worlds in which each companion's counts are dealt anew to its hunts."""
    a, k = r[:, 2].astype(int), r[:, 3].astype(int)
    if not n:
        return np.array([rich[i][j] for i, j in zip(a, k)])
    out = np.empty((len(r), n))
    for i in np.unique(a):
        at = np.flatnonzero(whole[i])
        v = np.tile(rich[i][at], (n, 1))
        v = np.array([np.roll(x, rng.integers(len(x))) for x in v]) if turn else rng.permuted(v, axis=1)
        full = np.zeros((n, len(rich[i])))
        full[:, at] = v
        out[a == i] = full[:, k[a == i]].T
    return out


def score(groups, r, names, rng, n=9999, turn=False):
    rich, whole = richness(groups, names)
    b, t = fit(r, news(r, rich))
    b0, t0 = fit(r, news(r, rich, n, rng, whole, turn))
    return b[0], (1 + (t0 >= t[0] - 1e-12).sum()) / (n + 1), np.percentile(b0, [5, 95])


def tell(name, groups, rng, turn=False, **how):
    r, names = cases(groups, **how)
    if len(r) < 12:
        return print(f"  {name:44s} {len(r):3d} cases, too few")
    b, p, (lo, hi) = score(groups, r, names, rng, turn=turn)
    print(f"  {name:44s} {len(r):3d} cases {b:+.2f}  chance {lo:+.2f} to {hi:+.2f}  p {p:.4f}")
    return b, p


def power(groups, rng, worlds=400, n=499):
    """Counts dealt anew, then the listener moves by `pull` x richness x gap toward the companion."""
    r, names = cases(groups)
    rich, whole = richness(groups, names)
    for pull in (0, .1, .2, .3, .4, .5):
        hit = 0
        for x in news(r, rich, worlds, rng, whole).T:
            y = r[:, 7] + pull * x * r[:, 5]
            hit += (1 + (fit(r, news(r, rich, n, rng, whole), y)[1] >= fit(r, x, y)[1][0]).sum()) / (n + 1) <= .05
        print(f"  {pull:.1f}: richest minus poorest hunt closes {2 * pull:.0%} more of the distance: found in {hit / worlds:.0%}")


def forecast(groups, rng):
    """Error of the next log depth for a left-out hunt, without and with the news."""
    r, names = cases(groups)
    x = np.c_[design(r), news(r, richness(groups, names)[0]) * r[:, 5]]
    hunt, w, err = r[:, 1] * 1e6 + r[:, 4], np.sqrt(r[:, 8])[:, None], np.zeros((len(r), 2))
    for h in np.unique(hunt):
        out = hunt == h
        for c, m in enumerate((x[:, :-1], x)):
            beta = np.linalg.lstsq((m * w)[~out], (r[:, 7:8] * w)[~out], rcond=None)[0][:, 0]
            err[out, c] = np.abs(r[out, 7] - m[out] @ beta)
    for i, d in [(None, "all"), *enumerate(groups)]:
        k = np.ones(len(r), bool) if i is None else r[:, 0] == i
        if k.any():
            print(f"  {d:12s}", "own history {:.3f}, with the news {:.3f}".format(*np.average(err[k], 0, r[k, 8])))


def main():
    folder, plan, rng = Path(sys.argv[1]), sys.argv[2:] == ["--plan"], np.random.default_rng(20261222)
    clicks, minutes = s.cs.read(folder / "clall.txt"), s.ss.baseline(folder)
    near, far = load(clicks, s.NEAR, minutes), load(clicks, s.FAR, minutes)
    for name, g in (near | far).items():
        r, names = cases({name: g})
        print(f"  {name}: {len(r)} cases, {len({(x[1], x[4]) for x in r})} next hunts of {len(set(r[:, 1]))} listeners,"
              f" {len(cases({name: g}, sonar=True)[0])} with sonar hunts, {len(cases({name: g}, later=True)[0])} for the unheard check")
    if plan:
        r, _ = cases(near)
        print(f"  distance to the companion's last depth: median {np.median(np.exp(np.abs(r[:, 5])) - 1):.0%}, middle 80%",
              *(f"{np.exp(q) - 1:.0%}" for q in np.percentile(np.abs(r[:, 5]), [10, 90])))
        print("power, near dates")
        power(near, rng)
        print("power, near dates with sonar hunts")
        plain = cases.__defaults__
        cases.__defaults__ = (False, True)
        power(near, rng)
        cases.__defaults__ = plain
        return
    print("share of the distance closed per step of richness (richest minus poorest is two steps)")
    got, p = tell("near dates (decides)", near, rng)
    left = [x[0] for d in near if (x := tell("without " + d, {k: v for k, v in near.items() if k != d}, rng))]
    for d in near:
        tell("only " + d, {d: near[d]}, rng)
    later = tell("companion's next hunt, not yet heard", near, rng, later=True)
    tell("counts turned, order kept", near, rng, turn=True)
    tell("with sonar hunts", near, rng, sonar=True)
    tell("far pair, 40 to 54 km", far, rng)
    print("error of the forecast for a hunt left out, log depth")
    forecast(near, rng)
    ok = p <= .05, min(left) > 0, got > later[0]
    print("rule: p at most .05", bool(ok[0]), "| above zero without any one date", bool(ok[1]), "| above the unheard buzzes", bool(ok[2]))
    print("verdict:", "supported on reused recordings" if all(ok) else "inconclusive" if ok[0] else "not supported")


if __name__ == "__main__":
    main()
