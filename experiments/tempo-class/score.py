"""T-1866 and T-2068 again, with only the rhythm class changed. See plan.md.

Imports both old programs unedited. Standard library only (Python 3.11+).
    python3 -I experiments/tempo-class/score.py S01.csv S19A.csv > output.txt
"""
import csv
import importlib.util
import statistics
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLASSES = ["mean_middle", "lower_middle", "upper_middle", "click_count", "listed_type",
           "listed_5R_as_one"]  # the last one was added after the first five were seen
MIDDLE = {"mean_middle": statistics.median, "lower_middle": statistics.median_low,
          "upper_middle": statistics.median_high}
FIVE_R = ("5R1", "5R2", "5R3")


def load(folder):
    spec = importlib.util.spec_from_file_location(folder.replace("-", "_"), HERE.parent / folder / "score.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.make_kind = lambda nc, gaps: tuple(gaps)  # keep the gaps, the class is set below
    return mod


def listed_types(s19a):
    """(tag, click count) -> [(gaps, type)] in file order."""
    out = defaultdict(list)
    with open(s19a, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            n = int(float(r["nClicks"]))
            if n <= 41:  # the table has 40 gap columns
                gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, n)]
                out[r["Tag"].strip().lower(), n].append((gaps, r["guy_coda_type"].strip()))
    return out


def add_types(rows, types):
    for r in rows:
        r["gaps"] = r["kind"]
        n = len(r["gaps"]) + 1
        # T-1866 keeps no tag for S01: it is the start of the file name
        tag = (r.get("tag") or r["ep"].split("_")[0][:6]).lower()
        near = [(max(abs(a - b) for a, b in zip(r["gaps"], g)), t) for g, t in types[tag, n]]
        best = min(near, key=lambda x: x[0], default=(1, ""))
        r["type"] = best[1] if best[0] <= 0.002 else "?"


def set_class(rows, name):
    for r in rows:
        n = len(r["gaps"]) + 1
        if name == "click_count":
            r["kind"] = (n,)
        elif name.startswith("listed"):
            kind = "5R" if name == "listed_5R_as_one" and r["type"] in FIVE_R else r["type"]
            r["kind"] = (kind, n if kind == "?" else 0)
        else:
            mid = MIDDLE[name](r["gaps"])
            r["kind"] = (n, tuple(g > 1.5 * mid for g in r["gaps"]))


def rows_of(study, table, s01, s19a):
    mod = load(study)
    if study == "tempo-agreement-windows":
        rows = (mod.load_s01_keep_one(s01) if table == "S01" else mod.load_s19a_keep_one(s19a))[0]
    elif table == "S01":
        rows = mod.load_s01(s01)
    elif table == "S01 no tag copies":
        rows = mod.load_s01_cross_tag_dedup(s01)[0]
    else:
        rows = mod.load_s19a(s19a)
    add_types(rows, listed_types(s19a))
    return mod, rows


def shared(rows):
    """How many 1+1+3 and 5R rows sit in one class."""
    by = defaultdict(Counter)
    for r in rows:
        by[r["kind"]][r["type"]] += 1
    fives = lambda c: sum(c[t] for t in FIVE_R)
    most_r = max(by.values(), key=fives)
    most_l = max(by.values(), key=lambda c: c["1+1+3"])
    return {"rows": len(rows), "no_type": sum(c["?"] for c in by.values()),
            "all_113": sum(c["1+1+3"] for c in by.values()), "all_5R": sum(fives(c) for c in by.values()),
            "R_113": most_r["1+1+3"], "R_5R": fives(most_r), "L_113": most_l["1+1+3"], "L_5R": fives(most_l)}


def job(args):
    study, table, name, mode, s01, s19a = args
    mod, rows = rows_of(study, table, Path(s01), Path(s19a))
    set_class(rows, name)
    if study == "tempo-agreement-windows":
        return {**mod.analyze_corpus(table, rows, {}), "shared": shared(rows)}
    return mod.evaluate(rows, mode)


