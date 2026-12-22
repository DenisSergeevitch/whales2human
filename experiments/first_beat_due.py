"""Descriptive split after matching. Never replace a pair that fails an audit."""
import csv
from pathlib import Path
import sys
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent.resolve()))
import first_beat as fb  # noqa: E402

D, O = map(Path, sys.argv[1:])
blocks, marks = fb.load(D)
events = {z.uid: z for block in blocks.values() for z in block}
rows = []
with (O / "matched-ns.csv").open() as f:
    for r in csv.DictReader(f):
        a, b, y = [events[int(r[k])] for k in ("uid", "target", "control")]
        block = blocks[a.tag, a.rec]
        times = marks[a.tag]
        case, one = fb.trial(block, a.t, a, times, {})
        ctrl, two = fb.trial(block, y.t - int(r["shadow"]), None, times, {})
        assert one == two == "scored" and case["next_id"] == b.uid and ctrl["next_id"] == y.uid
        assert (case["due"] <= .25) == (ctrl["due"] <= .25)
        clean = not any(z["prior_ambiguous"] or z["ongoing"] for z in (case, ctrl))
        credit = not any(z["disputed"] or z["bad_train"] for z in (case, ctrl))
        separate = all(fb.number(times, t, 2_000_000) == 1 for train in (a, b, y) for t in train.marks)
        rows.append(dict(uid=a.uid, day=a.day, due=int(case["due"] <= .25),
                         real=case["soon"], control=ctrl["soon"], clear=clean,
                         strict=clean and credit and separate))
df = pd.DataFrame(rows)
assert len(df) == 132 and df.real.sum() == 13 and df.control.sum() == 5
df.to_csv(O / "due.csv", index=False)
for name, data in [("all", df), ("clear", df[df.clear]), ("strict", df[df.strict])]:
    print(name)
    for keys in [["due"], ["due", "day"]]:
        print(data.groupby(keys).agg(n=("uid", "size"), real=("real", "sum"), control=("control", "sum")))
