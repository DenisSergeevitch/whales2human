"""Do the tables of tools/no_answer.py give the usual comparisons of T-1674 the false alarms that T-1674 measured?

  python3 -I experiments/no-answer/bench.py RETAG.csv DIALOGUES.csv [TABLES]

T-1674 set a caller of one exchange beside a voice from another date and tried usual and repaired comparisons 2,000 times. Here one table is one
study: its exchanges, built by the rule of T-1674, one voice taken as the caller by lot. Prints how often each comparison gives p <= .05.
"""
import csv
import io
import os
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "tools"), str(HERE.parent / "null-bench")]
import measure  # noqa: E402
import no_answer  # noqa: E402
import null_bench as nb  # noqa: E402

WORLDS = "turned", "family", "all"
TESTS = (("turn calls inside an exchange, no shift under 30 s", "slots", nb.rotate_band, 15), ("the same, all shifts", "slots", nb.rotate_whole, 5),
         ("turn calls inside a date", "slots", nb.rotate_date, 6), ("turn lengths inside an exchange", "tempo", nb.rotate, 26),
         ("shuffle lengths inside an exchange", "tempo", nb.shuffle_exchange, 32), ("one score for an exchange, signs flipped", "tempo", nb.flip_exchanges, 5),
         ("shuffle lengths inside a date", "tempo", nb.shuffle_date, 34), ("shuffle means of exchanges inside a date", "tempo", nb.shuffle_date_units, 6))


def study(seed):
    retag, dialogues, world, number = TABLES + seed
    found = no_answer.codas(retag, dialogues)
    no_answer.move(found, world, number, FAMILY)
    head, rows = no_answer.tables(retag, dialogues, found)["dialogues"]
    text = io.StringIO()
    csv.writer(text).writerows([head, *rows])
    measure.rows = lambda name: list(csv.DictReader(io.StringIO(text.getvalue())))
    real, _ = measure.dialogues()
    rng, out = np.random.default_rng(number), []
    for _, of, test, _ in TESTS:
        some = []
        for date, two in real:
            z = (measure.as_slots if of == "slots" else measure.as_tempo)(two)
            n, a = min(map(len, z)) - 1, rng.integers(2)
            if n >= 4:
                some.append((date, z[a][:n], z[1 - a][1:n + 1]))
        out.append(test(some, rng))
    return out


def start(retag, dialogues):
    global TABLES, FAMILY
    TABLES = no_answer.table(retag, no_answer.RETAG), no_answer.table(dialogues, no_answer.DIALOGUES)
    FAMILY = no_answer.families(TABLES[0])


def main():
    if len(sys.argv) not in (3, 4) or "--help" in sys.argv:
        sys.exit(__doc__ if "--help" not in sys.argv else print(__doc__))
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    print(f"Share with p <= .05 / with p >= .95 in {count} tables of each kind, %. Last column: p <= .05 in T-1674, 2,000 studies")
    with Pool(int(os.environ.get("JOBS", 3)), start, sys.argv[1:3]) as pool:
        got = {world: np.array(pool.map(study, [(world, n) for n in range(1001, 1001 + count)], 4)) for world in WORLDS}
    print(f"{'':52s}" + "".join(f"{w:>14s}" for w in WORLDS) + f"{'T-1674':>10s}")
    for k, (name, _, _, there) in enumerate(TESTS):
        print(f"{name:52s}" + "".join(f"{100 * np.mean(got[w][:, k] <= .05):9.1f} /{100 * np.mean(got[w][:, k] >= .95):3.0f}" for w in WORLDS) + f"{there:10d}")


if __name__ == "__main__":
    main()
