"""T-3850. Run both ratio calculations and replay the fixed witnesses."""
from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnostics import annual, repeat_draws, report_bits
from local import local, print_example
from profiles_check import check_profiles
from release import CUTS, preimage, release
from search import Leaf, partition, score
from tails import example_tails, exact_minimum, report_tails
from verify import Direct
from weekly import State, bounds, fixed, positive_cost, weekly


def fmt(x):
    return f"{float(x):+.6f}"


def show(label, states):
    n, d, k, point, lo, hi = fixed(states)
    verdict = n >= 300 and k >= 12 and -4 < point < 4 and -4 < lo <= hi < 4
    print(label, n, d, k, fmt(point), fmt(lo), fmt(hi), "inside" if verdict else "outside")


def frozen(data, which):
    rows = defaultdict(lambda: [0, 0])
    for f, leaves in data:
        row = f.printed if which is None else leaves[which].roster
        n, d = score(row, f.splits)
        rows[f.week][0] += n
        rows[f.week][1] += d
    return [State(n, d, ()) for n, d in rows.values()]


def replay(data, states, verbose=False):
    """Run the actual global scan for every changed file in the witness."""
    masks = list(chain.from_iterable(s.masks for s in states))
    assert len(masks) == len(data)
    totals = defaultdict(lambda: [0, 0])
    changed = []
    for (f, leaves), m in zip(data, masks):
        leaf, = [r for r in leaves if m & ~r.free == r.on]
        if m:
            assert Direct(f).detect(m) == leaf.roster
            changed.append(f.stamp + "=" + str(m))
        n, d = score(leaf.roster, f.splits)
        totals[f.week][0] += n
        totals[f.week][1] += d
    assert list(totals.values()) == [[s.n, s.d] for s in states]
    if verbose:
        print("nonzero masks", *changed)


def counts(data):
    print("files, dates, starts, retained or optional, optional",
          len(data), len({f.stamp[:8] for f, _ in data}),
          sum(len(f.splits) for f, _ in data), sum(len(f.times) for f, _ in data),
          sum(f.full.bit_count() for f, _ in data))
    print("source    N D weeks point lower upper, percentage points")
    for name, pos in (("printed", None), ("none", 0), ("all", -1)):
        show(name, frozen(data, pos))


def panel(name, data):
    print("\n" + name)
    counts(data)
    table = weekly(data)
    print("N limits", sum(min(row).n for row in table.values()),
          sum(max(row).n for row in table.values()))
    print("D limits", sum(min(s.d for s in row) for row in table.values()),
          sum(max(s.d for s in row) for row in table.values()))
    variable = [w for w, row in table.items() if not row[0].n and row[-1].n]
    print("weeks that can enter or leave", variable)
    values = bounds(table)
    profiles, ends = check_profiles(data, values)
    for key, (p, q, choice, _, _) in values.items():
        assert fixed(choice)[3] == p
        print("weeks, direction, point, draw bound", len(key[0]),
              "min" if key[1] < 0 else "max", fmt(p), fmt(q))
    print("weekly N vectors checked", profiles)
    for sign, label in ((-1, "low"), (1, "high")):
        extreme = max((v for k, v in values.items() if k[1] == sign),
                      key=lambda v: sign*v[0])[2]
        replay(data, extreme)
        show(label + " point witness", extreme)
        q, triples = ends[sign]
        lookup = {w: (n, d) for w, n, d in triples}
        choice = [next(s for s in row if (s.n, s.d) == lookup.get(w, (0, 0)))
                  for w, row in table.items()]
        assert fixed(choice)[4 if sign < 0 else 5] == q
        replay(data, choice)
        show(label + " endpoint witness", choice)
    report_tails(table)
    if name == "drop largest printed week":
        return
    solution, maximum = positive_cost(data)
    if solution is None:
        print("positive D impossible, maximum", maximum)
    else:
        # This bound is relative to the no-optional origin in each file.
        # It does not bound the effect of adding a peak to an arbitrary set.
        for f, leaves in data:
            base = score(leaves[0].roster, f.splits)[1]
            assert all(score(q.roster, f.splits)[1] - base <= q.on.bit_count()
                       for q in leaves)
        print("D gain from none never exceeds cost in any file of this panel")
        print("minimum admissions for positive D", solution.cost,
              "best D at lower cost", maximum)
        selected = []
        for (f, leaves), m in zip(data, solution.masks):
            leaf, = [q for q in leaves if m & ~q.free == q.on]
            selected.append((f, [Leaf(m, 0, leaf.roster)]))
        witness = [row[0] for row in weekly(selected).values()]
        assert (sum(s.n for s in witness), sum(s.d for s in witness)) == solution[:2]
        replay(data, witness, verbose=True)
        show("positive D witness", witness)
    if name == "2022":
        tried, choice = annual(table)
        print("2022 annual diagnostic, exhausted lower cost counts", *tried)
        assert choice is not None and len(tried) == sum(s.cost for s in choice)
        replay(data, choice, verbose=True)
        show("first passing annual witness", choice)
        repeat_draws(table, choice)
        example_tails(table, choice)
        checked, exact = exact_minimum(table)
        print("2022 exact-law diagnostic, exhausted cheaper choices", *checked)
        assert exact is not None and len(checked) == sum(s.cost for s in exact)
        replay(data, exact, verbose=True)
        show("exact-law witness on original draws", exact)
        report_tails({k: [s] for k, s in zip(table, exact)})


def main(folder):
    for c, digits in CUTS:
        a, b = preimage(c, digits)
        print("cut, lowest, highest", float(c), float(a), float(b))
    data = [(f, list(partition(f))) for f in release(folder)]
    assert len({f.stamp for f, _ in data}) == len(data)
    tags = Counter()
    for f, _ in data:
        tags[f.week] += len(f.splits) * len(f.printed)
    top = min(k for k in tags if tags[k] == max(tags.values()))
    print("drop week, printed pairs", top, tags[top])
    for name in ("pooled", "2022", "2024"):
        subset = [(f, p) for f, p in data if name == "pooled" or f.stamp.startswith(name)]
        panel(name, subset)
        tally, examples, signed = local(subset)
        print("local", ", ".join(f"{k} {v}" for k, v in tally.items()))
        if name == "pooled":
            print("both signs: UTC split printed, none/all D, (cost, mask, centre, D)")
            for row in signed:
                print(*row)
        if name == "pooled" and examples:
            ex = examples[0]
            f, = [f for f, _ in data if f.stamp == ex[1]]
            print_example(f, ex)
        report_bits(subset)
    panel("drop largest printed week", [(f, p) for f, p in data if f.week != top])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    main(Path(sys.argv[1]))
