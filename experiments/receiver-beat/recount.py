"""Quick check from rounded public dates. Optionally read the private tables too."""
import csv
import sys
from collections import defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path
from statistics import mean


def recount():
    lines = (Path(__file__).with_name("result.txt")).read_text(encoding="utf-8").splitlines()
    # Restrict to the evaluation table, before the removal of shared Blake dates.
    header = lines.index("subset n C y Cy H H+C gain")
    end = next(i for i,s in enumerate(lines) if s.startswith("no_shared_Blake"))
    weekly = {}
    daily = {}
    grouped = defaultdict(list)
    for s in lines[header+1:end]:
        key, *data = s.split()
        if key.startswith("week_"):
            weekly[key[5:]] = data
        elif key.isdigit():
            day = datetime.strptime(key, "%Y%m%d")
            monday = datetime.fromordinal(day.toordinal() - day.weekday())
            grouped[monday.strftime("%Y%m%d")].append(data)
            daily[key] = data
    if set(weekly) != set(grouped):
        raise ValueError("Missing week")

    def combine(rows):
        totals = [sum(int(r[i]) for r in rows) for i in range(4)]
        averages = [sum(int(r[0])*float(r[i]) for r in rows)/totals[0] for i in range(4,7)]
        return totals, averages

    for key, rows in grouped.items():
        totals, scores = combine(rows)
        if totals != list(map(int,weekly[key][:4])) or any(
                abs(x-float(y)) > 1.1e-8 for x,y in zip(scores,weekly[key][4:])):
            raise ValueError("Week mismatch " + key)
    (n,c,y,cy),(h,added,gain) = combine(daily.values())
    print(n, "decisions on", len(daily), "dates in", len(weekly), "weeks")
    print(f"on time with cue {cy}/{c}, without cue {y-cy}/{n-c}")
    print(f"H {h:.7f} H+C {added:.7f} gain {gain:+.7f}")
    print(f"equal dates {mean(float(r[-1]) for r in daily.values()):+.7f}")
    ordered = sorted(daily, key=lambda k: (-int(daily[k][0]), k))
    for k in (1,2):
        totals, scores = combine([daily[d] for d in ordered[k:]])
        print("omit", *ordered[:k], "remaining", totals[0], f"gain {scores[-1]:+.7f}")
    print("below +0.001" if gain < .001 else "check other guards")


def examples(folder):
    with (folder/"test.csv").open() as f:
        rows = list(csv.DictReader(f))
    cues = [r for r in rows if r["C"]=="1"]
    for k in ("y","prob_H","prob_C"):
        print("cued mean",k,f"{mean(float(r[k]) for r in cues):.7f}")
    for k in ("prob_H","prob_C"):
        fp = sum(r["y"]=="0" and float(r[k])>=.5 for r in rows)
        fn = sum(r["y"]=="1" and float(r[k])<.5 for r in rows)
        print(k,"false positive",fp,"false negative",fn)
    flips = defaultdict(list)
    for r in cues:
        if (float(r["prob_H"])>=.5) != (float(r["prob_C"])>=.5):
            flips[r["unit"],r["stamp"],r["seed"]].append(r)
    print("Opposite outcomes among cued changes sharing a B seed")
    for group in flips.values():
        for r,s in combinations(group,2):
            if r["y"] != s["y"]:
                for x in (r,s):
                    print(*(x[k] for k in ("unit","stamp","seed","anchor","arow","next_row",
                                            "b","p","a","gap","prob_H","prob_C","outcome")))
    with (folder/"audit.csv").open() as f:
        audit = list(csv.DictReader(f))
    for cue in ("0","1"):
        cases = [r for r in audit if r["C"]==cue]
        for unit in sorted({r["unit"] for r in cases}):
            a = [r for r in cases if r["unit"]==unit]
            print(unit,"C",cue,"n, links, anchor, first, before, after",len(a),
                  *(sum(int(r[k]) for r in a) for k in ("linked","anchor_seen","first","before","after")))
    both = [r for r in audit if int(r["first"]) and int(r["wa"])]
    print("both witness peaks",len(both),"projected close",sum(int(r["projected_close"]) for r in both),
          "reversals",sum(int(r["reverse"]) for r in both))
    print("projected close, anchor A-row witness-B witness-A B-minus-A samples projected / at witness")
    for r in both:
        if int(r["projected_close"]):
            diff = int(r["b"])+int(r["p"])+int(r["residual"])-int(r["a"])
            print(*(r[k] for k in ("anchor","arow","wrow","w_arow")),
                  diff, diff+int(r["lag"])-int(r["lag_a"])-int(r["a_error"]))


if __name__ == "__main__":
    recount()
    if len(sys.argv)>1:
        examples(Path(sys.argv[1]))
