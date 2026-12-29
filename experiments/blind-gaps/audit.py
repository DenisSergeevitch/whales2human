"""Independently check the emitted observations of the constructed examples."""

import sys
from fractions import Fraction as R
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from construct import witness, policy

Z = (0, 1)


def total(z):
    return sum(z, R(0))


def shuffle(p, prior, n):
    # For each true block use its own conditional shuffle expectation.
    mass = score = R(0)
    for word in product(Z, repeat=n):
        w = prior[word[0]]
        for x, y in zip(word, word[1:]):
            w *= p[x][y]
        count = sum(x != y for x, y in zip(word, word[1:]))
        score += w*(count - R(2*word.count(0)*word.count(1), n))
        mass += w
    assert mass == 1
    assert (score == 0) if p[0][1] == p[1][1] else score*(p[0][1]-p[1][1]) > 0
    return score


def check(s, p, b, perfect, baseline, step):
    f, d, _ = witness(s, p, b, perfect, baseline, step)
    true = [[f[i][j] + d[0][i][j]+d[1][i][j] for j in Z] for i in Z]
    z = true[0][1]+true[1][0]
    prior = [true[1][0]/z, true[0][1]/z]
    first = [[total(prior[i]*d[a][i][j] for i in Z) for j in Z] for a in Z]
    mass = total(map(total, first))
    first = [[v/mass for v in row] for row in first]
    assert list(map(total, first)) == [R(1, 2)]*2
    for a in Z:
        assert first[a][a] > first[1-a][a]
        assert not perfect or first[a][1-a] == 0

    # Solve separately for the next observed mark and its post-state,
    # including any number of misses. No input hidden posteriors are used.
    gaps = {}
    for a, j in product(Z, repeat=2):
        u, v = d[a][0][j], d[a][1][j]
        y = (v+f[1][0]*u/(1-f[0][0])) / (1-f[1][1]-f[1][0]*f[0][1]/(1-f[0][0]))
        x = (u+f[0][1]*y)/(1-f[0][0])
        for i in Z:
            gaps[i, a, j, 1] = d[a][i][j]
            gaps[i, a, j, 0] = f[i][0]*x + f[i][1]*y

    # Marginalize truth and the policy mixture, leaving the true state
    # inside each path sum. A review word is represented by its released
    # majority, or by the bit that is repeated forever when b=0.
    kernel = {}
    for a, c in product(Z, repeat=2):
        x = total(first[a][i]*d[c][i][j] for i, j in product(Z, repeat=2))
        weights = policy(2*x / (s if a != c else 1-s), p, b)
        for i, j, yes in product(Z, repeat=3):
            mass = R(0)
            for truth, (blind, ceiling) in enumerate(weights):
                wrong = blind + ceiling*b
                mass += gaps[i, c, j, truth] * (wrong if yes != truth else 1-wrong)
            kernel[a, c, yes, i, j] = mass

    def visit(a, hidden, target, n):
        assert total(hidden) == target
        if n == 5:
            return 1
        count = 1
        for c, yes in product(Z, repeat=2):
            new = [total(hidden[i]*kernel[a, c, yes, i, j] for i in Z) for j in Z]
            goal = target*(s if a != c else 1-s)*(p if yes else 1-p)
            count += visit(c, new, goal, n+1)
        return count

    words = sum(visit(a, first[a], R(1, 2), 1) for a in Z)
    scores = [shuffle(true, prior, n) for n in (3, 8)]
    sign = (p > R(5, 6)) - (p < R(5, 6))
    for value in scores:
        assert (value*sign > 0 if baseline else value*sign < 0 if step else value == 0)
    return words, scores


def main():
    words = models = 0
    for m in (1, 3, 7, 15, 0):
        # Direct weight of each ceiling-error pattern, with e=1/5.
        b = R(sum(4**bits.count(0) for bits in product(Z, repeat=m)
                  if bits.count(1)*2 > m), 5**m)
        for p, perfect in product((R(3, 4), R(11, 12)), (True, False)):
            for mode in ('nominal', 'tie', 'reversed'):
                step = R(1, 1000) if mode == 'reversed' else R(0)
                count, scores = check(R(3, 5), p, b, perfect, mode == 'nominal', step)
                words += count
                models += 1
                if m == 0 and not perfect:
                    print('unlimited', p, mode, 'true shuffle 3,8',
                          *(f'{float(v):+.8f}' for v in scores))
    print('models including controls and repeated parameterizations', models)
    print('strings with released answers, lengths 1 through 5', words)
    print('true blocks scored', models*(2**3 + 2**8))


if __name__ == '__main__':
    main()
