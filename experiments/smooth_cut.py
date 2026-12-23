"""Which cut of a circular suffix best preserves successive gap sizes?"""
import argparse
import importlib.util
from collections import defaultdict, Counter
from fractions import Fraction
from pathlib import Path
from statistics import mean


def load_w01():
    spec = importlib.util.spec_from_file_location("w01", Path(__file__).with_name("closing.py"))
    w01 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w01)
    return w01


def select(previous, ring):
    # At cut i the edge a -> b vanishes, previous -> b is added.
    # The total variation of the full ring is common to every cut.
    cost, first, last, drop, hits = [], [], [], [], []
    for i, b in enumerate(ring):
        a = ring[i-1]
        first.append(abs(previous-b))
        cost.append(first[-1] - abs(a-b))
        last.append(a)
        drop.append(a-b)
        # All long gaps must land in the final three slots.
        hits.append(int(all(g < 1_000_000 or (j-i) % len(ring) >= len(ring)-3
                            for j, g in enumerate(ring))))

    def pick(values, best):
        chosen = [k for k, x in enumerate(values) if x == best]
        return (Fraction(sum(hits[k] for k in chosen), len(chosen)),
                Fraction(0 in chosen, len(chosen)))
    return (Fraction(hits[0]), Fraction(sum(hits), len(hits)),
            *pick(cost, min(cost)), *pick(first, min(first)), *pick(cost, max(cost)),
            *pick(last, max(last)), *pick(drop, max(drop)))


def summary(label, rows):
    values = list(map(mean, zip(*rows)))
    a, u, s = values[:3]
    print(label, len(rows), *("%.7f" % v for v in values),
          "recovered", float((s-u)/(a-u)) if a > u else "undefined")
    return values


def report(w01, path, details):
    counts, groups, no_trigger = Counter(), defaultdict(list), []
    for day, gaps, _ in w01.calls("dominica", path):
        counts["eligible"] += 1
        prev, *ring = [round(x*10**7) for x in gaps[7:]]
        longs = sum(x >= 1_000_000 for x in ring)
        if prev >= 1_000_000:
            counts["at nine"] += 1
        elif not longs:
            counts["no trigger"] += 1
            if len(ring) > 3:
                no_trigger.append(select(prev, ring)[3])
        elif len(ring) <= 3 or longs > 3:
            counts["forced"] += 1
        else:
            counts["scored"] += 1
            v = select(prev, ring)
            groups[day].append(v)
            if details or v[0] != v[2] or not v[0]:
                print("case", day, "clicks", 9+len(ring), "observed/smooth", v[0], v[2])
    print(dict(counts), "dates", len(groups))
    if len(groups) < 4:
        return
    print("day n obs uniform smooth exact join exact rough exact largest exact drop exact")
    days = [summary(d, x) for d, x in sorted(groups.items())]
    summary("pooled", [row for group in groups.values() for row in group])
    summary("equal dates", days)
    for i, d in enumerate(sorted(groups)):
        summary("without "+d, days[:i]+days[i+1:])
    print("exploratory no-trigger exact cut", sum(no_trigger), "of", len(no_trigger))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    # Synthetic non-forced miss with an alternative smooth cut that succeeds.
    example = select(520000, [1100000, 500000, 520000, 540000])
    assert example[0] == 0 and example[2] == 1 and example[3] == 0
    w01 = load_w01()
    report(w01, args.dialogues, args.details)
    # Replace the mapping to restrict the extension to the six spent dates.
    w01.DATES = {f"sw{number}{tag}": day for number, tags, day in [
        ("091", "ab", "2015-04-01"), ("097", "a", "2015-04-07"),
        ("100", "ab", "2015-04-10"), ("115", "b", "2016-04-24"),
        ("133", "ab", "2016-05-12"), ("134", "a", "2016-05-13")]
                 for tag in tags}
    report(w01, args.dialogues, args.details)


if __name__ == "__main__":
    main()
