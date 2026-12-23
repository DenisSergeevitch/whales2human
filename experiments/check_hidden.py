"""Recount at episode level. At least 8 s between unrelated starts."""
from random import Random


def check(full):
    random = Random(15450)
    detected, false, narrowest = 0, 0, 1
    for _ in range(200):
        total = [0, 0]
        n = [0, 0]
        for _ in range(4):
            late = random.sample(range(50), 25)
            pairs = 0
            observed = 0
            for i in range(50):
                a, gap = random.randint(200, 800), random.randint(200, 1300)
                hit, other = random.random() >= .1, random.random() >= .1
                observed += hit or full
                if full or (hit and other):
                    total[i in late] += a + gap
                    n[i in late] += 1
                    pairs += gap <= 1000
            narrowest = min(narrowest, pairs/observed)
        error = total[1]*n[0] - total[0]*n[1]
        detected += error > -75*n[0]*n[1]
        false += error > 75*n[0]*n[1]
    assert narrowest >= .2
    print(full, detected, false, narrowest)
    return detected, false


if __name__ == '__main__':
    assert check(False) == (177, 22)
    assert check(True) == (182, 21)
