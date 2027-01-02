#!/usr/bin/env python3
"""Post hoc, after the results and a review: split each band by duration; neighbouring first gaps."""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).resolve().parent / "score.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def split(name, rows, cut, above):
    """One side of the cut, as a band of its own. A shuffled coda must stay on the same side."""

    class Side(s.Band):
        def inside(self, head, tail):
            duration = self.g[head, 0] + self.g[tail, 1] + self.g[tail, 2] + self.g[tail, 3]
            return super().inside(head, tail) & ((duration > cut) == above)

    rows = [c for c in rows if (float(c[3][0]) + sum(float(v) for v in c[3][1:]) > cut) == above]
    if not rows:
        return {"codas": 0}
    band = Side(name, [c[0] for c in rows], [c[3] for c in rows])
    e0 = band.score(np.arange(len(rows))[None, :])[2]
    got, _ = s.test(band, np.random.default_rng(s.SEEDS[name]), s.SWEEPS, s.N_NULL)
    return {"codas": len(rows), "dates": len(band.dates), "codas_scored": int(band.size[e0 > 0].sum()),
            **{k: got[k] for k in ("r2", "null_r2_median", "p", "r", "null_r_median", "null_r_p95")}}


def main():
    table, out_path = sys.argv[1], sys.argv[2]
    codas = s.load(Path(table).read_bytes().decode("utf-8-sig"))
    if s.intake(codas) != s.EXPECTED:
        sys.exit("intake differs from the plan")
    out = {}
    for name in ("left", "right"):
        rows = [c for c in codas if c[2] == name]
        median = float(np.median([float(c[3][0]) + sum(float(v) for v in c[3][1:]) for c in rows]))
        out[name] = {"median_duration_s": median}
        for label, cut, above in (("up_to_twice_median", 2 * median, False), ("over_twice_median", 2 * median, True),
                                  ("lower_half", median, False), ("upper_half", median, True)):
            out[name][label] = split(name, rows, cut, above)
        neighbours = {}
        for day in sorted({c[0] for c in rows}):
            x = np.log([float(c[3][0]) for c in rows if c[0] == day])
            if len(x) > 20:
                neighbours[day] = float(np.corrcoef(x[:-1], x[1:])[0, 1])
        out[name]["neighbour_first_gap_r"] = neighbours
    Path(out_path).write_text(json.dumps(s.rounded(out), indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
