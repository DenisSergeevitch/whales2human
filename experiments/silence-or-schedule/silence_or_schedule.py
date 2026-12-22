"""Does a later-diving whale quit early because its companion fell silent, or on a shared schedule?

silence_or_schedule.py D --plan   counts, power in shuffled worlds; the true order of dives is never scored
silence_or_schedule.py D          the same counts, then the score

D holds clall.txt (S429C), Manuscript_mtab_etab.Rd (S148M) and Supplementary_data.Rdata (S160W).
Dives, clocks and doubtful clicks follow experiments/companion-stop/companion_stop.py (T-1229). Rules: plan.md
"""
import hashlib
import sys
import warnings
from itertools import permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

FILES = {"Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
         "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"}
NEAR, FAR = 180, 900        # seconds between the two dive starts: the border of T-1229's lead
WINDOW = 600                # seconds before and after the companion's last click
REUSED = [*cs.DEPTH, *cs.SHARED_CLICKS]
# Recording origins in UTC seconds. 2017 from S148M (Start_UTC - sfromtot), 2019 by fitting each tag's own depth.
NORWAY = {"sw19_241": [{"sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2}],
          "sw17_186": [{"sw17_186a": 1499274231.0, "sw17_186b": 1499296138.0}]}
SETS = {"near pairs (decides)": [*REUSED, "sw19_241"], "reused dates": REUSED, "new near pair": ["sw19_241"],
        "far pair": ["sw17_186"]}


def baseline(folder):
    """For each Norwegian tag the elapsed minutes that the source studies call baseline."""
    import rdata
    warnings.filterwarnings("ignore")
    for name, digest in FILES.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, "a different " + name
    old = rdata.read_rda(folder / "Manuscript_mtab_etab.Rd")["mtab"]
    new = rdata.read_rda(folder / "Supplementary_data.Rdata")
    mask, new = np.asarray(new["fitBool_baseline"], bool), new["mtab"]
    out = {}
    for date in NORWAY.values():
        for tag, origin in date[0].items():
            if tag.startswith("sw17"):
                rows = old[old["Tag_ID"].astype(str) == tag]
                t, ok = rows["Start_UTC"].to_numpy(float), (rows["Session"].astype(str) == "Baseline").to_numpy()
            else:
                k = (new["ind"].astype(str) == tag).to_numpy()
                t, ok = new["datetime"].to_numpy(float)[k], mask[k]
            out[tag] = t - origin, ok
    return out


class Date:
    """One date: every listener's complete dives, and the later starts that belong to a companion's dive."""

    def __init__(self, date, groups, clicks, minutes):
        self.start, self.length, self.link = {}, {}, {}
        whale = {tag: cs.Whale(*clicks[tag]) for g in groups for tag in g}
        good = {tag: w.whole.copy() for tag, w in whale.items()}
        for g in groups:
            for a, b in permutations(g, 2):
                if date in cs.DEPTH:
                    continue
                twice = cs.shared(whale[a].t + g[a], whale[b].t + g[b]) - g[a]
                good[a] &= ~cs.beside(whale[a].end, twice)
        for tag, w in whale.items():
            if tag in minutes:
                t, ok = minutes[tag]
                good[tag] &= [ok[(t > s - 60) & (t < e)].all() and ((t > s - 60) & (t < e)).any()
                              for s, e in zip(w.start, w.end)]
            if date in cs.QUIET:
                good[tag] &= w.start >= cs.QUIET[date] - groups[0][tag]
            self.start[tag], self.length[tag] = w.start[good[tag]], (w.end - w.start)[good[tag]]
            self.link[tag] = []
        for number, g in enumerate(groups):
            for a, b in permutations(g, 2):
                for d, s in enumerate(self.start[a]):
                    low, high = cs.SPAN.get((date, number, a), (0, np.inf))
                    if not low <= s <= high - self.length[a][d]:
                        continue
                    low, high = cs.SPAN.get((date, number, b), (0, np.inf))
                    for p, e in zip(self.start[b], self.length[b]):
                        lag = s + g[a] - p - g[b]
                        if low <= p <= high - e and abs(lag) < FAR:
                            self.link[a].append((d, lag, e - lag))  # dive, lag, listener's age at the companion's stop
        self.tags = [t for t in self.start if len(self.start[t]) > 1]

    def tally(self, lengths=None, window=WINDOW, near=NEAR, far=FAR):
        """Observed and expected ends in the window before and after the companion's stop, for later starters.

        At each age at which a dive of the whale ends, every dive still going is equally likely to be the one."""
        out = np.zeros(4)
        for tag in self.tags:
            length = (lengths or self.length)[tag]
            link = [(d, age) for d, lag, age in self.link[tag] if near <= lag < far]
            if not link:
                continue
            dive, age = np.array(link).T
            dive = dive.astype(int)
            at = length[:, None]                                   # ages at which a dive ended
            before = (at >= age - window) & (at < age)
            after = (at >= age) & (at < age + window)
            risk = length[dive] >= at
            size = (length >= at).sum(1)[:, None]
            own = np.arange(len(length))[:, None] == dive
            out += [(before & own).sum(), (after & own).sum(),
                    np.where(before & risk, 1 / size, 0).sum(), np.where(after & risk, 1 / size, 0).sum()]
        return out

    def dealt(self, rng, turn=False):
        """Each whale's own lengths in another order on its true dive starts. turn: only rotated, keeping the drift of a day."""
        return {t: np.roll(x, rng.integers(len(x))) if turn else rng.permutation(x) for t, x in self.length.items()}


def excess(t):
    """Extra ends before the stop, after it, both together, and after minus before."""
    b, a = t[..., 0] - t[..., 2], t[..., 1] - t[..., 3]
    return np.stack([b, a, b + a, a - b], -1)


def test(dates, rng, n=9999, turn=False, **how):
    """Tally, and one-sided p of more ends before, after, in both, and after minus before, by shuffling own dives."""
    true = sum(d.tally(**how) for d in dates)
    null = np.array([sum(d.tally(d.dealt(rng, turn), **how) for d in dates) for _ in range(n)])
    return true, (1 + (excess(null) >= excess(true) - 1e-9).sum(0)) / (1 + n)


def verdict(p):
    before, after, both, contrast = p
    if both > .05:
        return "no early quitting"
    if before <= .05:
        return "schedule"
    return "silence" if after <= .05 and contrast <= .05 else "unclear"


def planted(date, kind, share, rng):
    """Shuffled dives in which later starters react to the silence, or aim at the companion's stop."""
    out = date.dealt(rng)
    for tag in date.tags:
        for d, lag, age in date.link[tag]:
            if NEAR <= lag < FAR and rng.random() < share:
                aim = age + (rng.uniform(0, 600) if kind == "silence" else rng.normal(0, 300))
                if out[tag][d] > aim > 300 and (kind == "schedule" or out[tag][d] > age):
                    out[tag][d] = aim
    return out


def load(folder):
    clicks = cs.read(folder / "clall.txt")
    minutes = baseline(folder)
    groups = cs.DEPTH | cs.SHARED_CLICKS | NORWAY
    return {d: Date(d, groups[d], clicks, minutes) for days in SETS.values() for d in days}


def plan(dates):
    rng = np.random.default_rng(1)
    for window in (300, 600, 900):
        print(f"window {window // 60} min, verdicts in 400 shuffled worlds")
        for name in ("near pairs (decides)", "new near pair"):
            days = [dates[d] for d in SETS[name]]
            # Planted worlds are compared with the shuffles of the real dives, not with their own: quicker, slightly off.
            null = np.array([excess(sum(d.tally(d.dealt(rng), window=window) for d in days)) for _ in range(999)])
            for kind, share in (("nothing", 0), ("silence", .4), ("silence", .7), ("schedule", .4), ("schedule", .7)):
                got, mean = {}, []
                for _ in range(400):
                    x = excess(sum(d.tally(planted(d, kind, share, rng), window=window) for d in days))
                    v = verdict((1 + (null >= x - 1e-9).sum(0)) / 1000)
                    got[v] = got.get(v, 0) + 1
                    mean.append(x)
                before, after = np.mean(mean, 0)[:2]
                print(f"  {name:21s} {kind:8s} {share:.1f}  extra before {before:+5.1f} after {after:+5.1f}  ",
                      {k: f"{v / 4:.0f}%" for k, v in sorted(got.items())})


def tell(name, days, rng, n=9999, **how):
    (b, a, eb, ea), p = test(days, rng, n, **how)
    print(f"  {name:34s} before {b:3.0f} vs {eb:5.2f} (p {p[0]:.3f})  after {a:3.0f} vs {ea:5.2f} (p {p[1]:.3f})  "
          f"both p {p[2]:.3f}  after-before p {p[3]:.3f}  -> {verdict(p)}")


def score(dates):
    rng = np.random.default_rng(2)
    near = SETS["near pairs (decides)"]
    print("dives that ended in the 10 min before / after the companion's last click, against the whale's own other dives")
    for name, days in SETS.items():
        tell(name, [dates[d] for d in days], rng)
    print("each near date, and without it")
    for d in near:
        tell(d, [dates[d]], rng, 1999)
    for d in near:
        tell("without " + d, [dates[k] for k in near if k != d], rng, 1999)
    print("near pairs, other choices")
    days = [dates[d] for d in near]
    for window in (300, 900, 1200):
        tell(f"window {window // 60} min", days, rng, 1999, window=window)
    tell("own dives rotated, not shuffled", days, rng, 1999, turn=True)
    tell("begun under 3 min after", days, rng, 1999, near=0, far=NEAR)
    tell("begun 3-15 min BEFORE companion", days, rng, 1999, near=-FAR + 1, far=-NEAR + 1)
    print("each later start: date, listener, min after companion began, own dive, companion's stop at, own other dives")
    for d in [*near, "sw17_186"]:
        x = dates[d]
        for t in x.tags:
            for k, lag, age in x.link[t]:
                if NEAR <= lag < FAR:
                    others = np.sort(np.delete(x.length[t], k)) / 60
                    print(f"  {d} {t} {lag / 60:5.1f} {x.length[t][k] / 60:6.1f} {age / 60:6.1f}  ",
                          " ".join(f"{v:.0f}" for v in others))


def main():
    folder = Path(sys.argv[1])
    dates = load(folder)
    print("date, complete dives by whale, dives begun 3-15 min after / before a companion's, under 3 min apart")
    for d, x in dates.items():
        lag = np.array([k[1] for t in x.tags for k in x.link[t]])
        print(f"  {d}", {t: len(x.start[t]) for t in x.start}, (lag >= NEAR).sum(), (lag <= -NEAR).sum(),
              (abs(lag) < NEAR).sum() // 2)
    if sys.argv[2:] == ["--plan"]:
        plan(dates)
    else:
        score(dates)


if __name__ == "__main__":
    main()
