"""Small aggregate-only arithmetic check, using only the Python standard library.

Inputs are transcribed in the study and in SOURCES.md (S4992M). This checks
denominators and arithmetic. Use run.py to reproduce decisions from samples.
"""
from fractions import Fraction


def main():
    # n per truth class, initial joint misses, after, weak hits added,
    # strong hits added, old alarms on background, final alarms, extras.
    add = [('N', 5000, 2117, 1530, 51, 536, 2640, 2644, 4),
           ('V', 5000, 960, 803, 12, 145, 3975, 3978, 3)]
    joint = gain = weak = extra = 0
    for name, n, before, after, w, s, fp, new_fp, added in add:
        assert before-after == w+s and new_fp-fp == added
        assert 0 <= after <= before <= n and 0 <= fp <= new_fp <= n
        joint += before
        gain += before-after
        weak += w
        extra += added
        # Conditional illustration only: 1% prevalence with these class rates.
        precision = (n-after)/(n-after+99*new_fp)
        print(f'{name} regained {w+s}/{before}, weak {w}, false {fp} -> {new_fp}/{n}, '
              f'all-alert precision at 1% prevalence {precision:.2%}')
    assert (joint, gain, weak, extra) == (3077, 744, 63, 7)
    print(f'Combined counts: {gain}/{joint} regained, {weak} weak, {extra} extra false')

    # Two pre-existing W02 duration bands, original then later dates.
    for fast, slow in [((19, 1), (2, 23)), ((9, 0), (4, 5))]:
        a, b = sum(slow), sum(slow+fast)
        print(f'W02 openings at least 500 ms: {a}/{b} ({a/b:.2%})')
    # T-4710, two witnesses versus the second single slot.
    # This scores timing histories, not signal detection.
    a, b, wins, losses, total = 309, 284, 34, 9, 452
    both = a-wins
    assert both == b-losses
    missed = total-both-wins-losses
    assert missed == 134
    valid = total-7-65
    common = missed-7-65
    marginal = Fraction((valid-a)*(valid-b), valid**2)
    print(f'T-4710 joint timing misses: {missed}/{total}, restricted {common}/{valid} '
          f'({common/valid:.2%}), marginal product {float(marginal):.2%}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    main()
