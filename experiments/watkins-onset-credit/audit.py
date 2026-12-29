"""Exploratory audit on derived Watkins 84015 tables. Python 3.10+."""
import csv
import gzip
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
US = 1_000_000
RADIUS = 50_000
SHIFTS = (-20, -10, -5, 5, 10, 20)
PAIRS = ("12", "34")


def rows(path):
    with (gzip.open if path.endswith(".gz") else open)(ROOT / path, "rt", newline="") as stream:
        return list(csv.DictReader(stream))


def micros(s):
    return round(Decimal(s) * US)


def printed(t):
    return f"{t / US:.4f}"


def candidates(pair):
    data = rows(f"watkins-masters/clicks/84015_{pair}.csv.gz")
    clicks = sorted((micros(r["t_s"]), r["source"]) for r in data)
    last, starts = {}, set()
    for t, source in clicks:
        if source not in last or t - last[source] >= 600_000:
            starts.add(t)
        last[source] = t
    return [t for t, _ in clicks], starts


def near(times, t):
    i = bisect_left(times, t - RADIUS)
    return i < len(times) and times[i] <= t + RADIUS


def detectors():
    trusted = {r["table"] for r in rows("watkins-masters/clicks.csv") if r["trusted"] == "yes"}
    assert {"84015_12", "84015_34"} <= trusted
    assert near([RADIUS], 0) and not near([RADIUS + 1], 0)
    clicks, starts = {}, {}
    for pair in PAIRS:
        clicks[pair], starts[pair] = candidates(pair)
    arms = {name: defaultdict(set) for name in ("single", "support", "union", *SHIFTS)}
    for pair, other, sign in (("34", "12", 1), ("12", "34", -1)):
        times = clicks[other]
        for t in starts[pair]:
            if pair == "34":
                arms["single"][t].add(pair)
            arms["union"][t].add(pair)
            hit = near(times, t)
            assert hit == near(times[:bisect_right(times, t + RADIUS)], t)
            if hit:
                arms["support"][t].add(pair)
            for s in SHIFTS:
                if near(times, t + sign * s * US):
                    arms[s][t].add(pair)
    print("prefix checks", sum(map(len, starts.values())), "plus boundary and 1 us late")
    lo = max(ts[0] for ts in clicks.values()) + 20_100_000
    hi = min(ts[-1] for ts in clicks.values()) - 20_100_000
    return clicks, arms, lo, hi


def limit(arms, k, prefix=""):
    order = {t: (sha256(f"{prefix}{t}".encode()).digest(), t) for t in arms["union"]}
    return {name: {t: arm[t] for t in sorted(arm, key=order.get)[:k]} for name, arm in arms.items()}


def timing(panel, arm):
    times = sorted(arm)
    i = n = 0
    for t, _ in panel:
        i = bisect_left(times, t - RADIUS, i)
        if i < len(times) and times[i] <= t + RADIUS:
            n += 1
            i += 1
    return n


def match(edges):
    """Augment one path at a time, never spending a time twice."""
    used = {}

    def add(coda, seen):
        for t in sorted(edges[coda]):
            if t not in seen:
                seen.add(t)
                if t not in used or add(used[t], seen):
                    used[t] = coda
                    return True
        return False

    for coda in edges:
        add(coda, set())
    return set(used.values())


