"""Independent witness using integer counts per H,A stratum. No inputs."""
from collections import Counter


def observed(shared, rate, mode):
    # Each H,A cell has 10,000 units. U matches A four times out of five.
    table = Counter()
    mistakes = 0
    for h in (0, 1):
        for a in (0, 1):
            for u in (0, 1):
                n = 8000 if a == u else 2000
                tenths = ((1, 6), (3, 8))[h][u] if shared else ((2, 5), (4, 7))[h][a]
                starts = n*tenths//10
                if mode == "dependent":
                    # Of the entire stratum move 8% or 9% from the
                    # designated outcome, 0% or 1% from the opposite.
                    large = n*(rate+8)//200
                    small = n*(rate-8)//200
                    from_one = large if shared == bool(u) else small
                elif mode == "independent":
                    from_one = starts*rate//100
                else:
                    assert mode == "copy"
                    from_one = starts if a != u else 0
                wrong = n*rate//100 if mode != "copy" else n*int(a != u)
                for y, count, flips in ((1, starts, from_one), (0, n-starts, wrong-from_one)):
                    assert 0 <= flips <= count
                    table[h, a, y, u] += count-flips
                    table[h, a, y, 1-u] += flips
                    mistakes += flips
    assert len(table) == 16 and sum(table.values()) == 40000
    assert mistakes == 400*rate
    return table


for mode, rate in [("dependent", 8), ("dependent", 10), ("independent", 8),
                   ("independent", 10), ("copy", 20)]:
    left, right = (observed(s, rate, mode) for s in (True, False))
    gaps = {abs(left[k]-right[k]) for k in left}
    expected = 8*(100-2*rate) if mode == "independent" else 0
    assert gaps == {expected}
    print(mode, rate, "percent, absolute gap per visible cell", expected, "of 40000")
