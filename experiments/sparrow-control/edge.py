"""After the score: why is T-465 fooled by birds that never met? Guess: it stops watching at the last call of a spell.

  edge.py DIR SETS     DIR as in score.py. Runs T-465 as committed, and once more watching 30 s beyond the last call of a spell
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fast  # noqa: E402
import score as s  # noqa: E402

OLD = "stop, event = min(E + HORIZON, b), False"
NEW = "stop, event = min(E + HORIZON, b + JOIN), False"      # a spell ends when nobody calls for 30 s (JOIN)
text = (s.HERE / "own_cycle.py").read_text()
assert text.count(OLD) == 1
longer = type(sys)("longer")
longer.__file__ = str(s.HERE / "own_cycle.py")
exec(compile(text.replace(OLD, NEW), "own_cycle, longer watch", "exec"), longer.__dict__)
data, n = s.read(sys.argv[1]), int(sys.argv[2])
usual = fast.patch(s.M("own_cycle.py"))
fast.patch(longer)
for kind in ("lonely", "strangers"):
    for name, m in (("as committed", usual), ("30 s longer", longer)):
        s._mods["own_cycle.py"] = m
        s.summary([s.run("T-465", data, kind, i) for i in range(n)], f"{kind}, {name}")