def evaluate(panel, arm, labels, counts):
    times = sorted(arm)
    edges, whole = {}, {}
    losses = Counter()
    for t, coda in panel:
        nearby = times[bisect_left(times, t - RADIUS):bisect_right(times, t + RADIUS)]
        if not nearby:
            losses["no_time"] += 1
            continue
        options = [(u, pair, labels[coda, pair]) for u in nearby for pair in arm[u]
                   if (coda, pair) in labels and abs(micros(labels[coda, pair]["start_s"]) - t) <= RADIUS]
        if not options:
            losses["no_placement"] += 1
            continue
        first = [(u, r) for u, pair, r in options
                 if printed(u) == r["start_s"] and counts[pair][printed(u)] == 1]
        if not first:
            losses["no_first"] += 1
            continue
        kept = [(u, r) for u, r in first if r["start_kept"] == "1"]
        if not kept:
            losses["source"] += 1
            continue
        coherent = [(u, r) for u, r in kept if r["one_delay"] == "1"]
        if not coherent:
            losses["delay"] += 1
            continue
        edges[coda] = {u for u, _ in coherent}
        whole[coda] = {u for u, r in coherent if r["whole"] == "1"}
    hits = match(edges)
    losses["reused"] = len(edges) - len(hits)
    assert sum(losses.values()) + len(hits) == len(panel)
    return hits, len(match(whole)), losses


def main():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, file = line.split()
        if sha256((ROOT / file).read_bytes()).hexdigest() != digest:
            raise ValueError(file)
    clicks, full, lo, hi = detectors()
    hours = (hi - lo) / (3600 * US)
    arms = {n: {t: p for t, p in arm.items() if lo <= t <= hi} for n, arm in full.items()}
    quota = min(map(len, arms.values()))
    assert quota > 0
    primary = limit(arms, quota)
    print("interval us", lo, hi, "hours", round(hours, 6), "K", quota, "alerts/h", round(quota/hours, 2))

    anchors = sorted((micros(r["start_s"]), r["coda"]) for r in rows("w04-order-align-anchors.csv")
                     if r["tape"] == "84015")
    panel = [(t, c) for t, c in anchors if lo <= t <= hi]
    replay = {n: timing(panel, full[n]) for n in ("single", "support", "union")}
    print("anchors", len(anchors), "in panel", len(panel), "parent", replay)
    assert len(panel) == len(set(c for _, c in panel)) == 60 and replay["single"] == replay["support"] == 39
    labels = {}
    for r in rows("watkins-starts/located-corrected.csv"):
        if r["table"] in ("84015_12", "84015_34"):
            key = r["coda"], r["table"][-2:]
            assert key not in labels
            labels[key] = r
    counts = {p: Counter(map(printed, ts)) for p, ts in clicks.items()}

    def compare(sample, methods, verbose=False):
        scores = {}
        for name, arm in methods.items():
            hits, whole, losses = evaluate(sample, arm, labels, counts)
            scores[name] = len(hits)
            if name == "single":
                base = hits
            if verbose:
                print(name, len(arm), timing(sample, arm), len(hits), round(len(hits)/hours, 2), whole,
                      *(losses[k] for k in ("no_time", "no_placement", "no_first", "source", "delay", "reused")))
                print("  gained", sorted(hits - base), "lost", sorted(base - hits))
        gain = scores["support"] - scores["single"]
        passed = gain >= 6 and scores["support"] > max(scores[s] for s in SHIFTS)
        return gain, passed

    print("arm alerts timing credit credit/h whole | no_time no_placement no_first source delay reused")
    for title, methods in (("unthinned", arms), ("equal alerts", primary)):
        print(title)
        gain, passed = compare(panel, methods, True)
        print("net", gain, "per hour", round(gain/hours, 2), "gate", passed)
    for minute in sorted({t // (60 * US) for t, _ in panel}):
        rest = [(t, c) for t, c in panel if t // (60 * US) != minute]
        print("omit minute", minute, len(rest), compare(rest, primary))
    for twin in ("19840098", "19840103"):
        rest = [(t, c) for t, c in panel if c != twin]
        print("omit ID", twin, len(rest), compare(rest, primary))
    trials = [compare(panel, limit(arms, quota, f"{i}:")) for i in range(1, 100)]
    print("99 other keys: gain frequencies", sorted(Counter(g for g, _ in trials).items()),
          "passes", sum(ok for _, ok in trials))


if __name__ == "__main__":
    main()
