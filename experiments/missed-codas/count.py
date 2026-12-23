"""Every number on the page that comes from the counts, with the standard library only. No sound or sheets needed."""
import csv, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
REC = [{k: v if k == "recording" else float(v) for k, v in r.items()} for r in csv.DictReader(open(HERE + "/recordings.csv"))]
JUDGED = [r for r in csv.DictReader(open(HERE + "/judging.csv")) for _ in range(int(r["items"]))]
ANS = list(csv.DictReader(open(HERE + "/answers.csv")))
B = ["u25", "25_40", "40_55", "o55"]
for r in REC:
    r["listed"], r["accepted"] = (sum(r[f"{k}_{b}"] for b in B) for k in ("listed", "accepted"))


day = lambda d, rows=REC: [r for r in rows if r["recording"][2:5] == d]


def part(miss, listed, rows):
    m, n = sum(r[miss] for r in rows), sum(r[listed] for r in rows)
    return 100 * m / (m + n)


def share(miss, listed, rows=REC):
    """missing / (listed + missing), and the same for each of the two days."""
    days = ((name, day(d, rows)) for d, name in (("140", "20 May"), ("143", "23 May")))
    days = [f"{name} {part(miss, listed, L):.1f}%" for name, L in days if sum(r[miss] + r[listed] for r in L)]
    return f"{sum(r[miss] for r in rows):.0f} missing, {sum(r[listed] for r in rows):.0f} listed: " \
           f"{part(miss, listed, rows):.1f}% ({', '.join(days)})"


# Two tags on 20 May recorded the same minutes in these files (find.py, two_tags). They are one view of one event.
SAME = {"sw140b_Coda_19": "sw140a_Coda_15", "sw140b_Coda_21": "sw140a_Coda_16"}


def redrawn(draws=20000):
    """Middle 95% when files are drawn again, overlapping ones together. Files of one day are not independent: no error range."""
    units = {}
    for r in REC:
        units.setdefault(SAME.get(r["recording"], r["recording"]), []).append(r)
    units, rng = list(units.values()), random.Random(1)
    v = sorted(part("accepted", "listed", [r for u in rng.choices(units, k=len(units)) for r in u]) for _ in range(draws))
    return f"{len(units)} files or overlapping pairs drawn again: {v[int(.025 * draws)]:.1f} to {v[int(.975 * draws)]:.1f}%"


print(f"recordings {len(REC)}, minutes {sum(r['minutes'] for r in REC):.1f}, 20 May {sum(r['minutes'] for r in day('140')):.1f}")
print("found and accepted      ", share("accepted", "listed"))
print("  only the answer yes   ", share("accepted_yes_only", "listed"))
for d, name in (("140", "20 May"), ("143", "23 May")):
    print(f"  {name}                 {sum(r['accepted'] for r in day(d)):.0f} missing, {sum(r['listed'] for r in day(d)):.0f} listed")
print("  one of each two views ", share("accepted", "listed", [r for r in REC if r["recording"] not in SAME]))
print("  spread between files, not an error range:", redrawn())
print("divided by finder recall", share("accepted_over_recall", "listed"))
for b, name in zip(B, ("under 25 dB", "25 to 40 dB", "40 to 55 dB", "over 55 dB")):
    print(f"  {name:22s}", share("accepted_" + b, "listed_" + b))
three = ("sw140b_Coda_27", "sw140b_Coda_28", "sw140b_Coda_36")
n = sum(r["accepted"] for r in REC)
print(f"in three recordings      {sum(r['accepted'] for r in REC if r['recording'] in three):.0f} of {n:.0f}; "
      "without them", share("accepted", "listed", [r for r in REC if r["recording"] not in three]))
used = [r for r in REC if r["wearer_marked"] and r["launch_sheet"]]
print(f"{len(used)} launch sheets that mark the wearer", share("accepted", "listed", used))
print("  the same without sheet 27        ", share("accepted", "listed", [r for r in used if r["recording"] != three[0]]))
print(f"{sum(not r['wearer_marked'] for r in REC)} sheets that do not mark the wearer ", share("accepted", "listed", [r for r in REC if not r["wearer_marked"]]))

