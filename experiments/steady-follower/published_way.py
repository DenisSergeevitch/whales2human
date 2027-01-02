"""The published plant, scored where the page scored its whales. Only functions of ../forecast/forecast.py are used.   python3 published_way.py

T-2331 planted its follower in the development seasons, each week with the strengths of the other weeks, and compared it with what real companions
added in the test seasons, with strengths from the development seasons. Here the follower stands in both, as the real whales do."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forecast"))
import forecast as F                                                        # noqa: E402

print("what another whale adds to its own, test seasons, strengths from the development seasons")
for kind in ("side", "depth", "rate", "pace"):
    worlds = {}
    for part in ("development", "test"):
        c = F.cases(kind, F.FILES[part][kind == "pace"])
        k = np.isfinite(c["another"] + c["own"])
        worlds[part] = {a: x[k] for a, x in c.items()}
    for share in (0, .1, .2):
        dev, test = ({**c, "y": c["y"] + share * (c["another"] - c["own"])} for c in (worlds["development"], worlds["test"]))
        guess = {who: F.design(test, who) @ F.fit(dev, who, F.weights(dev)) for who in ("its own", F.BOTH)}
        F.say(f"{kind}, {share:.0%} of the gap closed", F.skill(test, guess[F.BOTH], F.weights(test), other=guess["its own"]))
