"""Simulated paired voices. Times in integer milliseconds. No animal data."""
import random
from collections import Counter
from statistics import mean

FORWARD, BACK, COMMON, NONE = 'AB', 'BA', 'common', 'undecided'


def draws(rng):
    for day in range(4):
        delayed = set(rng.sample(range(50), 25))
        for t in range(50):
            yield (day, 10000*t, rng.randint(200, 800), rng.randint(200, 1300),
                   t in delayed, rng.random() >= .1, rng.random() >= .1)


def generate(events, side, responds, full=False):
    tracks = [[[], []] for _ in range(4)]
    experiment = []
    first = int(side == BACK)
    for day, trigger, start, gap, delay, see_a, see_b in events:
        # Common drive pre-schedules a second event. A reply is downstream.
        scheduled = trigger + start + gap
        def follower(actual):
            return actual + gap if responds else scheduled

        time = trigger + start
        tracks_today = tracks[day]
        if see_a or full:
            tracks_today[0].append(follower(time) if first else time)
        if see_b or full:
            tracks_today[1].append(time if first else follower(time))
        if (see_a and see_b) or full:
            experiment.append((delay, follower(time + 150*delay) - trigger))
    return tracks, experiment


def counts(day):
    a, b = day
    return (len(a), sum(0 < y-x <= 1000 for x in a for y in b),
            sum(0 < x-y <= 1000 for x in a for y in b))


def classify(blocks):
    n, after, before = map(sum, zip(*blocks))
    if n and 5*(after-before) >= n:
        return FORWARD
    if n and 5*(before-after) >= n:
        return BACK
    return NONE


def intervention(trials, side):
    groups = [[v for flag, v in trials if flag == k] for k in (0, 1)]
    if not all(groups) or side == NONE:
        return NONE
    return side if mean(groups[1])-mean(groups[0]) > 75 else COMMON


def wilson(x, n):
    z = 1.96
    p = x/n
    h = z*(n*p*(1-p)+z*z/4)**.5
    return tuple(round((x+z*z/2+s*h)/(n+z*z), 5) for s in (-1, 1))


def run(full):
    rng = random.Random(15450)
    bank, key = [], {}
    for i in range(200):
        e = list(draws(rng))
        twin = [FORWARD, BACK][i % 2]
        for world in (FORWARD, BACK, COMMON):
            side = twin if world == COMMON else world
            tracks, perturbed = generate(e, side, world != COMMON, full)
            if world == twin:
                reference = tracks
            if world == COMMON:
                assert reference == tracks  # exact lists of timestamps including gaps
            key[len(bank)] = world
            bank.append((len(bank), tracks, perturbed))
    rng.shuffle(bank)
    tally = Counter()
    daily = Counter()
    for ident, tracks, trials in bank:
        blocks = list(map(counts, tracks))
        natural = classify(blocks)
        changed = intervention(trials, natural)
        truth = key[ident]
        tally[truth, natural, changed] += 1
        for d, block in enumerate(blocks):
            daily[truth, d, classify([block])] += 1
    print('full', full, 'exact twins', len(bank)//3)
    print(sorted(tally.items()))
    for w in (FORWARD, BACK, COMMON):
        for method in (1, 2):
            # For shared drive count any direction as an error. For replies count hits.
            x = sum(v for k, v in tally.items() if k[0] == w and
                    (k[method] in (FORWARD, BACK) if w == COMMON else k[method] == w))
            print(w, method, x, '/200', wilson(x, 200))
        print('per day (AB, BA, abstain)', [[daily[w, d, v] for v in
              (FORWARD, BACK, NONE)] for d in range(4)])


if __name__ == '__main__':
    assert counts(([0, 5000], [1000, 4000])) == (2, 1, 1)
    assert classify([(5, 1, 0)]) == FORWARD and classify([(6, 1, 0)]) == NONE
    assert intervention([(0, 500), (1, 575)], FORWARD) == COMMON
    run(False)
    run(True)
