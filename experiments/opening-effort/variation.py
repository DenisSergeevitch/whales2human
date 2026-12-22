"""Post hoc sensitivity to date-specific fits on the observed features."""
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import components, metadata
from simulate import REGIMES, experiment, fit, read, summarize, write


def main(root, out):
    _, data = read(root)
    p = fit(data)
    ids = metadata(root)
    assert all(len(v) == 1 for v in ids.values())
    unit = np.array([ids[r.day][0][0] for r in data])
    held = replace(p, a=p.aug, b=p.hist)
    print("grouping held scores by Unit", components((held.b-p.y)**2-(held.a-p.y)**2, unit))
    rows = []
    for name, groups in (("tag", p.tag), ("unit", unit)):
        for group in sorted(set(groups)):
            sub = fit([d for d, value in zip(data, groups) if value != group])
            rows.append(dict(grouping=name, omit=group, n=len(sub.tag), slope=sub.slope,
                             ideal_history_bound=.25*np.tanh(.25*sub.slope)**2,
                             max_shift=max(abs(sub.diff)), correct_update=sub.mean(sub.a),
                             score=sub.weights()@((sub.hist-sub.y)**2-(sub.aug-sub.y)**2)))
    write(out/"drop-fit.csv", rows)
    # Expected within-date sample variance at the pointwise null on the
    # historical counts, independent labels. Each conditional gain has mean zero.
    for model in (p, held):
        gain = (model.b-p.y)**2-(model.a-p.y)**2
        v = 4*model.diff**2*model.mid*(1-model.mid)
        days = sorted(set(p.tag))
        ss = sum((sum(p.tag == d)-1)*v[p.tag == d].mean() for d in days)
        print("within SD observed and sqrt expected variance at null",
              components(gain, p.tag)["within_sd"], np.sqrt(ss/(len(gain)-len(days))))
    # Sample a different fitted pair of models with each historical template.
    # This is a spread challenge. Prospective design still freezes one model pair.
    for regime, r in enumerate(REGIMES):
        rows = []
        for h in (1, 2, 4):
            grid = [192, 384, 768]
            results = experiment(held, r, h, grid, 12000, [12, regime, h], True)
            rows.extend(summarize(held, r, h, grid, results, True))
        write(out/f"folds-{regime}.csv", rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
