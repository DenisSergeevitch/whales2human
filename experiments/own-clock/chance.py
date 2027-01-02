"""The chance that a sperm whale of a warm sea ends its hunt soon, from its own record. No data and no packages needed. Not for whales off Norway.

    from chance import chance
    chance(minutes=32, depth=820, deepest=900, rise1=10, rise3=25)                 # metres; rise in the last one and three minutes
    chance(minutes=32, depth=820, deepest=900, rise1=10, rise3=25, earlier=41)     # and the mean length of its earlier hunts
    chance(..., ahead=5)                                                           # 5, 10 or 20 minutes

Minutes count from the first click after a silence of 8 minutes or more. The whale must have clicked in the last 30 seconds.
Made from hunts of up to an hour. Do not ask it about longer ones.
"""
import json
from math import exp
from pathlib import Path

FORECAST = json.loads((Path(__file__).resolve().parent / "forecast.json").read_text())


def chance(minutes, depth, deepest, rise1, rise3, earlier=None, ahead=10):
    x = [minutes] + [max(0, minutes - k) for k in (10, 20, 30, 40, 50, 60)]
    x += [depth / 1000, deepest / 1000, depth / max(50, deepest), rise1 / 1000, rise3 / 1000]
    if earlier is not None:
        x += [earlier, max(0, earlier - minutes), max(0, minutes - earlier)]
    f = FORECAST[f"{'clock and depth' if earlier is None else 'all, own earlier hunts'}, {ahead} min"]
    v = f["slopes"][0] + sum(b * (a - m) / s for a, b, m, s in zip(x, f["slopes"][1:], f["mean"], f["sd"]))
    return 1 / (1 + exp(-v))


if __name__ == "__main__":
    print("chance that the hunt ends within 5, 10 and 20 minutes, at 850 m, deepest 900 m, not rising; last columns: its earlier hunts lasted 35 or 45 minutes")
    for m in (10, 15, 20, 25, 30, 35, 40, 45, 50):
        a = [chance(m, 850, 900, 0, 0, ahead=k) for k in (5, 10, 20)] + [chance(m, 850, 900, 0, 0, earlier=k) for k in (35, 45)]
        print(f"minute {m}: " + " ".join(f"{v:4.0%}" for v in a[:3]) + "  | within 10: " + " ".join(f"{v:4.0%}" for v in a[3:]))
