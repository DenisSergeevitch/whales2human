"""The row "a whale heard 20 to 90 minutes earlier" of forecast.py rests on one whale drawn at random for each forecast. How much does it move with the draw?   python3 draws.py

After the score. 40 draws of the earlier whale, everything else as in forecast.py."""
import numpy as np

import forecast as F

if __name__ == "__main__":
    for kind in ("depth", "side", "rate", "pace"):
        got = []
        for n in range(40):
            F.draw = lambda rng, again, back, choices, mine=np.random.default_rng(100 + n): (lambda b: mine.choice(b) if len(b) else -1)(choices(F.earlier(back)))
            dev, c = (F.cases(kind, F.FILES[s][kind == "pace"]) for s in ("development", "test"))
            who = "a whale of the hour"
            v = F.skill(c, F.design(c, who) @ F.fit(dev, who, F.weights(dev)), F.weights(c), reps=1000)
            got.append((v[0], *v[1]))
        a = 100 * np.array(got)
        print(f"{kind:6s} mean {a[:, 0].mean():+.1f}%, single draws {a[:, 0].min():+.1f} to {a[:, 0].max():+.1f}%. Mean ends of the 95% interval {a[:, 1].mean():+.1f} to {a[:, 2].mean():+.1f}. Interval above 0 in {(a[:, 1] > 0).sum()} of {len(a)} draws", flush=True)
