"""Audit the schedules in T-1328. Run with the external input directory."""
import hashlib
import math
import sys
import warnings
from collections import defaultdict
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path

import numpy as np
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "silence-or-schedule"))
import silence_or_schedule as sos

cs = sos.cs
GROUPS = cs.DEPTH | cs.SHARED_CLICKS | {"sw19_241": sos.NORWAY["sw19_241"]}
N = 199_999


def inputs(folder):
    """T-1799 input subset. The far pair and the pressure checks are outside this audit."""
    name = "Supplementary_data.Rdata"
    for file, sha in [(name, sos.FILES[name]), ("clall.txt", cs.SHA256)]:
        with (folder / file).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(f"Different input {file}")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        data = rdata.read_rda(folder / name)
    table = data["mtab"]
    minutes = {}
    for tag, origin in GROUPS["sw19_241"][0].items():
        mask = (table["ind"].astype(str) == tag).to_numpy()
        minutes[tag] = (table["datetime"].to_numpy(float)[mask] - origin,
                        np.asarray(data["fitBool_baseline"], bool)[mask])
    tags = {tag for groups in GROUPS.values() for g in groups for tag in g}
    raw = defaultdict(dict)
    with (folder / "clall.txt").open() as stream:
        next(stream)
        for line in stream:
            _, t, quoted, z = line.split()
            tag = quoted.strip('"')
            if tag in tags:
                raw[tag].setdefault(float(t), float(z) if z != "NA" else np.nan)
    return {tag: np.array(sorted(row.items())).T for tag, row in raw.items()}, minutes


@dataclass(frozen=True)
class Run:
    tag: str
    number: int
    start: float
    length: float
    capacity: float
    suspect: bool

    def label(self):
        return self.tag[-1] + str(self.number) + ("*" if self.suspect else "")


def inventory(day, clicks, minutes):
    groups = GROUPS[day]
    original = sos.Date(day, groups, clicks, minutes)
    whales = {tag: cs.Whale(*clicks[tag]) for tag in original.start}
    kept = {}
    for tag, w in sorted(whales.items()):
        shared = np.concatenate([
            cs.shared(w.t + g[tag], whales[other].t + g[other]) - g[tag]
            for g in groups if tag in g for other in g if other != tag
        ])
        kept[tag] = []
        for i, (s, x) in enumerate(zip(original.start[tag], original.length[tag]), 1):
            # The *next* start, even if that run itself failed a screen.
            capacity = w.start[w.start.searchsorted(s) + 1] - s - 480 + 1e-6
            assert x <= capacity
            kept[tag].append(Run(tag, i, s, x, capacity, bool(cs.beside(s, shared))))
        print(tag, len(w.t), len(w.start), w.whole.sum(), len(kept[tag]),
              sum(r.suspect for r in kept[tag]))
    return kept, original.tally()


def links(day, runs, move="", delta=0):
    for i, g in enumerate(GROUPS[day]):
        in_span = {}
        for tag in g:
            low, high = cs.SPAN.get((day, i, tag), (0, np.inf))
            in_span[tag] = [r for r in runs[tag] if low <= r.start <= high - r.length]
        for a, b in permutations(g, 2):
            if len(runs[b]) < 2:
                continue
            for first in in_span[a]:
                for second in in_span[b]:
                    lag = second.start + g[b] - first.start - g[a]
                    lag += delta * ((move == b) - (move == a))
                    if 180 <= lag < 900:
                        yield first, second, lag


def schedules(pool, rng, enforce):
    """Draw a uniform matching by filling the tightest slots first."""
    length = np.array([r.length for r in pool])
    unused = np.ones((N, len(pool)), dtype=bool)
    indices = {}
    count = 1
    for i, slot in enumerate(sorted(pool, key=lambda r: r.capacity) if enforce else pool):
        fits = length <= (slot.capacity if enforce else np.inf)
        choices = int(fits.sum()) - i  # nested sets of allowed lengths
        assert choices > 0
        count *= choices
        pick = rng.integers(1, choices + 1, size=N)
        rank = np.cumsum(unused & fits, axis=1, dtype=np.int32)
        j = (rank >= pick[:, None]).argmax(axis=1)
        assert np.all(unused[np.arange(N), j] & fits[j])
        indices[slot] = j
        unused[np.arange(N), j] = False
    return indices, count / math.factorial(len(pool))


def grid(first, second, lag, runs):
    """Precompute observed and reference counts for every A and B duration pair."""
    a = np.array([r.length for r in runs[first.tag]])
    b = np.array([r.length for r in runs[second.tag]])
    delta = b[None, :] - (a[:, None] - lag)
    # Row i, column j: the share of end i charged when assigned duration j.
    risk = b[:, None] <= b[None, :]
    weights = risk / risk.sum(axis=1, keepdims=True)
    before = (-600 <= delta) & (delta < 0)
    after = (0 <= delta) & (delta < 600)
    return np.stack([before, after, before @ weights, after @ weights], axis=-1)


