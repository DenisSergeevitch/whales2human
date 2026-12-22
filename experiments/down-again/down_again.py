"""Does a whale go down to hunt again sooner after its companion has been feeding a lot?

down_again.py D --plan   who qualifies and power in shuffled worlds; the true pairing of cue and pause is never scored
down_again.py D          the same counts, then the score and the planned checks

D holds clall.txt (S429C), Manuscript_mtab_etab.Rd (S148M) and Supplementary_data.Rdata (S160W).
Hunts, buzzes, clocks and the phase correction follow ../stay-for-food (T-1445). Rules: plan.md
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stay-for-food"))
import stay_for_food as s  # noqa: E402

TRAVEL, WINDOW, CAP = 5, 2400, 3600


def cases(groups, future=False, sonar=False, sure=False, window=WINDOW):
    """One row per finished hunt: date, listener, companion's news, own news, own hunt in minutes, log pause to the next hunt."""
    out = []
    for i, g in enumerate(groups.values()):
        for n, (b, ob) in enumerate(g.values()):
            rows, hunts = [], np.flatnonzero(b.hunt)
            for k, nxt in zip(hunts[:-1], hunts[1:]):
                end, again = b.end[k], b.start[nxt]
                if not b.good[k] or sure and b.doubtful[nxt]:
                    continue
                if b.base is not None and not sonar:
                    m, ok = b.base
                    span = (m > b.start[k] - 60) & (m < min(again, end + CAP))
                    if not span.any() or not ok[span].all():
                        continue
                low, high = max(b.start[k], end - window), end - TRAVEL
                if future:                              # after the listener has gone down again
                    low, high = again, again + window
                heard = [a.news(low + ob - oa, high + ob - oa) for a, oa in g.values() if a is not b]
                heard = [x for x in heard if np.isfinite(x)]
                if heard:
                    rows.append((i, 10 * i + n, np.mean(heard), b.news(b.start[k], end), b.length[k] / 60,
                                 np.log(min(again - end, CAP) / 60)))
            if len(rows) >= 3:
                out += rows
    return np.array(out).reshape(-1, 6)


def load(clicks, dates, minutes, mark="buzz"):
    """The tags of stay-for-food, with sonar kept apart from the other reasons to drop a hunt."""
    groups = s.load(clicks, dates, {}, mark)
    for g in groups.values():
        for k, (t, _) in g.items():
            t.good, t.base = t.whole.copy(), minutes.get(k)
    return groups


def fit(r, news, rest):
    """Slope of log pause on the companion's news, given the listener's own news and hunt length; and its t. Rows are worlds.
    rest: (worlds, cases, 3) with own news, hunt length, log pause, centred within each listener."""
    z, y = rest[..., :2], rest[..., 2]
    x = np.broadcast_to(news, y.shape)
    inv = np.linalg.pinv(np.einsum("wci,wcj->wij", z, z))

    def out(v):
        return v - np.einsum("wci,wi->wc", z, np.einsum("wij,wj->wi", inv, np.einsum("wcj,wc->wj", z, v)))

    x, y = out(x), out(y)
    b = (x * y).sum(1) / (x * x).sum(1)
    free = len(r) - len(np.unique(r[:, 1])) - 3
    return b, b * np.sqrt((x * x).sum(1) * free / ((y - b[:, None] * x) ** 2).sum(1))


def parts(r):
    c = np.array([s.centred(v, r[:, 1]) for v in r[:, 2:].T])
    return c[0], c[1:].T


def score(r, rng, n=9999):
    """Slope, one-sided p for a shorter pause, middle 90% by chance: hunts shuffled whole within each listener."""
    news, rest = parts(r)
    (b,), (t,) = fit(r, news, rest[None])
    b0, t0 = fit(r, news, rest[s.deal(r[:, 1], n, rng)])
    return b, (1 + (t0 <= t + 1e-12).sum()) / (n + 1), np.percentile(b0, [5, 95])


def tell(name, r, rng):
    if len(r) < 10:
        return print(f"  {name:42s} {len(r):3d} hunts, too few")
    b, p, (lo, hi) = score(r, rng)
    sd = parts(r)[0].std()
    print(f"  {name:42s} {len(r):3d} hunts, pause {np.exp(b * sd) - 1:+5.0%} per usual spread of news, chance"
          f" {np.exp(lo * sd) - 1:+.0%} to {np.exp(hi * sd) - 1:+.0%}, p shorter {p:.4f}")
    return b * sd, p


