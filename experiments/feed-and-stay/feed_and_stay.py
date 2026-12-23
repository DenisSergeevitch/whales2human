"""Do a hunting whale's feeding buzzes so far tell how much longer it will keep hunting?

feed_and_stay.py D --plan   who qualifies, clock checks and power in shuffled worlds; the true pairing is never scored
feed_and_stay.py D          the same counts, then the score and its checks

D holds clall.txt (S429C), Manuscript_mtab_etab.Rd (S148M) and Supplementary_data.Rdata (S160W).
Hunts follow ../companion-stop (T-1229), buzzes and tags ../good-hunt (T-1387). Prints no click times. Rules: plan.md
"""
import hashlib
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / n) for n in ("companion-stop", "good-hunt", "silence-or-schedule")]
import companion_stop as cs  # noqa: E402
import good_hunt as gh  # noqa: E402
import silence_or_schedule as ss  # noqa: E402

AGE, LEAST, LONGEST = 1200, 3, 4200     # a longer hunt is likely two dives with a missed surfacing, as in #1445
SEEN = "sw03_253", "sw18_140", "sw19_241", "sw21_215"      # #1445 scored their own-buzz slope
KNOWN = {"sw17_186a": 7020.2, "sw17_186b": 1920.2, "sw19_241a": 66.0, "sw19_241b": 1.0}    # from T-1328


def miss(t, z, minute, depth, lags):
    """Median gap between table depth and click depth for each start of the table on the tag's own clock."""
    when = minute[:, None] + lags
    i = np.clip(np.searchsorted(t, when), 1, len(t) - 1)
    i -= (when - t[i - 1]) < (t[i] - when)
    gap = np.where(np.abs(t[i] - when) < 3, np.abs(z[i] - depth[:, None]), np.nan)
    enough = np.isfinite(gap).sum(0) >= 100
    out = np.full(len(lags), np.inf)
    out[enough] = np.nanmedian(gap[:, enough], 0)
    return out


def baseline(folder, tags, clicks):
    """Tag seconds of the minutes that the source studies call baseline, with the table put on the tag's clock by depth."""
    import rdata
    warnings.filterwarnings("ignore")
    for name, digest in ss.FILES.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, "a different " + name
    old = rdata.read_rda(folder / "Manuscript_mtab_etab.Rd")["mtab"]
    new = rdata.read_rda(folder / "Supplementary_data.Rdata")
    mask, new, out, fit = np.asarray(new["fitBool_baseline"], bool), new["mtab"], {}, []
    for tag in tags:
        late = tag.startswith("sw19")
        table, when, name = (new, "datetime", "ind") if late else (old, "Start_UTC", "Tag_ID")
        k = (table[name].astype(str) == tag).to_numpy()
        assert k.any(), "no minutes for " + tag
        minute, depth = table[when].to_numpy(float)[k], table["depth_first"].to_numpy(float)[k]
        good = mask[k] if late else (table["Session"].astype(str) == "Baseline").to_numpy()[k]
        minute -= minute[0]
        t, z = (v[np.isfinite(clicks[tag][1])] for v in clicks[tag])
        ok = np.isfinite(depth)
        rough = np.arange(-3600, 20001, 20.)
        e = miss(t, z, minute[ok], depth[ok], rough)
        best = rough[e.argmin()]
        fine = np.arange(best - 30, best + 31)
        f = miss(t, z, minute[ok], depth[ok], fine)
        start = fine[f.argmin()]
        fit.append((f.min(), e[np.abs(rough - best) > 300].min()))
        assert abs(start - KNOWN.get(tag, start)) < 2, "clock of " + tag
        out[tag] = minute + start, good
    fit = np.array(fit)
    print(f"clocks by depth: {len(fit)} tags, median miss at most {fit[:, 0].max():.1f} m, at least {fit[:, 1].min():.0f} m elsewhere; known starts within 2 s")
    return out


def quiet(minutes, start, end):
    """The whole hunt lies in listed baseline minutes."""
    m, good = minutes
    k = (m > start - 60) & (m < end)
    return k.sum() >= (end - start) / 60 - 1 and good[k].all()


