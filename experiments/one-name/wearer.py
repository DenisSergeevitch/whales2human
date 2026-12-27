"""Whose row of codas has to be cut between two conversations for the p of .04? Chosen after the score, prompted by T-2618.

  python3 -I experiments/one-name/wearer.py S01 S19A

one_name.py puts a conversation in place of a file, and that cuts the row of every whale, the wearer's too. The wearer is
one whale throughout. Here the file stays the episode, and only the numbers named below mean another whale in each
conversation. The test, its model and its rotation are those of T-1752, unchanged.
"""
import pathlib, sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from one_name import Test, by_file, by_talk, read  # noqa: E402

rows, _, _ = read(*sys.argv[1:3])
kinds = [r["kind"] for r in rows]


def cut(which):
    return [dict(r, rec=r["file_name"], who=f'{r["talk"]}:{r["who"]}' if which(r["who"]) else r["who"]) for r in rows]


print("Correlation of T-1752 with its p, 2,000 rotations with seed 1 as in one_name.py score")
for name, R in (("nobody, as T-1752", by_file(rows)), ("only the other whales", cut(lambda w: w != "1")),
                ("only the wearer", cut(lambda w: w == "1")), ("everybody, as T-2595", by_talk(rows))):
    r = Test(R, 2000)(kinds, np.random.default_rng(1))
    print(f"  cut: {name:22s} " + "; ".join(f'{lab} {r[k]["pairs"]} pairs {r[k]["x"]:+.3f} p {r[k]["p"]:.4f}' for k, lab in (("all", "all dates"), ("day", "2 March"), ("rest", "other dates"))), flush=True)
r = Test(cut(lambda w: w != "1"), 20000)(kinds, np.random.default_rng(5))
print(f'  only the other whales, 20,000 rotations with seed 5: all dates p {r["all"]["p"]:.4f}, 2 March p {r["day"]["p"]:.4f}, other dates p {r["rest"]["p"]:.4f}')
