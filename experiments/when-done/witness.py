"""Rebuild the between-grid challenge directly on the input lists.

The sound-level screen is a descriptive comparison from #2015, not known
caller identification. Only relative aggregate levels are returned here.
"""

import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import transfer


def direct(ref, params, roles, ticks, bank):
    rows = ref.materialize(roles, ticks)
    own = sorted(r["end"] for r in rows if r["focal"] == 1)
    flags = ref.oc.flag_duplicates(rows, ref.may.DATES)
    assert not flags
    waits, why, ctx = ref.oc.build(rows, ref.may.DATES, flags, censor_flags=True)
    g = rows, flags, waits, why, ctx
    x, events, _ = transfer.make(g, {"sw143a": own}, ref.oc, bank, None, True)
    te = transfer.pack(events)

    def score(m, arm, cols):
        return transfer.scores(x[m][:, cols], te, params[m][arm])

    full = score("count", "full", list(range(9)))
    refvals = {
        "own": score("count", "base", list(range(5, 9))),
        "shift": score("count", "shift", list(range(9, 14)) + list(range(5, 9))),
        "hard": score("hard", "full", list(range(9))),
        "pooled": score("pooled", "full", list(range(9))),
    }
    return dict(
        n=len(full),
        overlap=int(why["own overlap"]),
        comparisons={k: float((full - v).mean()) for k, v in refvals.items()},
    )


def inspect(bench, data, private, gaps, weights):
    ref = check.Reference(bench, data, private, {})
    params = weights["all"]["weights"]
    bank = {None: transfer.Estimate(g for d, g, z in transfer.inputs(gaps)["S19A"])}
    out = {}
    for label, code, ms in [
        ("original", ".....", [0, 0, 0, 0, 0]),
        ("grid", "BA..A", [-20, 0, 0, 0, 0]),
        ("interior", "BA..A", [-20, -6, 0, 0, -20]),
        ("without_rejected", "BA...", [-20, -6, 0, 0, 0]),
        ("both_nonwearer", "AA..A", [-20, -6, 0, 0, -20]),
    ]:
        ticks = [i * ref.oc.U // 1000 for i in ms]
        out[label] = direct(ref, params, code, ticks, bank)
    assert out["original"]["overlap"] == out["interior"]["overlap"]
    assert out["grid"]["comparisons"]["shift"] > 0
    assert out["interior"]["comparisons"]["shift"] < 0
    assert out["without_rejected"]["comparisons"]["shift"] > 0
    sys.path.insert(0, str(bench / "experiments" / "missed-codas"))
    import find

    with private.open() as f:
        observed = [
            r
            for r in csv.DictReader(f)
            if r["record"].startswith("sw143a_") and r["review"] != "meta"
        ]
    records = {}
    for name in sorted({r["record"] for r in observed}):
        clip = int(name.split("_")[-1])
        t, _, snr, _, _ = find.clicks(str(data / "S04" / (name + ".flac")))

        def level(xs, require=False):
            ii = [np.argmin(abs(t - x)) for x in xs]
            if require:
                assert all(float(t[i]) == float(v) for i, v in zip(ii, xs))
            return float(20 * np.log10(np.median(snr[ii])))

        own = [
            level(
                [float((v - 10000 * clip * ref.oc.U) / ref.oc.U) for v in r["clicks"]]
            )
            for r in ref.rows
            if r["focal"] == 1 and r["start"] // (10000 * ref.oc.U) == clip
        ]
        levels = [
            level([int(x) / 60000 for x in r["samples"].split()], True) - min(own)
            for r in observed
            if r["record"] == name
        ]
        records[clip] = dict(
            n=len(own),
            candidates=len(levels),
            max_db=max(levels),
            min_db=min(levels),
            within_6db=sum(z >= -6 for z in levels),
        )
        if clip == 2:
            records[clip]["witness_B_db"] = levels[0]
    return dict(scores=out, sound=records)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    for k in ("bench", "data", "private", "gaps", "weights"):
        cli.add_argument(k, type=Path)
    a = cli.parse_args()
    print(
        json.dumps(
            inspect(
                a.bench.resolve(),
                a.data,
                a.private,
                a.gaps,
                json.loads(a.weights.read_text()),
            ),
            indent=2,
            allow_nan=False,
        )
    )