# Reversed finds pass the same two rules as true finds: score of 0 or more, and not dropped by the screens.
fair = lambda r: r["screened_out"] == "0" and not (r["kind"] == "reversed find" and r["score"] == "under 0")
print("\nsecond judge, blind: items, yes or probable, yes")
for k in ("listed", "find", "near miss", "reversed find", "empty"):
    for d in ("20 May", "23 May"):
        L = [r for r in JUDGED if r["kind"] == k and r["day"] == d and fair(r)]
        print(f"  {k:14s}{d}  {len(L):3d} {sum(r['second_judge'] != 'n' for r in L):3d} {sum(r['second_judge'] == 'y' for r in L):3d}")
R = [r for r in JUDGED if r["kind"] == "reversed find"]
for name, L in (("score under 0", [r for r in R if r["score"] == "under 0"]),
                ("dropped by the screens", [r for r in R if r["score"] != "under 0" and r["screened_out"] == "1"])):
    print(f"  reversed, left out, {name}: accepted {sum(r['second_judge'] != 'n' for r in L)} of {len(L)}")
F = [r for r in R if fair(r)]
for v, name in (("1", "on an accepted coda"), ("0", "elsewhere")):
    L = [r for r in F if r["on_accepted_coda"] == v]
    print(f"  reversed finds {name}: accepted {sum(r['second_judge'] != 'n' for r in L)} of {len(L)}")
bad = sum(r["second_judge"] != "n" for r in F if r["on_accepted_coda"] == "0") / sum(r["on_accepted_coda"] == "0" for r in F)
finds, listed = sum(r["finds_judged"] for r in REC), sum(r["listed"] for r in REC)
true = (n - bad * finds) / (1 - bad)
print(f"  share after taking off that error: {100 * true / (true + listed):.1f}%")

print("\ntwo judges on the same items")
for name, L in (("finds", [r for r in JUDGED if r["kind"] == "find"]), ("reversed finds", R), ("all", JUDGED)):
    P = [(r["first_judge"] == "y", r["second_judge"] != "n") for r in L if r["first_judge"]]
    a, x, y = (sum(p == q for p, q in P) / len(P), sum(p for p, _ in P) / len(P), sum(q for _, q in P) / len(P))
    e = x * y + (1 - x) * (1 - y)
    print(f"  {name}: {len(P)}, agree {100 * a:.0f}%, kappa {(a - e) / (1 - e):.2f}")
both = [(p, q) for r in ANS for p, q in zip(r["first_judge"], r["second_judge"]) if p != "-"]
print(f"  finds: both accept {sum(p == 'y' and q != 'n' for p, q in both)}, first only {sum(p == 'y' and q == 'n' for p, q in both)}, "
      f"second only {sum(p == 'n' and q != 'n' for p, q in both)}, neither {sum(p == 'n' and q == 'n' for p, q in both)}")
now, old = ("".join(r[k] for r in ANS) for k in ("second_judge", "second_judge_as_saved"))
print(f"  mistyped answers among the finds {sum(p != q for p, q in zip(now.replace('s', 'p'), old))}, accepted before and after "
      f"{sum(c in 'yp' for c in old) - now.count('s')} and {sum(c in 'yp' for c in now)}, only yes {old.count('y')} and {now.count('y')}")

print("\nif a person accepts k of the finds at 40 dB or louder, share missing among codas at 40 dB or louder")
loud, L = sum(r["accepted_40_55"] + r["accepted_o55"] for r in REC), sum(r["listed_40_55"] + r["listed_o55"] for r in REC)
print("  " + ", ".join(f"{k:.0f}: {100 * k / (k + L):.1f}%" for k in (loud, 40, 27, 10)))
