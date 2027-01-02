"""Read the derived table only. All thresholds come from plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def counts(q, gain, metric="triples"):
    return tuple(int(q[f"{metric}_{side}_{gain}"]) for side in ("pre", "post"))


def decision(q, gain):
    a, b = counts(q, gain)
    n = int(q["slots"])
    if n < 3 or 2*a < 3*n:
        return None
    return 3*b <= a


def split(group, gain):
    c = Counter(decision(q, gain) for q in group)
    return f"{c[True]} loss / {len(group)-c[None]} evaluable, {c[None]} abstain"


def episodes(pairs, gain):
    by_file = defaultdict(list)
    for (name, pair), group in sorted(pairs.items()):
        results = [decision(q, gain) for q in group]
        by_file[name].append(None if None in results else all(results))
    fractions = {}
    for name, results in sorted(by_file.items()):
        valid = [r for r in results if r is not None]
        if valid:
            fractions[name] = mean(valid)
        loss = f"{sum(valid)}/{len(valid)}" if valid else "NA"
        print(f"  {name}: {loss} co-loss, {len(results)-len(valid)} abstain")
    dates = sorted({f[:9] for f in by_file})
    n = len({f[:9] for f in fractions})
    print(f"  {n}/{len(dates)} dates evaluable. " +
          ("Calibration limit." if n < 4 else "Enough dates for comparison."))
    for omit in ["none", *dates]:
        votes = [v for f, v in fractions.items() if f[:9] != omit]
        print(f"  omit {omit}: {mean(votes) if votes else 'NA'} ({len(votes)} files)")


def main(path):
    data = read(path)
    own = {(q["file"], q["whale"]): q for q in data if q["window"] == "own"}
    ends = read(HERE.parent / "ends-sound.csv")
    moments = read(HERE.parent / "review-moments.csv")
    singles = [own[r["file"], r["whale_1"]] for r in moments if r["kind"] == "single"]
    pairs = defaultdict(list)
    for q in data:
        if q["window"] != "own":
            pairs[q["file"], q["window"]].append(q)
        n = int(q["slots"])
        for g in (0, -3, 3):
            for side in (0, 1):
                t, h, b, c = [counts(q, g, m)[side] for m in ("triples", "hits", "background", "complete")]
                assert 0 <= t <= c <= 3*n and 3*c <= h <= 6*n+c and 0 <= b <= 9*n-h
    assert len(own) == len(ends) == 234 and len(data) == 254 and len(singles) == 30
    assert set(own) == {(q["file"], q["whale"]) for q in ends}
    assert set(pairs) == {(r["file"], r["whale_1"] + "/" + r["whale_2"]) for r in moments
                          if r["kind"] == "joint" and abs(float(r["end_1"]) - float(r["end_2"])) >= .06}
    assert len(pairs) == 10 and all(sorted(q["whale"] for q in group) == sorted(k.split("/"))
                                    for (_, k), group in pairs.items())
    print("Own windows (donor, usable slots):", sorted(Counter((q["donor"], q["slots"]) for q in own.values()).items()))
    print("Clipped slots:", sum(int(q["clipped"]) for q in own.values()))
    for q in own.values():
        if q["mismatch"]:
            print("Abstain, expected>replayed:", q["file"], q["whale"], q["mismatch"])
    joint = [q for group in pairs.values() for q in group]
    print("Pair sides by file at recorded level: hits, complete, steady (pre/post)")
    for name in sorted({q["file"] for q in joint}):
        group = [q for q in joint if q["file"] == name]
        print(name, *(tuple(map(sum, zip(*(counts(q, 0, m) for q in group))))
                      for m in ("hits", "complete", "triples")))
    for g in (0, -3, 3):
        print(f"\n{g:+d} dB")
        for state in ("drop", "other", "unclear"):
            print(state, split([q for q in own.values() if q["observed"] == state], g))
        print("all", split(own.values(), g))
        print("single", split(singles, g))
        print("pair sides (repeats included)", split(joint, g))
        print("pre/post counts, diagnostic only (overlapping rows, no inference)")
        for label, group in (("own", own.values()), ("single", singles), ("pair sides", joint)):
            usable = [q for q in group if int(q["slots"]) >= 3]
            print(label, "triples offered per side", sum(3*int(q["slots"]) for q in usable))
            for metric in ("hits", "background", "complete", "triples"):
                a, b = zip(*(counts(q, g, metric) for q in usable))
                print(f"  {metric}: totals {sum(a)}/{sum(b)}, medians {median(a):g}/{median(b):g}")
        episodes(pairs, g)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "counts.csv")
