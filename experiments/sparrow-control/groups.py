"""Made after the maintainer's review of 25 December 2026. The pairs of birds that answer and the others, apart.

  groups.py BIRDS TEST SETS     TEST is T-548, T-2381, "T-2381 whole" or T-1027

@solucas1 recounted this first: a set of 16 real pairs mixes four pairs of birds that answer (11 sessions) with ten that
hardly do (21 sessions). The groups are taken from corrections.txt, so they were made by counting quick answers, after
the score. A set is 10 sessions of one group. Columns: as recorded; each bird cut to half of its calls by lot; one bird
moved by 3 to 10 s. Tests and rules are those of score.py; T-2381 needs 4 pairs that differ from chance, here of 10.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402

ANSWER = {"B4-C4", "B3-C3", "B3-C4", "B4-C3"}
data, test, n = s.read(sys.argv[1]), sys.argv[2], int(sys.argv[3])
f = s.USUAL[test.split()[0]] / s.BIRD
s.t2381.scaled = True
group = {k: [x for x in data["real"] if ("-".join(sorted(x[:2])) in ANSWER) == k] for k in (True, False)}


def moved(x, d):
    return sorted(((a + d) % s.LENGTH, (a + d) % s.LENGTH + e - a) for a, e in x)


def one(answer, how, i):
    rng = random.Random(f"groups {answer} {i}")
    pairs = [(u, v) if rng.random() < .5 else (v, u) for *_, u, v in rng.sample(group[answer], 10)]
    if how == "half":
        pairs = [tuple(s.thin(x, len(x) // 2, rng) for x in p) for p in pairs]
    if how == "moved":
        pairs = [(u, moved(v, rng.uniform(3, 10) * rng.choice((-1, 1)))) for u, v in pairs]
    return s.TESTS[test]([tuple([(a * f, e * f) for a, e in x] for x in p) for p in pairs], i)


print(f"{test}. Sessions: {len(group[True])} of the pairs that answer, {len(group[False])} of the others. 10 a set")
for answer, how, name in ((True, "", "answer"), (True, "half", "answer, half of calls"), (True, "moved", "answer, one moved"),
                          (False, "", "others"), (False, "half", "others, half of calls")):
    s.summary([one(answer, how, i) for i in range(n)], name)

# The groups above were made from the same answers that the tests then see. So once more: the pairs of birds are chosen on
# one half of each recording (10% or more of the calls followed after 0.1 to 0.3 s) and tested on the other half.
s.LENGTH = 450.
for a, b in ((0., 450.), (450., 0.)):
    cut = lambda x, t: [(p - t, q - t) for p, q in x if t <= p < t + 450]
    by = {}
    for x, y, _, u, v in data["real"]:
        k, (u, v) = "-".join(sorted((x, y))), (cut(u, a), cut(v, a))
        hit = sum(any(.1 < d[0] - c[1] <= .3 for d in q) for p, q in ((u, v), (v, u)) for c in p)
        h, m = by.get(k, (0, 0))
        by[k] = h + hit, m + len(u) + len(v)
    chosen = {k for k, (h, m) in by.items() if h >= .1 * m}
    print(f"chosen on the {'first' if a == 0 else 'second'} half: {' '.join(sorted(chosen))}")
    for answer in (True, False):
        pairs = [(cut(u, b), cut(v, b)) for x, y, _, u, v in data["real"] if ("-".join(sorted((x, y))) in chosen) == answer]
        pairs = [p for p in pairs if min(map(len, p)) >= s.LEAST]
        s.summary([s.TESTS[test]([tuple([(c * f, d * f) for c, d in x] for x in p) for p in pairs], 0)], f"{'chosen' if answer else 'the rest'}, {len(pairs)} sessions")