def power(r, rng, worlds=300, n=399):
    news, rest = parts(r)
    print(f"  {len(r)} hunts, spread of the news {news.std():.2f} buzzes per ten minutes, of the pause {rest[:, 2].std():.2f} log units")
    for cut in (0, .1, .15, .2, .3, .4):
        hit = 0
        for order in s.deal(r[:, 1], worlds, rng):
            w = r.copy()
            w[:, 3:] = r[order, 3:]
            w[:, 5] += np.log(1 - cut) * news / news.std()
            hit += score(w, rng, n)[1] <= .05
        print(f"    pause {cut:.0%} shorter per usual spread of news: found in {hit / worlds:.0%}")


def others(clicks):
    """The eight other near dates, whose lists hold no buzzes, by pauses in the usual clicks, as in stay-for-food."""
    cs = s.cs
    d = {k: g[0] for k, g in (cs.DEPTH | cs.SHARED_CLICKS | cs.NOMINAL).items() if k not in s.NEAR}
    g = load(clicks, d, {}, "pause")
    for t, o in g["sw02_254"].values():
        t.good &= t.start >= cs.QUIET["sw02_254"] - o
    t, _ = g["sw15_078"]["sw15_078c"]                   # its clock jumps at 16,346 s
    t.good &= t.end <= 16316 - CAP
    t.hunt = t.hunt & (t.end <= 16316)
    return g


def forecast(r):
    """Mean error of the log pause of a hunt left out, without and with the companion's news."""
    d = np.c_[(r[:, 1:2] == np.unique(r[:, 1])).astype(float), r[:, 3:5], r[:, 2]]
    e = np.zeros((len(r), 2))
    for k in range(len(r)):
        o = np.arange(len(r)) != k
        for c, x in enumerate((d[:, :-1], d)):
            e[k, c] = abs(r[k, 5] - x[k] @ np.linalg.lstsq(x[o], r[o, 5], rcond=None)[0])
    return e.mean(0)


def main():
    folder, rng = Path(sys.argv[1]), np.random.default_rng(20261222)
    clicks, minutes = s.cs.read(folder / "clall.txt"), s.ss.baseline(folder)
    near, far, other = load(clicks, s.NEAR, minutes), load(clicks, s.FAR, minutes), others(clicks)
    r = cases(near)
    for i, d in enumerate(near):
        q = r[r[:, 0] == i]
        print(f"  {d}: {len(q)} hunts of {len(np.unique(q[:, 1]))} listeners, {(q[:, 5] >= np.log(CAP / 60)).sum()} pauses cut at an hour")
    print(f"  with sonar {len(cases(near, sonar=True))}, unheard check {len(cases(near, future=True))}, far {len(cases(far))}, other dates {len(cases(other))}")
    print(f"  usual pause {np.exp(np.median(r[:, 5])):.1f} min")
    if sys.argv[2:] == ["--plan"]:
        print("power, near dates")
        power(r, rng)
        print("power, near dates with sonar hunts")
        power(cases(near, sonar=True), rng)
        print("power, pauses on the other dates")
        power(cases(other), rng)
        return
    got, p = tell("near dates (decides)", r, rng)
    for i, d in enumerate(near):
        tell("only " + d, r[r[:, 0] == i], rng)
    left = [tell("without " + d, r[r[:, 0] != i], rng)[0] for i, d in enumerate(near)]
    later = tell("companion's news after the next start", cases(near, future=True), rng)
    tell("the listener's own buzzes instead", r[:, [0, 1, 3, 2, 4, 5]], rng)
    tell("next start not beside shared clicks", cases(near, sure=True), rng)
    tell("last 20 minutes of the hunt", cases(near, window=1200), rng)
    tell("with sonar hunts", cases(near, sonar=True), rng)
    tell("far pair, 40 to 54 km", cases(far), rng)
    tell("other dates, pauses for buzzes", cases(other), rng)
    print("  error for a hunt left out, log units: own history {:.3f}, with the news {:.3f}".format(*forecast(r)))
    ok = p <= .05, max(left) < 0, got < later[0]
    print("rule: p at most .05", bool(ok[0]), "| shorter without any one date", bool(ok[1]), "| more than the unheard buzzes", bool(ok[2]))
    print("verdict:", "supported on reused recordings" if all(ok) else "inconclusive" if ok[0] else "not supported")


if __name__ == "__main__":
    main()
