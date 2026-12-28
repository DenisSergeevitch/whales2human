"""Write the slow-click times as read by the T-2258 figure and page readers (the only shared step with recount.py).

python3 -I export.py PAGES Manuscript_mtab_etab.Rd 2019.Rdata p106.svg OUT.json
Per tag: slow-click seconds on the clock of its minute table; for test whales also the end of the drawn curve."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from dev import load  # noqa: E402
from score import test_tables  # noqa: E402

if __name__ == "__main__":
    pages, a, b, svg, out = sys.argv[1:6]
    dev = load(pages, a, b)
    import importlib.util
    spec = importlib.util.spec_from_file_location("t2258_test", os.path.join(HERE, "..", "slow-click-hunt-over", "test.py"))
    m = importlib.util.module_from_spec(spec)
    argv = sys.argv[:]
    sys.argv[:] = [spec.origin, os.path.join(HERE, "..", "slow-click-hunt-over")]
    spec.loader.exec_module(m)
    sys.argv[:] = argv
    import thesis
    test, info = m.tables(svg, a)
    drawn = thesis.read(svg)
    res = {"dev": {w: {"slow": T["slow"].tolist()} for w, T in dev.items()}, "test": {}}
    for w, T in test.items():
        end = float(np.concatenate(drawn[w]["line"])[:, 0].max() - info[w]["shift"])
        res["test"][w] = {"slow": T["slow"].tolist(), "curve_end": end, "gap": list(m.GAP.get(w, ()))}
    json.dump(res, open(out, "w"))
    print({k: len(v) for k, v in res.items()})
