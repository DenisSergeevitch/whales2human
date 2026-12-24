"""T-1399 post-score timing controls. Arguments as for id_pulse.py."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import runpy

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

with redirect_stdout(io.StringIO()):
    p = runpy.run_path(str(Path(__file__).with_name("id_pulse.py")))
g = p["g"]
days, y = g["days"], g["y"]
features = [g["rhythm"], np.c_[g["rhythm"], p["profile"]]]
folds = [(d, days != d, (days == d) & g["keep"]) for d in g["score_days"]]
assert [sum(test) for _, _, test in folds] == [78, 9, 47, 12, 16, 28]

fixed = [sum(y[test] == "5560") for _, _, test in folds]
print("constant 5560", fixed, np.mean([np.mean(y[test] == "5560") for _, _, test in folds]))
for seed in (None, 1, 2, 3):
    rows = []
    for day, train, test in folds:
        hits = []
        for x in features:
            model = (KNeighborsClassifier(n_neighbors=1) if seed is None else
                     RandomForestClassifier(n_estimators=300, max_features="sqrt",
                                            n_jobs=1, class_weight=None, random_state=seed))
            fit = make_pipeline(StandardScaler(), model).fit(x[train], y[train])
            hits.append(int(sum(fit.predict(x[test]) == y[test])))
        print(day, seed, *hits)
        rows.append(np.array(hits)/sum(test))
    scores = np.array(rows)
    gains = scores[:, 1]-scores[:, 0]
    print("seed", seed, "means", scores.mean(0), "gain", gains.mean(),
          "omit", (gains.sum()-gains)/(len(folds)-1))
