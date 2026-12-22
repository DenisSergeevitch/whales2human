"""Second program for four cells of measure.py. It shares no code with it:
own reading of S01, plain loops with np.roll, other seeds, 199 chance sets.
Set D as for measure.py. No arguments. Same author as the first program."""
import csv
import os
from itertools import groupby

import numpy as np

STUDIES, SETS = 600, 199
FILE = os.path.join(os.environ.get("D", "."), "S01/sperm-whale-dialogues.csv")


def load():
    table = [r for r in csv.DictReader(open(FILE, encoding="utf-8-sig"))
             if float(r["ICI1"] or 0) > 0]
    table.sort(key=lambda r: (r["REC"], float(r["TsTo"])))
    kept, heard = [], {}
    for rec, group in groupby(table, key=lambda r: r["REC"]):
        part, last = [], None
        chunks = []
        for r in group:
            t = float(r["TsTo"])
            if last is not None and t - last > 60:
                chunks.append(part)
                part = []
            icis = [float(r[f"ICI{k}"] or 0) for k in range(1, 29)]
            part.append((t, r["Whale"], tuple(v for v in icis if v > 0)))
            last = t
        for part in chunks + [part]:
            names = sorted({w for _, w, _ in part},
                           key=lambda w: sum(p[1] == w for p in part))[-2:]
            voices = [[p for p in part if p[1] == w] for w in names]
            if len(voices) < 2 or min(map(len, voices)) < 5:
                continue
            day = rec[2:5]
            calls = [p[2] for v in voices for p in v]

            def known(old):
                return sum(any(len(c) == len(o) and np.abs(
                    np.subtract(c, o)).max() < .002 for o in old)
                    for c in calls)
            if any(known(old) >= max(3, len(calls) / 2)
                   for old in heard.get(day, [])):
                continue
            heard.setdefault(day, []).append(calls)
            start = min(v[0][0] for v in voices)
            size = int((max(v[-1][0] for v in voices) - start) / 5) + 1
            slots = [np.isin(np.arange(size), [int((p[0] - start) / 5)
                                               for p in v]) * 1. for v in voices]
            pace = [np.log([sum(p[2]) for p in v]) for v in voices]
            kept.append((day, slots, pace))
    return kept


def study(kept, which, rng):
    """Caller here, listener from an exchange of another date."""
    out = []
    order = rng.permutation(len(kept))
    for i, j in enumerate(order):
        while kept[i][0] == kept[j][0]:
            j = rng.integers(len(kept))
        x = kept[i][which][rng.integers(2)]
        y = kept[j][which][rng.integers(2)][1:]
        n = min(len(x), len(y) + 1) - 1
        if n >= 4:
            out.append((x[:n], y[:n]))
    return out


def straight(z):
    t = np.arange(len(z))
    return z - np.polyval(np.polyfit(t, z, 1), t)


def main():
    kept = load()
    print(f"{len(kept)} exchanges, {len({k[0] for k in kept})} dates; "
          f"{STUDIES} studies, {SETS} chance sets; alarms at .05, per cent")
    rng = np.random.default_rng(77)
    hits = np.zeros(5, int)
    for _ in range(STUDIES):
        calls, codas = study(kept, 1, rng), study(kept, 2, rng)
        seen, null = np.zeros(4), np.zeros((4, SETS))
        for x, y in calls:
            n, y = len(x), y - y.mean()
            far = [s for s in range(1, n) if min(s, n - s) >= 6] or [0]
            seen[:2] += x @ y
            for k in range(SETS):
                null[0, k] += np.roll(x, rng.choice(far)) @ y
                null[1, k] += np.roll(x, rng.integers(n)) @ y
        score = []
        for x, y in codas:
            y = y - y.mean()
            seen[2:] += x @ y
            for k in range(SETS):
                null[2, k] += np.roll(x, rng.integers(1, len(x))) @ y
                null[3, k] += rng.permutation(x) @ y
            score.append(straight(x) @ straight(y))
        flip = np.array([sum(s * rng.choice((-1, 1)) for s in score)
                         for _ in range(SETS)])
        high = (null >= seen[:, None] - 1e-9).sum(1)
        hits[:4] += (1 + high) / (SETS + 1) <= .05 + 1e-9
        hits[4] += (1 + (flip >= sum(score) - 1e-9).sum()) / (SETS + 1) \
            <= .05 + 1e-9
    for name, h in zip(("calls, turned, 30 s left out",
                        "calls, turned, all shifts and the true one",
                        "coda length, turned", "coda length, shuffled",
                        "coda length, signs of exchanges flipped"), hits):
        print(f"  {name:44s}{100*h/STUDIES:5.1f}")


if __name__ == "__main__":
    main()
