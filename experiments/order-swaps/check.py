"""Independent check by bit sets and literal swaps. Python 3.10+."""
from collections import Counter, defaultdict

EXAMPLES = ("M...X...X....XXX", "M......XX...XXX.")


def cells(mask, n):
    return [i for i in range(n*n) if mask & (1 << i)]


def allowed(ix, n):
    return (len({i//n for i in ix}) == len(ix),
            len({i % n for i in ix}) == len(ix))


def recount(n):
    # For each completed table, discordant pairs all start as (1,0).
    # Count how many of them each possible error pattern reverses.
    errors = [m for m in range(1 << (n*n)) if m.bit_count() <= n
              and all(allowed(cells(m, n), n))]
    classes = defaultdict(set)
    changed = 0
    for layout in range(0, 1 << (n*n), 2):
        ix = cells(layout, n)
        key = tuple(sum(i//n == k for i in ix) for k in range(n)) + tuple(
            sum(i % n == k for i in ix) for k in range(n))
        low = []
        for value in (0, 1):
            discordant = layout | (1-value)
            most = max((discordant & m).bit_count() for m in errors)
            low.append(discordant.bit_count()-2*most)
        pair = tuple(20*v > n*n for v in low)
        assert all((v > 0) == ok for v, ok in zip(low, pair))
        changed += pair[0] != pair[1]
        classes[key].add(pair)
    patterns = Counter()
    for pairs in classes.values():
        if len({all(pair) for pair in pairs}) == 2:
            patterns[tuple(len(set(col)) == 2 for col in zip(*pairs))] += 1
    print("n", n, "swap sets", len(errors), "classes", len(classes),
          "mixed", sum(patterns.values()), "changed layouts", changed, dict(patterns))
    return len(classes), sum(patterns.values())


def literal(word):
    # A dot has two zeros and its swap can always be omitted.
    active = [i for i, symbol in enumerate(word) if symbol != "."]
    results = defaultdict(set)
    for mask in range(1 << len(active)):
        chosen = {v for j, v in enumerate(active) if mask & (1 << j)}
        row, col = allowed(chosen, 4)
        for missing in (0, 1):
            score = 0
            for i in active:
                left, right = 1, missing if i == 0 else 0
                if i in chosen:
                    left, right = right, left
                score += left-right
            for name, ok in [("none", not chosen), ("rows", row), ("columns", col),
                             ("both", row and col), ("unlimited", True)]:
                if ok:
                    results[name, missing].add(score)
    print(word, "numerators over 16")
    for name in ("none", "rows", "columns", "both", "unlimited"):
        a, b = results[name, 0], results[name, 1]
        print(name, "missing 0, 1, free", [(min(v), max(v)) for v in (a, b, a | b)])
    return min(results["both", 0] | results["both", 1])


if __name__ == "__main__":
    counts = [recount(n) for n in (2, 3, 4)]
    assert counts == [(8, 0), (194, 0), (10444, 471)]
    lows = [literal(w) for w in EXAMPLES]
    assert lows == [1, -1]