def tag_rows(t, z, minutes, age):
    """Per hunt that lasted beyond `age`: buzzes by then, minutes left, first buzz, depth, first depth, buzzes of neighbours."""
    w, b = cs.Whale(t, z), gh.buzzes(t)
    hunts = np.flatnonzero(w.hunt & (w.end - w.start <= LONGEST))
    first = np.array([((b >= w.start[k]) & (b < min(w.start[k] + age, w.end[k]))).sum() for k in hunts], float)
    first[w.end[hunts] - w.start[hunts] <= age] = np.nan
    first[~w.seen_start[hunts]] = np.nan
    rows = []
    for n, k in enumerate(hunts):
        s, e = w.start[k], w.end[k]
        if not w.whole[k] or e - s <= age or (minutes is not None and not quiet(minutes, s, e)):
            continue
        near = b[(b >= s) & (b < s + age)]
        deep = z[(t >= s) & (t < s + age)]
        rows.append((first[n], (e - s - age) / 60, (near[0] - s if len(near) else age) / 60, np.nanmedian(deep), deep[0],
                     first[n - 1] if n and hunts[n - 1] == k - 1 else np.nan,
                     first[n + 1] if n + 1 < len(hunts) and hunts[n + 1] == k + 1 else np.nan))
    return rows


def table(clicks, tags, minutes, age=AGE):
    """Columns: date, whale, then those of tag_rows."""
    dates, out = sorted({t[:8] for t in tags}), []
    for n, tag in enumerate(tags):
        rows = tag_rows(*clicks[tag], minutes.get(tag), age)
        if len(rows) >= LEAST:
            out += [(dates.index(tag[:8]), n, *r) for r in rows]
    return np.array(out, float), dates


def centred(x, who):
    x = np.array(x, float)
    for n in np.unique(who):
        x[..., who == n] -= x[..., who == n].mean(-1, keepdims=True)
    return x


def deal(who, n, rng):
    """Orders that shuffle hunts within each whale."""
    order = np.tile(np.arange(len(who)), (n, 1))
    for w in np.unique(who):
        k = np.flatnonzero(who == w)
        order[:, k] = k[np.argsort(rng.random((n, len(k))), 1)]
    return order


def slope(rows, column=2, beside=()):
    """Minutes left per buzz, within whales, and what is needed to shuffle it."""
    who = rows[:, 1]
    x, y = centred(rows[:, column], who), centred(rows[:, 3], who)
    if beside:
        Q = np.linalg.qr(np.column_stack([centred(rows[:, c], who) for c in beside]))[0]
        x, y = x - Q @ (Q.T @ x), y - Q @ (Q.T @ y)
    return (x * y).sum() / (x * x).sum(), x, y


def score(rows, rng, n=9999, **how):
    got, x, y = slope(rows, **how)
    null = (x[deal(rows[:, 1], n, rng)] * y).sum(1) / (x * x).sum()
    return got, (1 + (null >= got - 1e-12).sum()) / (n + 1), (1 + (np.abs(null) >= abs(got) - 1e-12).sum()) / (n + 1)


def usable(rows, *columns):
    """Hunts with these columns known, of whales that keep LEAST of them."""
    rows = rows[np.isfinite(rows[:, columns]).all(1)]
    return rows[[(rows[:, 1] == w).sum() >= LEAST for w in rows[:, 1]]]


def tell(name, rows, rng, **how):
    got, p, both = score(rows, rng, **how)
    print(f"  {name:46s} {len(rows):3d} hunts {len(np.unique(rows[:, 1])):2d} whales {got:+6.2f}  p {p:.4f}  two-sided {both:.4f}")
    return got, p


def power(rows, rng, worlds=400, n=299):
    who, (_, x, y) = rows[:, 1], slope(rows)
    print(f"  spread within a whale: {x.std():.2f} buzzes, {y.std():.2f} minutes left")
    for minutes in (0, .5, .75, 1, 1.5, 2):
        hit = 0
        for order in deal(who, worlds, rng):
            world = rows.copy()
            world[:, 3] = rows[order, 3] + minutes / x.std() * rows[:, 2]
            hit += score(world, rng, n)[1] <= .05
        print(f"  {minutes:4.2f} min longer per spread ({minutes / x.std():.2f} per buzz): found in {hit / worlds:.0%}")


