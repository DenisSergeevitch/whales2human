"""Leave one Chile playback group out. Use exact arithmetic for permutation ties."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean

raw = (Path(__file__).resolve().parents[1] / "playback-restarts/output.txt").read_bytes()
if sha256(raw).hexdigest() != "79261552f98edb72c7cc05e043bc8ddcdd4e189075d69300eb8a06ad7275d690":
    raise ValueError("Expected the T-3914 aggregate pinned in plan.md")


def table(name):
    block = raw.decode().split("\n" + name + " group date match mismatch difference\n")[1]
    for line in block.splitlines()[:5]:
        group, date, yes, no, *_ = line.split()
        for match, cell in enumerate((no, yes)):
            yield (int(group), date, match), tuple(map(int, cell.split("/")))


# Expand anonymous binary outcomes, without implying any order within cells.
events = []
strata = defaultdict(list)
both = dict(table("both quiet"))
before = dict(table("before"))
for (g, d, m), (y, n) in table("quiet"):
    a, b = both[g, d, m]
    assert before[g, d, m] == (n-b, n)
    for h, hits, size in [(0, a, b), (1, y-a, n-b)]:
        assert 0 <= hits <= size
        for i in range(size):
            strata[g, d, h].append(len(events))
            events.append((g, d, h, m, int(i < hits)))


def features(row):
    group, _, h, match, _ = row
    short = (group <= 2) == match
    return (None, match, h, (h, match), (h, short))


def score(rows, detail=False):
    losses = []
    for group in sorted({r[0] for r in rows}):
        train = [r for r in rows if r[0] != group]
        test = Counter(r for r in rows if r[0] == group)
        errors = [0] * 6
        for row, count in sorted(test.items()):
            _, date, h, m, outcome = row
            probabilities, support = [], []
            for j, key in enumerate(features(row)):
                ys = [r[-1] for r in train if features(r)[j] == key]
                probabilities.append(Fraction(sum(ys)+1, len(ys)+2))
                support.append(len(ys))
            probabilities.append(probabilities[3] if support[3] else probabilities[2])
            loss = [(p-outcome)**2 for p in probabilities]
            errors = [e + count*l for e, l in zip(errors, loss)]
            if detail:
                print(group, date, h, m, outcome, count, *support,
                      fmt(probabilities), fmt(loss))
        losses.append([e/sum(test.values()) for e in errors])
        if detail:
            print("group", group, fmt(losses[-1]), "gain", fmt([gain(losses[-1])]))
    return list(map(mean, zip(*losses)))


def fmt(values):
    return " ".join(f"{float(x):.6f}" for x in values)


def gain(loss):
    return loss[2] - loss[3]


print("models: constant match history history*match history*stimulus backoff")
print("group date H match Y count | training sizes (first five) | probabilities | squared errors")
observed = score(events, True)
print("all", fmt(observed), "gain", fmt([gain(observed)]))
for omit in range(1, 5):
    result = score([r for r in events if r[0] != omit])
    print("omit", omit, fmt(result), "gain", fmt([gain(result)]))

# Each subset of matched indices counts once, even for identical outcomes.
choices = [list(combinations(ids, sum(events[i][3] for i in ids))) for ids in strata.values()]
null = Counter()
for assignment in product(*choices):
    matched = set().union(*assignment)
    shuffled = [(g, d, h, int(i in matched), y)
                for i, (g, d, h, _, y) in enumerate(events)]
    null[gain(score(shuffled))] += 1
for value in sorted(null):
    print("gain", fmt([value]), "placements", null[value])
total = sum(null.values())
print("tail", Fraction(sum(n for v, n in null.items() if v >= gain(observed)), total),
      "minimum", Fraction(null[max(null)], total))
