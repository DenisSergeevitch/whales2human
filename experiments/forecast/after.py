"""Checks after the score of forecast.py. They decide nothing.   python3 after.py"""
import numpy as np

import forecast as F

NAMES = {"side": "SIDEWAYS SPEED", "depth": "DEPTH", "rate": "SPEED UP OR DOWN", "pace": "CLICK PACE"}


def line(X, y, w):
    return np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ y)


for kind, title in NAMES.items():
    dev, c = (F.cases(kind, F.FILES[s][kind == "pace"]) for s in ("development", "test"))
    beta = {who: F.fit(dev, who, F.weights(dev)) for who in F.WHO}
    w = F.weights(c)
    guess = {who: F.design(c, who) @ beta[who] for who in F.WHO}
    print(title)
    tells = lambda d, k=slice(None): F.skill(d, guess["another whale"][k], F.weights(d))
    adds = lambda d, k=slice(None): F.skill(d, guess[F.BOTH][k], F.weights(d), other=guess["its own"][k])
    week = dict(c, day=np.array([f"{a} {int(h // 168)}" for a, h in zip(c["name"], c["hour"])]))
    F.say("another whale tells, whole weeks drawn", tells(week))
    F.say("another whale adds, whole weeks drawn", adds(week))
    ok = np.isfinite(guess["another whale"])
    heavy = max(set(c["day"][ok]), key=lambda x: (w * c["y"] ** 2)[ok & (c["day"] == x)].sum())
    k = c["day"] != heavy
    d = {a: x[k] for a, x in c.items()}
    F.say(f"tells, without {heavy}", tells(d, k))
    F.say(f"adds, without {heavy}", adds(d, k))
    # does a whale of the hour add as much?
    both = np.stack([dev["own"], dev["hour_mate"]], 1)
    q = np.isfinite(both).all(1)
    b = line(both[q], dev["y"][q], F.weights(dev)[q])
    F.say("a whale of the hour adds to its own", F.skill(c, np.stack([c["own"], c["hour_mate"]], 1) @ b, w, other=guess["its own"]))
    q = np.isfinite(c["hour_mate"])
    d = {a: x[q] for a, x in c.items()}
    F.say("  another whale adds, same forecasts", adds(d, q))
    # best line for the test seasons themselves: the most this kind of forecast could give, too good by design
    for lab, who in (("best line for these seasons, another whale", "another whale"), ("best line for these seasons, both", F.BOTH)):
        F.say(lab, F.skill(c, F.design(c, who) @ F.fit(c, who, w), w))
    print("  coefficients of these seasons:", {who: np.round(F.fit(c, who, w), 3).tolist() for who in ("another whale", "its own", F.BOTH, "a whale of the hour")})
    # who is alike at the same moment: error left between the two whales against the error to the usual
    e0, e1 = (np.sqrt(np.average(z ** 2, weights=w)) for z in (c["y"], c["y"] - guess["another whale"]))
    e2 = np.sqrt(np.average((c["y"] - guess["its own"]) ** 2, weights=w))
    print(f"  typical error: {e0:.3f} naming the usual, {e1:.3f} from another whale, {e2:.3f} from its own past")
