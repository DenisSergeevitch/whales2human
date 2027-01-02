"""Compare both algorithms with every eight-minute binary history."""
from collections import defaultdict
from itertools import product

from constraints import count
from constraints_check import verify


def measure(window):
    lag = [5-j for j, bit in enumerate(window) if bit]
    cue = sum(window[j] and window[j+1] for j in range(5))
    return len(lag), min(lag), sum(lag), cue


def check(mode):
    age = mode in ('age', 'both')
    lag = mode in ('lag', 'both')
    grouped = defaultdict(list)
    for bits in product((0, 1), repeat=8):
        windows = [bits[i:i+6] for i in range(3)]
        if not all(2 <= sum(w) <= 4 for w in windows):
            continue
        obs = [measure(w) for w in windows]
        key = tuple((k, a if age else None, l if lag else None) for k, a, l, _ in obs)
        grouped[key].append(obs)
    checked = 0
    for histories in grouped.values():
        for actual in histories:
            differences = [[x[-1] != y[-1] for x, y in zip(actual, other)]
                           for other in histories]
            expected = sum(map(any, zip(*differences))), max(map(sum, differences))
            stream = {j+5: [(j, obs)] for j, obs in enumerate(actual)}
            events = [(j+5, dict(k=k, age=a, cue=c, x=[l/k, 0, 0, 0, 0]))
                      for j, (k, a, l, c) in enumerate(actual)]
            assert expected == verify(stream, mode) == count({'sender': events}, age, lag)
            checked += 1
    print(mode, checked, 'PASS')


if __name__ == '__main__':
    for mode in ('count', 'age', 'lag', 'both'):
        check(mode)