def useful(rows):
    """Mean error of the minutes left: the whale's other hunts, and the same with a slope fitted on other dates."""
    plain, better = [], []
    for d in np.unique(rows[:, 0]):
        b = slope(rows[rows[:, 0] != d])[0]
        for w in np.unique(rows[rows[:, 0] == d, 1]):
            x, y = rows[rows[:, 1] == w][:, 2:4].T
            n = len(y)
            mean, usual = (y.sum() - y) / (n - 1), (x.sum() - x) / (n - 1)
            plain += list(np.abs(y - mean))
            better += list(np.abs(y - mean - b * (x - usual)))
    return np.mean(plain), np.mean(better)


def main():
    folder, plan, rng = Path(sys.argv[1]), sys.argv[2:] == ["--plan"], np.random.default_rng(20261223)
    clicks = cs.read(folder / "clall.txt")
    every = sorted(gh.load(folder / "clall.txt"))
    fresh, seen = [t for t in every if not t.startswith(SEEN)], [t for t in every if t.startswith(SEEN)]
    minutes = baseline(folder, [t for t in every if t.startswith(cs.NORWAY)], clicks)
    rows, dates = table(clicks, fresh, minutes)
    north = np.array([d.startswith(cs.NORWAY) for d in dates])[rows[:, 0].astype(int)]
    print(f"{len(fresh)} tags with buzz marks outside #1445; {len(rows)} hunts of {len(np.unique(rows[:, 1]))} whales on {len(np.unique(rows[:, 0]))} dates count, {north.sum()} hunts off Norway")
    if plan:
        return power(rows, rng)
    print("minutes left at minute 20, per buzz made by then")
    got, p = tell("fresh dates (decides)", rows, rng)
    draws = [rows[rows[:, 0] == d] for d in np.unique(rows[:, 0])]
    boot = []
    for _ in range(4999):
        pick = [draws[i] for i in rng.integers(len(draws), size=len(draws))]
        xy = [slope(r)[1:] for r in pick]
        boot.append(sum((x * y).sum() for x, y in xy) / sum((x * x).sum() for x, _ in xy))
    print("  95%% over dates %+.2f to %+.2f" % tuple(np.percentile(boot, [2.5, 97.5])))
    left = [slope(rows[rows[:, 0] != d])[0] for d in np.unique(rows[:, 0])]
    print(f"  without any one date {min(left):+.2f} to {max(left):+.2f}")
    held, _ = tell("first buzz, depth and first depth held", rows, rng, beside=(4, 5, 6))
    tell("off Norway", rows[north], rng)
    tell("warm water", rows[~north], rng)
    both = usable(rows, 7), usable(rows, 8)
    for name, r, c in (("hunt before", both[0], 7), ("hunt after", both[1], 8)):
        tell(f"buzzes of the {name} instead", r, rng, column=c)
        tell("  this hunt's, same hunts", r, rng)
    beyond = all(slope(r)[0] > slope(r, column=c)[0] for r, c in ((both[0], 7), (both[1], 8)))
    for m in (15, 25, 30):
        tell(f"decision at minute {m}", table(clicks, fresh, minutes, 60 * m)[0], rng)
    tell("all hunts, sonar or not", table(clicks, fresh, {})[0], rng)
    tell("the four dates of #1445", table(clicks, seen, minutes)[0], rng)
    plain, better = useful(rows)
    print(f"  mean error of the minutes left: {plain:.2f} from the whale's other hunts, {better:.2f} with its buzzes")
    ok = p <= .05, min(left) > 0, held >= got / 2 > 0, beyond
    print("rule: p at most .05", bool(ok[0]), "| above zero without any one date", bool(ok[1]),
          "| half remains with depth and first buzz held", bool(ok[2]), "| above both neighbouring hunts", bool(ok[3]))
    print("verdict:", "supported on reused recordings" if all(ok) else "inconclusive" if ok[0] else "not supported")


if __name__ == "__main__":
    main()
