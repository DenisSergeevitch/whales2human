"""Two studies whose programs stop on a changed table, because they compare its rows with a number written in them. Run with that number answered.

  python3 -I experiments/mediterranean-repeats/answered.py five-six TABLE       #3043 (T-2603), seconds
  python3 -I experiments/mediterranean-repeats/answered.py weber TABLE          #3052 (T-2124), two minutes

TABLE is the S782M table, as published or as repeats.py has written it. Start it in the root of a checkout. Only the lines named below are changed:
the hash of the table, and the counts and scores that the two studies took from the published one. Compare the two outputs with diff.
"""
import sys
from hashlib import sha256
from pathlib import Path

HASH = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
CHANGES = {"five-six": [("experiments/recheck-file-five-six-closing/score.py", "if (guard_dates, guard_pairs) != (47, 174):", "if guard_dates != 47:"),
                        ("experiments/recheck-file-five-six-closing/check.py", "if parent_counts != (47, 174, 49):", "if (parent_counts[0], parent_counts[2]) != (47, 49):")],
           "weber": [("experiments/recheck-weber-timestamp-bounds/score.py", "if (len(groups), expected[3], expected[4]) != (169, 77, 8460):", "if (len(groups), expected[3]) != (169, 77):"),
                     ("experiments/recheck-weber-timestamp-bounds/score.py", 'in (("all", D("0.34815")), ("omit_2006-08-09", D("0.27097"))):', "in ():")]}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in CHANGES:
        print(__doc__)
        sys.exit(sys.argv[1:] != ["--help"])
    study, table = sys.argv[1:]
    for program in dict.fromkeys(c[0] for c in CHANGES[study]):
        text = Path(program).read_text().replace(HASH, sha256(Path(table).read_bytes()).hexdigest())
        for _, old, new in (c for c in CHANGES[study] if c[0] == program):
            assert text.count(old) == 1, f"{program} has changed"
            text = text.replace(old, new)
        print("##", program, flush=True)
        sys.argv = [program, table]
        sys.path.insert(0, str(Path(program).parent))
        try:
            exec(compile(text, program, "exec"), {"__name__": "__main__", "__file__": program})
        except SystemExit as e:
            if e.code:
                print("stops:", e.code)


if __name__ == "__main__":
    main()
