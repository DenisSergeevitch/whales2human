"""Cross-check nearest matches and probabilities from two independent selectors."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

main, audit = map(Path, sys.argv[1:])
for a, b, keys, columns in (
    ("acoustics", "profile", ["anchor", "nearest"], [("personal", "surprise"),
                                                       ("recent", "recent"), ("typical", "historical")]),
    ("calls", "verified", ["anchor", "target"], [("other", "y"), ("base_p", "p_base"),
                                                 ("personal_p", "p_surprise"), ("recent_p", "p_recent")]),
):
    x = pd.read_csv(main / (a + ".csv")).set_index(keys).sort_index()
    y = pd.read_csv(audit / (b + ".csv")).set_index(keys).sort_index()
    pd.testing.assert_index_equal(x.index, y.index)
    print(a, len(x))
    for k, v in columns:
        np.testing.assert_allclose(x[k], y[v], rtol=0, atol=1e-6)
        print(k, abs(x[k] - y[v]).max())
