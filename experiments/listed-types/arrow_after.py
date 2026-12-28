"""After the result: what carries the direction of T-1751 off Dominica when kinds are the listed types?
Usage: python3 -I experiments/listed-types/arrow_after.py sperm-whale-dialogues.csv retag.csv
Caller numbers are renewed in each conversation (reading "numbers" of both.py). Inputs are checked by SHA-256 there. Needs NumPy."""
import pathlib
import sys
from collections import Counter, defaultdict

import numpy as np

here = pathlib.Path(__file__).resolve().parent
talk, table = sys.argv[1:3]
text = (here / "both.py").read_text(encoding="utf-8")
sys.argv = [str(here / "both.py"), talk, table, "arrow", "numbers"]
space = {"__file__": str(here / "both.py"), "__name__": "head"}
exec(compile(text.split("\nversion = ")[0], "both.py", "exec"), space)
rows, listed = space["cuts"]["renamed"](), space["listed"]["listed"]
second = space["head"](here / "rerun.py", "\natexit.register", ["decision_tree_coda_type", table, "joint_switch.py"])["listed"]
sys.path.insert(0, str(here.parent))
import order_arrow as home  # noqa: E402

old = home.form
home.read = lambda path, which: rows


def blocks(name):
    home.form = name
    return home.dominica(None)


def tell(label, b, runs=4000):
    a = home.Arrow(b)
    x, p, q, _ = a.test(runs, np.random.default_rng(1))
    print(f"{label}: {sum(k[4].sum() for k in a.parts):.0f} unlike neighbors, {50 + 50 * x:.1f}% right, chance up to {50 + 50 * q:.1f}%, p {p:.4f}")


first = blocks(lambda g: listed(g, old(g)))
tell("first list", first)
tell("second list", blocks(lambda g: second(g, old(g))))
tell("only the count of clicks", blocks(lambda g: str(len(g) + 1)))
tell("no call without a listed name", [(g, d, [[k for k in s if not k.endswith("?")] for s in v]) for g, d, v in first])
tell("no NOISE types", [(g, d, [[k for k in s if "NOISE" not in k.upper()] for s in v]) for g, d, v in first])
for k in (1, 2, 4):
    tell(f"without the first {k} calls of each voice", [(g, d, [s[k:] for s in v]) for g, d, v in first])
tell("without the last 2 calls of each voice", [(g, d, [s[:-2] for s in v]) for g, d, v in first])
for d in sorted({b[1] for b in first}):
    tell(f"without {d}", [b for b in first if b[1] != d], 1000)
way = defaultdict(lambda: defaultdict(Counter))
for _, d, v in first:
    for s in v:
        for a, b in zip(s, s[1:]):
            if a != b:
                way[min(a, b), max(a, b)][d][a < b] += 1
print("pairs with 10 or more neighbors on two dates or more: first then second, the other way, dates that lean each way")
for (a, b), t in sorted(way.items(), key=lambda x: -sum(sum(c.values()) for c in x[1].values())):
    n = sum(t.values(), Counter())
    if sum(n.values()) >= 10 and len(t) > 1:
        lean = [np.sign(c[True] - c[False]) for c in t.values()]
        print(f"  {a} > {b}: {n[True]} against {n[False]}, dates {sum(x > 0 for x in lean)} to {sum(x < 0 for x in lean)}, without 2 March {sum(c[True] for d, c in t.items() if d != 'sw061')} against {sum(c[False] for d, c in t.items() if d != 'sw061')}")
