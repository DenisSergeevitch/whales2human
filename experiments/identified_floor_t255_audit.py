"""Usage: python3 -I experiments/identified_floor_t255_audit.py FLOOR_HOLDING_PY S01_CSV [censor|history]

Post-scoring audit of T-255 (#255). Runs its own floor_holding.py (commit bf5bcc9) unchanged except
for one baseline input. `censor`: before the first other-role coda of a REC, "seconds since" is the
time since the REC's first coda instead of 60, plus a has-prior flag and log elapsed time.
`history`: keep only cues with 30 s of annotation before them. No argument reproduces T-255.
"""

import importlib.util
import math
import sys

path, csv_path, *mode = sys.argv[1:]
spec = importlib.util.spec_from_file_location("floor_holding", path)
t255 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t255)
original_cue = t255.cue

if mode == ["censor"]:
    def baseline(calls, c):
        prior = [o["start"] for o in t255.others_of(calls, c) if o["start"] < c["start"]]
        elapsed = min(60.0, c["start"] - min(o["start"] for o in calls))
        since = min(60.0, c["start"] - max(prior)) if prior else elapsed
        recent = sum(1 for t in prior if t >= c["start"] - 30)
        return ([math.log1p(since), recent, float(bool(prior)), math.log1p(elapsed), math.log(c["dur"])]
                + t255.classes(t255.n_class(c["n"])))
    t255.baseline = baseline
elif mode == ["history"]:
    def cue(calls, c, freq):
        return None if c["start"] - 30 < min(o["start"] for o in calls) else original_cue(calls, c, freq)
    t255.cue = cue
elif mode:
    raise SystemExit(__doc__)

sys.argv = [path, csv_path]
t255.main()