def rule_1866(main, same):
    lodo = min(main["lodo_mom"].values())
    if main["step_moment_ci"][0] > 0 and main["p_perm"] < 0.05 and same["step_moment"] > 0 and lodo > 0:
        return "immediate tempo matching"
    if main["step_episode_ci"][0] > 0:
        return "mostly episode/setting"
    return "no convergence/inconclusive"


def main():
    s01, s19a = sys.argv[1:3]
    win, scale = "tempo-agreement-windows", "tempo-agreement-scale"
    jobs = [(win, t, c, "", s01, s19a) for c in CLASSES for t in ("S01", "S19A")]
    jobs += [(scale, t, c, "kind_centered", s01, s19a) for c in CLASSES for t in ("S01", "S01 no tag copies", "S19A")]
    jobs += [(scale, "S01", c, "same_kind_only", s01, s19a) for c in CLASSES]
    with Pool() as pool:
        res = dict(zip([j[:4] for j in jobs], pool.map(job, jobs, chunksize=1)))
    decide = load(win).decide_verdict

    print("T-1866 and T-2068 with other rhythm classes. Added after the results were known.")
    print("\n1. Which rhythms share a class (rows of T-2068)")
    print("class            table | rows, no type | class with most 5R: 1+1+3, 5R | class with most 1+1+3: 1+1+3, 5R |")
    for c in CLASSES:
        for t in ("S01", "S19A"):
            s = res[win, t, c, ""]["shared"]
            word = "mixes" if s["R_113"] >= 0.05 * s["all_113"] else "separates"
            print(f"{c:16s} {t:5s} | {s['rows']}, {s['no_type']} | {s['R_113']} of {s['all_113']}, {s['R_5R']} of {s['all_5R']} | "
                  f"{s['L_113']} of {s['all_113']}, {s['L_5R']} of {s['all_5R']} | {word}")

    print("\n2. T-2068: step, 95% band from drawn days, centred p, mean under the shuffle, days above 0, one day out")
    for c in CLASSES:
        two = [res[win, t, c, ""] for t in ("S01", "S19A")]
        print(f"\n{c}: {decide(*two)}")
        for r in two:
            for k, v in r["contrasts"].items():
                print(f"  {r['corpus']:5s} {k:16s} {v['step']:+.5f} [{v['ci95'][0]:+.5f}, {v['ci95'][1]:+.5f}] "
                      f"p {v['p_perm_centered']:.3f} null {v['null_mean']:+.5f} {v['pos_days']}/{v['days']} "
                      f"[{v['lodo'][0]:+.5f}, {v['lodo'][1]:+.5f}] calls {v['calls']}")

    print("\n3. T-1866: step within 5 s, step from the episode to the rest of the day, share of the first in the whole")
    for c in CLASSES:
        same = res[scale, "S01", c, "same_kind_only"]
        print(f"\n{c}: {rule_1866(res[scale, 'S01', c, 'kind_centered'], same)}")
        for t, r in [(t, res[scale, t, c, "kind_centered"]) for t in ("S01", "S01 no tag copies", "S19A")] + [("S01 pairs of one class", same)]:
            lodo = r["lodo_mom"].values()
            print(f"  {t:22s} {r['step_moment']:+.5f} [{r['step_moment_ci'][0]:+.5f}, {r['step_moment_ci'][1]:+.5f}] "
                  f"p {r['p_perm']:.3f} {r['days_pos_mom']}/{r['days']} [{min(lodo):+.5f}, {max(lodo):+.5f}] calls {r['calls']} | "
                  f"episode {r['step_episode']:+.5f} [{r['step_episode_ci'][0]:+.5f}, {r['step_episode_ci'][1]:+.5f}] "
                  f"share of the moment {r['moment_share']:.3f}")


if __name__ == "__main__":
    main()
