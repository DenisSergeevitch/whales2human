"""Prespecified follow-up. The original run.py defaults remain unchanged."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import variants, ident, limits, METHODS, detect, decode, validate, evaluate, audit


POLICIES = ("original", "wide", "masked")


def main():
    totals = {(m, p): {} for m in METHODS for p in POLICIES}
    for seed in range(781300, 781364):
        cache = {}
        for case, (audio, truth) in variants(seed).items():
            uid = ident(audio)
            audio.flags.writeable = False
            for name in METHODS:
                if (uid, name) not in cache:
                    peaks = detect(name, audio)
                    cache[uid, name] = {p: decode(audio, peaks, p) for p in POLICIES}
                for policy, pred in cache[uid, name].items():
                    validate(pred, audio.shape[1])
                    s = evaluate(truth, pred)
                    audit(truth, pred, s)
                    totals[name, policy].setdefault(case, Counter()).update(s)
    print("64 new pairs, 781300..781363. Each cell: successes/records with false alerts.")
    print("method policy", *totals[METHODS[0], POLICIES[0]])
    for (name, policy), rows in totals.items():
        print(name, policy, *(f"{s['success']}/{s['false_alerts']}" for s in rows.values()))
        if policy == "masked":
            g = limits({"busy": rows["gap"], "busy_null": rows["natural"]}, 64)
            print(f"  gap recovery lower={g['lower_recovery']:.6f} "
                  f"natural false upper={g['upper_false']:.6f}",
                  "PASS" if g["passed"] else "FAIL")


if __name__ == "__main__":
    main()
