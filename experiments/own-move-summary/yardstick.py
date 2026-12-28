"""How much better is a whale's own record than always saying the same number? Counts and errors as printed on the pages. No packages, no other input
but experiments/caller-ascent-rows.tsv. Run from the root of the repository:

    python3 -I experiments/own-move-summary/yardstick.py

The rival gives every case the same chance, the best one for the weights of the page: the mean share of moves, every group alike. It is known only
afterwards, so the rival is flattered. "Less error" is what the own record takes off it.
Brier: mean squared error of a chance. Log: minus the logarithm of the chance given to what happened."""
import csv
from collections import defaultdict
from math import log

PAGES = [  # page, move, how far ahead, kind of error, own error on the page, (moves, cases) of every group
    ("failed/final-buzz.md", "this buzz minute is the last of the dive", "rest of the dive", "Brier", .035833, [(27, 436), (5, 63), (13, 289), (7, 176)]),
    ("failed/partner-silence.md", "the hunt ends", "10 min", "Brier", .08949, [(5, 14), (0, 4), (9, 19), (3, 3), (5, 8), (8, 25), (6, 15), (2, 5), (3, 10), (1, 7)]),
    ("failed/surface-buzz.md", "leaves the surface", "1 min", "Brier", .126393, [(6, 78), (2, 25), (4, 65), (1, 2)]),
    ("failed/gulf-turn.md, early", "up by 100 m", "6 min", "Brier", .130233, [(37, 207)]),
    ("failed/gulf-turn.md, later", "up by 100 m", "6 min", "Brier", .096460, [(27, 164)]),
    ("failed/ascent-start.md", "an ascent begins", "2 min", "Brier", .089867, [[(5, 51), (8, 34)], [(5, 69), (2, 114)]]),
    ("current/w02-before-crossing.md", "goes below 10 m after a call", "1 min", "Brier", .154642, [(2, 8), (2, 4), (0, 2), (0, 1)]),
    ("failed/shared-foraging.md", "a minute with a buzz", "1 min", "Brier", .066767, [(60, 654), (140, 652), (140, 658)]),
    ("current/buzz-gap.md", "no new buzz after one", "2 min", "Brier", .265351, [(29, 95), (5, 9), (6, 14)]),
    ("current/buzz-within.md", "starts a buzz", "1 min", "Log", .474051, [(535, 1291), (121, 471), (314, 727), (204, 385)]),
    ("failed/buzz-direction.md", "starts a buzz after 3 min without", "1 min", "Log", .404323, [(29, 169), (9, 84), (7, 134), (6, 24)]),
    ("current/buzz-dive-swap.md", "starts a buzz", "1 min", "Log", .481998, [(457, 998), (95, 336), (185, 488), (166, 282)]),
    ("failed/restart-repeat.md", "a buzz again, just after a restart", "1 min", "Log", .699205, [(38, 92), (12, 28), (16, 27), (16, 26)]),
]


def error(kind, q, k, n):
    """Mean error of the chance q in n cases with k moves"""
    if kind == "Brier":
        return (k * (1 - q) ** 2 + (n - k) * q ** 2) / n
    return -(k * log(q) + (n - k) * log(1 - q)) / n


def flat(groups):
    return [g for x in groups for g in (x if isinstance(x, list) else [x])]


def main():
    print("page | move | ahead | happened | own record | always the same | less error")
    for page, move, ahead, kind, own, groups in PAGES:
        k, n = map(sum, zip(*flat(groups)))
        weight = [(g, 1 / len(groups) / len(x)) for x in (x if isinstance(x, list) else [x] for x in groups) for g in x]
        q = sum(w * a / m for (a, m), w in weight)
        rival = sum(w * error(kind, q, *g) for g, w in weight)
        print(f"{page} | {move} | {ahead} | {k}/{n}, mean share {q:.3f} | {kind} {own:.4f} | {rival:.4f} | {100 * (1 - own / rival):+.0f}%")
    usual = (840 * .36 + 343 * (1 - .71)) / 1183              # came up: usually it stays, went down: usually it follows
    print(f"failed/companion-gain.md: up or down like the companion just did, 10 min | 546/1183 | wrong guesses in 100, always the usual answer {100 * usual:.1f}")
    for name, own in (("own clock", 14.6), ("with the clocks mended", 16.1), ("trained on other encounters", 25.3), ("the same, as first scored", 30.0)):
        print(f"  {name:28s} {own:.1f} | {100 * (1 - own / 100 / usual):+.0f}%")
    rows = [r for r in csv.DictReader(open("experiments/caller-ascent-rows.tsv"), delimiter="\t") if r["censored"] == "0"]
    sets = {s: [r for r in rows if r["split"] == s] for s in ("GoM_held", "Azores", "Mediterranean", "Kaikoura", "Norway", "Delaware", "Dominica", "S744A")}
    sets["five seas"] = [r for s in ("Azores", "Mediterranean", "Kaikoura", "Norway", "Delaware") for r in sets[s]]
    print("failed/caller-ascent.md: up by 100 m within 4 min. Log error, every date alike. Rivals: the share of the training windows, 19/425, known beforehand,"
          "\n  and the best constant for these windows, known only afterwards")
    for name, r in sets.items():
        d = defaultdict(list)
        for x in r:
            d[x["date_hash8"]].append((int(x["y_ascent"]), float(x["p_k"])))
        mean = lambda f: sum(sum(map(f, v)) / len(v) for v in d.values()) / len(d)
        loss = lambda y, p: -log(p if y else 1 - p)
        own, q = mean(lambda c: loss(*c)), mean(lambda c: c[0])
        known, best = (mean(lambda c: loss(c[0], p)) for p in (19 / 425, q))
        print(f"  {name:14s} {sum(int(x['y_ascent']) for x in r)}/{len(r)} on {len(d)} dates | own {own:.4f} | {known:.4f}, {100 * (1 - own / known):+.0f}%"
              f" | {best:.4f}, {100 * (1 - own / best):+.0f}%")


if __name__ == "__main__":
    main()
