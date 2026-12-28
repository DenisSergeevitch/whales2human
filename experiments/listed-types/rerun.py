"""Runs an older program unchanged but for the name of a call: the type listed in the S19A table instead of our rhythm rule.

Usage: python3 -I experiments/listed-types/rerun.py LIST retag.csv PROGRAM.py its arguments
LIST: guy_coda_type or decision_tree_coda_type, the two lists of the table.  PROGRAM: agreement_scale.py, joint_switch.py or call_memory.py
A call of the program is found in the table by its gaps, each within 2 ms. A call that is not there keeps its old name with a question mark."""
import atexit
import csv
import hashlib
import pathlib
import runpy
import sys
from collections import Counter, defaultdict

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
which, table = sys.argv[1:3]
here = pathlib.Path(__file__).parents[1]
program = here / sys.argv[3]
raw = pathlib.Path(table).read_bytes()
if hashlib.sha256(raw).hexdigest() != SHA:
    sys.exit("unexpected input file")
lists = defaultdict(lambda: ([], []))
for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
    n = int(float(r["nClicks"]))
    if 3 <= n <= 29:
        lists[n][0].append([float(r[f"ICI{i}"] or 0) for i in range(1, n)])
        lists[n][1].append(r[which])
lists = {n: (np.array(g), names) for n, (g, names) in lists.items()}
count = Counter()


def listed(gaps, old):
    got = lists.get(len(gaps) + 1)
    if got is not None:
        off = np.abs(got[0] - np.array(gaps)).max(axis=1)
        best = int(off.argmin())
        if off[best] < .002 and got[1][best]:
            count["named"] += 1
            return got[1][best]
    count["not in the table"] += 1
    return old + "?"


atexit.register(lambda: print("names:", dict(count)))
sys.path[:0] = [str(here), str(program.parent)]
text = program.read_text(encoding="utf-8")
sys.argv = sys.argv[3:]
if "from agreement_scale import" in text:
    import agreement_scale as home
    old_kind = home.kind
    home.kind = lambda gaps, rule="plan": listed(gaps, old_kind(gaps, rule))
    runpy.run_path(str(program), run_name="__main__")
else:
    main = '\nif __name__ == "__main__":'
    assert text.count(main) == 1 and text.count("\ndef kind(") == 1
    text = text.replace(main, '''
_kind = kind


def kind(g, *rule):
    return _listed(g, _kind(g, *rule))

''' + main)
    exec(compile(text, str(program), "exec"), {"__name__": "__main__", "__file__": str(program), "_listed": listed})
