"""found.csv as a picture, found.png, and three numbers that the plan did not ask for, found-after.txt: python3 found_picture.py > found-after.txt (needs matplotlib)"""

import csv

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

LEVELS = (6, 8, 10, 12, 14, 16, 18, 20)
rows, draw = list(csv.DictReader(open("found.csv"))), np.random.default_rng(1)


def share(kind, versions):
    by = {}
    for r in rows:
        if r["kind"] == kind and r["version"] in versions:
            by.setdefault((r["recorder"], r["recording"]), {}).setdefault(int(r["level"]), []).append(r["found"] == "yes")
    return np.array([[np.mean(v[level]) for level in LEVELS] for v in by.values()])


def half(v):
    i = np.flatnonzero(v >= 0.5)[0]
    return LEVELS[i - 1] + (LEVELS[i] - LEVELS[i - 1]) * (0.5 - v[i - 1]) / (v[i] - v[i - 1])


again = lambda v: v[draw.integers(len(v), size=len(v))].mean(0)
kinds = (("fast, a click every 0.5 s", "#1f6f8b", share("fast", ("all",))), ("slow by nature,\nother whales", "#888", share("slow", ("all",))), ("the same fast whales,\nevery second click silenced", "#c8553d", share("fast", ("half", "other half"))))
f, ax = plt.subplots(figsize=(8.4, 4.6), layout="constrained")
plt.rcParams |= {"font.size": 11}
for name, color, v in kinds:
    low, high = np.percentile([again(v) for _ in range(4000)], [2.5, 97.5], axis=0)
    ax.fill_between(LEVELS, 100 * low, 100 * high, color=color, alpha=0.18, lw=0)
    ax.plot(LEVELS, 100 * v.mean(0), color=color, lw=2.4, marker="o", ms=4)
ax.text(12.6, 90, "fast, a click\nevery 0.5 s", color="#1f6f8b", ha="right", va="center")
ax.text(16.3, 60, "the same whales, every\nsecond click silenced", color="#c8553d", va="top")
ax.text(14.2, 76, "slow by nature, other whales", color="#666", va="center")
ax.axvline(11.8, color="#bbb", lw=1, ls=":")
ax.text(11.7, 101, "a click is taken from here on", color="#777", ha="right", va="bottom", fontsize=9)
ax.set(xlabel="loudness of the whale's middle click, dB over the noise", ylabel="found, % of the whales", ylim=(-3, 108), xlim=(5.6, 21.4), xticks=LEVELS)
ax.spines[["top", "right"]].set_visible(False)
f.savefig("found.png", dpi=120)

fast, slow = kinds[0][2], kinds[1][2]
shift = [half(again(slow)) - half(again(fast)) for _ in range(4000)]
print(f"Slow by nature against fast, other whales at other places: half of them found at {half(slow.mean(0)):.1f} dB against {half(fast.mean(0)):.1f}, {half(slow.mean(0)) - half(fast.mean(0)):+.1f} dB ({np.percentile(shift, 2.5):+.1f} to {np.percentile(shift, 97.5):+.1f})")
found = [r for r in rows if r["found"] == "yes"]
print("What the column `loud` hides: the true level of the whales that were found, middle one and nine in ten")
for low, high in ((0, 16), (16, 18), (18, 20), (20, 22), (22, 99)):
    v = [int(r["level"]) for r in found if low < float(r["loud"]) <= high]
    print(f"   `loud` {low} to {high}: {len(v)} times, {np.median(v):.0f} dB ({np.percentile(v, 5):.0f} to {np.percentile(v, 95):.0f})")
large = [r for r in rows if r["pulses_before"] and float(r["pulses_before"]) >= 5]
print("Whales with pulses 5 ms or more apart: " + str(len({(r["recorder"], r["recording"]) for r in large if r["kind"] == "fast"})) + " fast, " + str(len({(r["recorder"], r["recording"]) for r in large if r["kind"] == "slow"})) + " slow. Found and with such pulses again:")
for level in LEVELS:
    ok = lambda k, ver: np.mean([r["found"] == "yes" and r["pulses"] != "" and float(r["pulses"]) >= 5 for r in large if r["kind"] == k and r["version"] in ver and int(r["level"]) == level])
    print(f"   {level:2d} dB: fast {ok('fast', ('all',)):.0%}, the same half as fast {ok('fast', ('half', 'other half')):.0%}, slow by nature {ok('slow', ('all',)):.0%}")
strict = lambda k, ver, level: np.mean([r["found"] == "yes" and float(r["loud"]) >= 20 for r in rows if r["kind"] == k and r["version"] in ver and int(r["level"]) == level])
print("If only tracks with `loud` of 20 or more are kept, of the whales at a true 20 dB there are left: fast " + f"{strict('fast', ('all',), 20):.0%}, the same half as fast {strict('fast', ('half', 'other half'), 20):.0%}, slow by nature {strict('slow', ('all',), 20):.0%}")
kept = [int(r["level"]) for r in found if float(r["loud"]) >= 20]
print(f"   such tracks: {len(kept)}, of them {sum(x < 18 for x in kept)} from a true level under 18 dB, the lowest {min(kept)}")
whole = {(r["recorder"], r["recording"], r["version"]): float(r["pace"]) for r in csv.DictReader(open("found-pace.csv"))}  # usual time between all clicks of the whale, as it was turned down
good = [r for r in found if int(r["steady"]) >= 60 and 0.5 <= float(r["uneven"] or 99) < 10 and float(r["fit"] or 0) >= 70]
wrong = lambda some, true: f"{sum(abs(float(r['interval']) / true(r) - 1) > 0.1 for r in some)} of {len(some)}"
print("Good for questions of pace, but wrong by more than 10%: against the clicks of the part that was followed, against all clicks of the whale")
for name, some in (("all", good), ("the halved ones", [r for r in good if "half" in r["version"]])):
    print(f"   {name}: {wrong(some, lambda r: float(r['true_interval']))}, {wrong(some, lambda r: whole[r['recorder'], r['recording'], r['version']])}")
usual = lambda k, ver: np.median([float(r["true_interval"]) for r in found if r["kind"] == k and r["version"] in ver and r["true_interval"]])
print(f"True time between clicks where found, middle one: fast {usual('fast', ('all',)):.2f} s, the same half as fast {usual('fast', ('half', 'other half')):.2f}, slow by nature {usual('slow', ('all',)):.2f}")
