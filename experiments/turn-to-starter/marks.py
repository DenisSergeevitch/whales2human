"""Every beginning of BLE2018-384 with a mark: a faint train before it or not. From the results of gate.py, beside.py and other.py and the single clicks of T-2986, no sound needed. Run from the root of the repository

    python3 marks.py CLICKS OUT.csv
    python3 marks.py chance            from results/marks.csv alone: how easy was it to foretell less than 35% for the rule without the sound?"""
import csv, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).parent)]
from gate import LIMIT, NAME, SPOT, rows, unit
from tracks import angle, recordings

HERE = pathlib.Path(__file__).parent
found = lambda r: float(r["score"]) >= LIMIT and float(r["off"]) <= SPOT
key = lambda r: (r["recording"], round(float(r["begin"]), 2))
known = {key(r): r for r in rows(HERE / "begin.csv.gz") if r["recorder"] == NAME}


def chance(times=20000):
    rng, R = np.random.default_rng(35), [r for r in rows(HERE / "results/marks.csv") if r["weeks"] == "odd" and float(r["loud"]) >= 18]
    for name, column in (("round the first click", "clicks_before_first"), ("round the mean direction", "clicks_before")):
        x = np.array([r["faint_train_before"] == "yes" for r in R if r[column] == "0"])
        print(f"odd weeks, no click before {name}, 18 dB or louder: {len(x)}, a faint train before {x.mean():.0%}. Drawn again {times} times: less than 35% in {np.mean(rng.choice(x, (times, len(x))).mean(1) < .35):.1%}")


if __name__ == "__main__":
    if sys.argv[1] == "chance": sys.exit(chance())
    T, C = [], {n: (t, u) for n, t, u, *_ in recordings(pathlib.Path(sys.argv[1]), NAME)}
    for half in ("odd", "even"):
        noise = {key(r): int(r["noisy_s"]) >= 10 for r in rows(HERE / f"results/{half}/beside.csv.gz")}; rhythm = {key(r): r["rhythm"] for r in rows(HERE / f"results/{half}/rhythm.csv.gz")}
        for r in rows(HERE / f"results/{half}/beginnings.csv.gz"):
            if r["turned"] != "0": continue
            k = known[key(r)]; b = float(k["begin"]); t, u = C[k["recording"]]; q = (t >= b - 60.005) & (t < b - .005)          # the time is rounded to 0.01 s, the first click itself does not count
            T.append({"recording": r["recording"], "weeks": half, **{c: k[c] for c in ("begin", "bearing", "height", "pace", "loud", "listeners")}, "clicks_before": int((angle(u[q], unit(float(k["bearing"]), float(k["height"]))) < 6).sum()), "clicks_before_first": int(k["before60"]), "clicks_60_to_120": int(k["before120"]) - int(k["before60"]) if int(k["before120"]) >= 0 else "", "after_noise": "yes" if noise[key(r)] else "no",
                      "faint_train_before": "yes" if found(r) else "no", "score": r["score"], "degrees_off": r["off"], "rhythm_goes_on": {"1": "yes", "0": "unclear", "-1": "no", "": ""}[rhythm[key(r)]]})
    T.sort(key=lambda r: (r["recording"], float(r["begin"])))
    with open(sys.argv[2], "w", newline="") as f: w = csv.DictWriter(f, T[0], lineterminator="\n"); w.writeheader(); w.writerows(T)
    say = lambda name, R: print(f"{name}: {len(R)}, a faint train before {sum(r['faint_train_before'] == 'yes' for r in R)}")
    for half in ("odd", "even"):
        R = [r for r in T if r["weeks"] == half]; say(f"{half} weeks", R); say("   more than 3 clicks before, round the mean direction", [r for r in R if r["clicks_before"] > 3]); say("   no click before", [r for r in R if r["clicks_before"] == 0]); say("   nothing found, no click before, not after a noise, 18 dB or louder", [r for r in R if r["faint_train_before"] == "no" and r["clicks_before"] == 0 and r["after_noise"] == "no" and float(r["loud"]) >= 18])
        say("   nothing found, at most 3 clicks before, not after a noise, 13.8 dB or louder", [r for r in R if r["faint_train_before"] == "no" and r["clicks_before"] <= 3 and r["after_noise"] == "no" and float(r["loud"]) >= 13.8])
        say("   the rule without the sound, no click before round the first click, 18 dB or louder", [r for r in R if r["clicks_before_first"] == 0 and float(r["loud"]) >= 18]); say("   the same round the mean direction", [r for r in R if r["clicks_before"] == 0 and float(r["loud"]) >= 18])
        say("   with a followed whale nearby", [r for r in R if int(r["listeners"]) > 0]); say("   without one", [r for r in R if int(r["listeners"]) == 0])
    U = [r for r in T if r["faint_train_before"] == "no" and r["after_noise"] == "no" and r["clicks_before"] <= 3 and float(r["loud"]) >= 18]; k = [r["clicks_60_to_120"] for r in U if r["clicks_60_to_120"] != ""]
    print(f"nothing found, at most 3 clicks before, not after a noise, 18 dB or louder: {len(U)}. 60 to 120 s before: {sum(q <= 3 for q in k)} with at most 3 clicks, {sum(q > 3 for q in k)} with 4 or more, {sum(q >= 10 for q in k)} of them with 10 or more, {len(U) - len(k)} not recorded")
    print("rhythm_goes_on:", {v or "empty": sum(r["rhythm_goes_on"] == v for r in T) for v in ("yes", "unclear", "no", "")})
