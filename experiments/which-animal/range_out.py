"""Shared depth with the range taken out, without the days of other animals. The second half of its planned test, which which.py left out.
Asked after @lemonleks had the number: no vote, no plan before it. Needs numpy.

    python3 range_out.py [FIRST]     FIRST: folder with first-minutes.csv and first-pairs.csv of another version of 2018-2019"""
import sys
from pathlib import Path

import numpy as np

import which

ADEON = which.HERE.parent / "adeon"
sys.path.insert(0, str(ADEON))
import same_range  # noqa: E402
import vertical  # noqa: E402
import vertical_tables as tables  # noqa: E402

SEASONS = (("2019-2020, planned", "vertical-minutes", "heading-pairs"), ("2017-2018", "season-minutes", "season-pairs"), ("2018-2019, exploring", "first-minutes", "first-pairs"))


def load(minutes, pairs, first):
    tables.MINUTES, tables.PAIRS = ADEON / "corrected" / f"{minutes}.csv", ADEON / f"{pairs}.csv"
    if first and minutes.startswith("first"):
        tables.MINUTES, tables.PAIRS = Path(first) / f"{minutes}.csv", Path(first) / f"{pairs}.csv"
    return tables.load()


def by_day(day, z):
    u, i = np.unique(day, return_inverse=True)
    return u, np.bincount(i).astype(float), np.bincount(i, z)


def taken_out(files):
    level = vertical.without_range(files)
    day, z = vertical.together(level, vertical.standard(level))
    return by_day(day, z[:, 0])


def say(label, w, n):
    s, lo, hi = which.drawn(w, n)
    f = which.factor(w)
    print(f"  {label:34s} {s:+.3f} ({lo:+.3f} to {hi:+.3f}), widened {s - f * (s - lo):+.3f} to {s + f * (hi - s):+.3f}, {f'{w.sum():.0f} pair-minutes, ' if w.max() > 1 else ''}{len(w)} days", flush=True)
    return s


def main(first=None):
    np.seterr(all="ignore")
    table, alike = which.kinds(), {}
    named = lambda d: any(r["kind"] == "other" for r in table.get((d[:3], d[-8:]), []))
    for name, *source in SEASONS:
        files = load(*source, first)
        print(name)
        for rule, out in (("all days", lambda d: False), ("without doubtful days", lambda d: which.kind(d, table) == "doubtful"), ("without days called other", named)):
            kept = [f for f in files if not out(f["day"])]
            print(f" {rule}")
            day, z = vertical.together(kept, vertical.standard(kept))
            say("same minute", *by_day(day, z[:, 0])[1:])
            u, w, n = taken_out(kept)
            s = say("range taken out", w, n)
            if rule == "without doubtful days" and len(kept) < len(files):
                every, w0, _ = taken_out(files)
                gone = w0[[which.kind(d, table) == "doubtful" for d in every]].sum()
                r, rng = [], np.random.default_rng(1)
                for _ in range(500):
                    o = rng.permutation(len(every))
                    leave = set(every[o[:np.searchsorted(np.cumsum(w0[o]), gone) + 1]])
                    _, a, b = taken_out([f for f in files if f["day"] not in leave])
                    r.append(b.sum() / a.sum())
                print(f"    leaves out {gone / w0.sum():.0%} of the weight. As low after random days {np.mean(np.array(r) <= s):.3f}")
            day, z, _ = same_range.strangers(kept)
            u, w, n = by_day(day, z[:, 0] - z[:, 1])
            say("less strangers at the same range", w, n)
            alike.setdefault(rule, []).append(n / w)
    print("all three seasons, less strangers at the same range, every day alike")
    for rule, r in alike.items():
        r = np.concatenate(r)
        say(rule, np.ones(len(r)), r)


if __name__ == "__main__":
    main(*sys.argv[1:2])