def period(a, b, lag):
    delta = b.length - (a.length - lag)
    if -600 <= delta < 0:
        return "before"
    if 0 <= delta <= 480.2:
        return "early"
    return "late" if 480.2 < delta < 600 else "outside"


def counts(pairs):
    labels = [period(*pair) for pair in pairs]
    late = labels.count("late")
    return np.array([len(labels), labels.count("before"), labels.count("early") + late, late])


def clock_check(day, runs, pairs):
    baseline = {(a, b): period(a, b, lag) for a, b, lag in pairs}
    span = 60 if day == "sw02_254" else 3
    for tag in runs:
        for delta in (-span, span):
            shifted = list(links(day, runs, tag, delta))
            changed = len(baseline.keys() ^ {(a, b) for a, b, _ in shifted})
            diff = counts(shifted) - counts(pairs)
            if changed or diff.any():
                print("clock", tag, delta, "links changed", changed,
                      "change in n/before/after/late", *diff)
            for a, b, lag in shifted:
                if (a, b) in baseline and period(a, b, lag) != baseline[a, b]:
                    print("  shifted", a.label(), b.label(), baseline[a, b], "to", period(a, b, lag))


def simulate(data, screened):
    unrestricted = np.random.default_rng(1328)
    feasible = np.random.default_rng(2896)
    results = {}
    total = np.zeros(4, int)
    unique = set()
    for day, (kept, target) in data.items():
        runs = {t: [r for r in pool if not (screened and r.suspect)]
                for t, pool in kept.items()}
        pairs = list(links(day, runs))
        total += counts(pairs)
        unique.update(b for _, b, _ in pairs)
        clock_check(day, runs, pairs)
        actual = np.zeros(4)
        draws = np.zeros((3, N, 4))
        share = 1.
        free, fit = {}, {}
        for tag, pool in runs.items():
            free.update(schedules(pool, unrestricted, False)[0])
            indices, fraction = schedules(pool, feasible, True)
            fit.update(indices)
            if any(b.tag == tag for _, b, _ in pairs):
                share *= fraction
                print("B", tag, "runs", len(pool), "fraction fitting", f"{fraction:.8g}")
        for a, b, lag in pairs:
            scores = grid(a, b, lag, runs)
            i, j = runs[a.tag].index(a), runs[b.tag].index(b)
            actual += scores[i, j]
            draws[0] += scores[i, free[b]]
            draws[1] += scores[i, fit[b]]
            draws[2] += scores[fit[a], fit[b]]
            print(day, a.label(), b.label(), period(a, b, lag))
        if not screened:
            np.testing.assert_allclose(actual, target, atol=1e-10, rtol=0)
        results[day] = (actual, draws, share)
    print("links/before/after/late", *total, "distinct B", len(unique))
    if not screened:
        assert tuple(total) == (24, 3, 13, 1) and len(unique) == 23
    return results


def wilson(k):
    p, z = k / N, 1.96
    mid = p + z*z/(2*N)
    half = z * math.sqrt(p*(1-p)/N + z*z/(4*N*N))
    return ((mid-half)/(1+z*z/N), (mid+half)/(1+z*z/N))


def report(name, selected, full):
    observed = sum(obs for obs, _, _ in selected)
    draws = sum(null for _, null, _ in selected)
    share = math.prod(part for _, _, part in selected)
    print(name, "observed/reference", " ".join(f"{v:.4f}" for v in observed),
          "fit share", f"{share:.8g}")
    for rule, null in zip(("free", "fit B", "fit both"), draws):
        scores = sos.excess(null)
        exceed = (scores >= sos.excess(observed) - 1e-9).sum(axis=0)
        p = (exceed + 1) / (N + 1)
        print(f"  {rule:8s}", " ".join(f"{x:.6f}" for x in p), sos.verdict(p),
              "mean counts", *(f"{v:.4f}" for v in null[:, :2].mean(axis=0)))
        if full:
            print("   shuffled contrast mean and SD", f"{scores[:, 3].mean():.4f}",
                  f"{scores[:, 3].std():.4f}")
            print("   exceedances", *exceed, "Wilson",
                  " ".join("[%.5f,%.5f]" % wilson(k) for k in exceed))


def main(folder):
    clicks, minutes = inputs(folder)
    print("tag usual runs whole retained suspect-start")
    data = {day: inventory(day, clicks, minutes) for day in sorted(GROUPS)}
    for screened in (False, True):
        print("\nDrop suspect starts:", screened, "(* marks a suspect start)")
        print("Only clock shifts that change links or counts are printed.")
        results = simulate(data, screened)
        print("Draws", N, "observed/reference order: before after ref-before ref-after")
        print("p order: before after pooled after-minus-before. Mean counts: before after")
        report("nine", list(results.values()), True)
        for day in results:
            report(day, [results[day]], False)
            report("omit " + day, [v for k, v in results.items() if k != day],
                   day == "sw19_241")
        report("omit 090+091", [v for k, v in results.items()
                               if k not in ("sw15_090", "sw15_091")], False)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
