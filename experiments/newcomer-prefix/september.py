"""Post hoc attribution of weighted error savings to the 9–11 September encounter."""
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / 'newcomer-cutoff')]
from compare import reader, components
from score import COEF, SEPT, load, per_case


def explain(name, terms, mask):
    n, d, zero = np.array(terms).T
    saved = 2*COEF*n - COEF**2*d
    September = np.asarray(mask)
    totals = np.column_stack((n, d, zero, saved))
    part = totals[September].sum(0)
    whole = totals.sum(0)
    print(name, f"{September.sum()}/{len(mask)}", "net saved %.6f / %.6f" % (part[3],whole[3]),
          "shares N D zero saved", *(f"{v:.5f}%" for v in 100*part/whole))
    return part[3], whole[3]


parent = reader()["test"]
for method in ("pooled","early","near"):
    sample = [r for r in parent if r[method]]
    explain(method, components(sample,method)[-1], [r["day"][3:] in SEPT for r in sample])
data = load(Path(sys.argv[1]))
for required in ("H","HF","HR"):
    sample = [k for k in data if set(required) <= data[k].keys()]
    gains = [explain(required+" "+arm, [per_case(data[k], arm)[0][:3] for k in sample],
                     [k[1][:8] in SEPT for k in sample]) for arm in required]
    if len(gains) == 2:
        sep, all_runs = np.subtract(*gains)
        print("loss increase %.6f / %.6f = %.5f%%" % (sep, all_runs, 100*sep/all_runs))
