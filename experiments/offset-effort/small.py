"""Post-plan sensitivity at one recording hour per encounter, see small-plan.md."""
import json
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from design import REGIMES, envelope, save, simulate


def study(job):
    out, model, regime = job
    cal = json.loads((out/"calibration.json").read_text())
    env = envelope(out,cal)
    rows = []
    for hours in range(96, 961, 96):
        for verify in (False, True):
            batch = simulate(cal,env,model,regime,hours,1,verify=verify)
            null, one, two = batch[:3]
            ok = int(one["positive_lo"] >= .80 and null["exclude5_lo"] >= .80
                     and null["outside_truth_hi"] <= .06)
            rows.append(dict(model=model,regime=regime,hours=hours,stage=one["stage"],
                             seed=one["seed"], reps=one["reps"], groups=one["groups50"],
                             encounters=one["encounters50"], episodes=one["episodes50"],
                             detect1=one["positive"], detect1_lo=one["positive_lo"],
                             detect1_hi=one["positive_hi"], detect2_5=two["positive"],
                             exclude=null["exclude5"], false_two=null["outside_truth"],
                             false_hi=null["outside_truth_hi"], passes=ok))
            if verify:
                return rows
            if not ok:
                break
    return rows


if __name__ == "__main__":
    root = Path(sys.argv[1])
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(study, [(root,m,s) for m in ("gaussian","bounded") for s in REGIMES]))
    save(root/"small.csv",sum(results,[]))
