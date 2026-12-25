import hashlib
import sys
from pathlib import Path

import numpy as np
import rdata


def recount(folder):
    path = folder / "Supplementary_data.Rdata"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
    data = rdata.read_rda(path)
    table = data["mtab"]
    complete = table[["depth_first", "fluken", "BUZZ_pres"]].notna().all(axis=1)
    table["ok"] = complete & data["fitBool_baseline"]
    table["movement"] = table.fluken.where(data["fitBool_baseline"])
    expected = {}
    for pair in ("241a 241b", "244a 245a", "255b 255c", "259a 259b"):
        for a, b in (pair.split(), pair.split()[::-1]):
            caller = table[table.ind == "sw19_" + a]
            wearer = table[table.ind == "sw19_" + b]
            renewed = caller.BUZZ_pres.shift().rolling(2).sum() == 0
            eligible = caller[renewed & (caller.ok.rolling(5).sum() == 5)]
            covered = wearer.ok.shift().rolling(5).sum() == 5
            window = wearer.movement.rolling(3)
            ranges = (window.max() - window.min()).shift(-2)
            for br, target in ranges[covered & (wearer.depth_first >= 100)].dropna().items():
                delta = wearer.at[br, "datetime"] - eligible.datetime
                for ar in eligible.index[(delta >= 90) & (delta < 150)]:
                    expected[a, int(ar), b, int(br)] = (int(caller.at[ar, "BUZZ_pres"]), target)
    return expected


observed = {}
errors = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith("case "):
        _, group, a, ar, b, br, cue, stable, y, base, updated, *_ = line.split()
        key = a, int(ar), b, int(br)
        assert key not in observed
        observed[key] = int(cue), float(y)
        errors.setdefault(group, []).append([(float(p) - float(y)) ** 2 for p in (base, updated)])
assert observed == recount(Path(sys.argv[1]))
assert len(observed) == 1482 and sum(v[0] for v in observed.values()) == 120
means = np.mean([np.mean(e, axis=0) for e in errors.values()], axis=0)
np.testing.assert_allclose(means, [3.58438528, 3.58858036], atol=1e-7)
print("Verified", len(observed), "targets and cues", means)
