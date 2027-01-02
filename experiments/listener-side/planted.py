"""How often would the rule pass if the openings told something? Here the OPENINGS are invented and the dives stay as they were, so every
course of events is possible. `score.py --power` invents the outcomes, and those contradict each other: gone, back and gone again within 20 minutes.

    python -I experiments/listener-side/planted.py DATA        all scenes, two to three minutes
    python -I experiments/listener-side/planted.py DATA N      one scene, 0 to 2, without the count of impossible courses

What "strength" keeps: the ODDS RATIO between opening and outcome. The dives are fixed, 216 of 818 cases are gone, so an opening can only be drawn
from the outcome: P(fast | gone) and P(fast | not gone), printed for each scene. The shares gone after a fast and after a slower opening then follow
from that and differ from the source. They could not all be kept: 75% and 40% are both above the 26% that are gone here.

It uses the real outcomes, so it is a check made after the score and no part of the plan."""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402

# (name, share gone after fast and after slower openings in the source, P(fast | gone), P(fast | not gone)). The last two have the odds ratio of the first two,
# counted with as many fast as slower openings in the second scene and with the 20 and 25 trips of W02 in the third
SCENES = [("nothing", "any equal shares", .5, .5), ("odds ratio of 75% against 40%", "75% and 40%", .75 / 1.15, .25 / .85),
          ("odds ratio of W02, 19 of 20 against 2 of 25", "95% and 8%", 19 / 21, 1 / 24)]


def impossible(cs, out):
    """Gone, back, gone for three calls of one caller within 20 min: the two outer absences cover the whole window of the one between"""
    rows = collections.defaultdict(dict)
    for c, y in zip(cs, out):
        rows[c["caller"]][c["t"], c["line"]] = y
    for q in rows.values():
        q = sorted(q.items())
        for i, ((t, _), y) in enumerate(q):
            back = False
            for (u, _), z in q[i + 1:]:
                if not y or u - t > s.HORIZON:
                    break
                if z and back:
                    return True
                back |= not z
    return False


def main():
    data = Path(sys.argv[1])
    tags = {t: s.Tag(data, t) for t in s.CLOCK}
    cs = s.cases(data, tags, collections.Counter())
    y = np.array([c["gone"] for c in cs], float)
    if len(sys.argv) > 2:
        return plant(cs, int(sys.argv[2]))
    print(f"Impossible courses in the real outcomes: {impossible(cs, y)}")
    for name, fast, slow, sink in s.SCENES:
        rng = np.random.default_rng(20270101)
        print(f"--power, {name}, sinking {sink}: {sum(impossible(cs, s.invented(cs, rng, fast, slow, sink)) for _ in range(500))} of 500 rounds hold one")
    for number in range(len(SCENES)):
        plant(cs, number)


def plant(cs, number, rounds=300, turns=99):
    name, source, gone, back = SCENES[number]
    _, base = s.gain(cs)
    keys = sorted({(c["caller"], c["block"]) for c in cs})
    rng = np.random.default_rng([20270103, number])
    some, both, shares = 0, 0, collections.Counter()
    for _ in range(rounds):
        draw = {k: rng.random() for k in keys}     # the calls of a ten-minute block share one draw, so most blocks keep one kind of opening
        planted = [dict(c, fast=int(draw[c["caller"], c["block"]] < (gone if c["gone"] else back))) for c in cs]
        shares.update((c["fast"], c["gone"]) for c in planted)
        v = np.array(list(s.gain(planted, base=base)[0].values()))
        if not s.three(v):
            continue
        some += 1
        above = 0
        for _ in range(turns):
            above += np.mean(list(s.gain(s.turned(planted, rng), base=base)[0].values())) >= v.mean() - 1e-12
            if (1 + above) / (turns + 1) > .05:
                break
        else:
            both += 1
    fast, slow = (shares[f, 1] + shares[f, 0] for f in (1, 0))
    print(f"planted openings, {name}: P(fast | gone) {gone:.3f}, P(fast | not gone) {back:.3f}, odds ratio {gone / (1 - gone) / (back / (1 - back)):.1f}")
    print(f"  gone after fast {shares[1, 1]}/{fast} ({shares[1, 1] / fast:.1%}), after slower {shares[0, 1]}/{slow} ({shares[0, 1] / slow:.1%}), all rounds together. In the source: {source}")
    print(f"  three requirements met in {some} of {rounds}, all four in {both}", flush=True)


if __name__ == "__main__":
    main()
