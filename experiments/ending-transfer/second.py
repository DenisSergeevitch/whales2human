"""Second plan: the Dominica forecast on other Caribbean dates, and the procedure learned locally."""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np

import transfer as t
import workbook

SHA_S28V = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
ERAS = ((1981, 1995), (2005, 2012), (2014, 2018), (2019, 2020))


def read_s28v(path):
    if sha256(path.read_bytes()).hexdigest() != SHA_S28V:
        raise SystemExit("Workbook differs from the pinned S28V file")
    rows = workbook.sheets(path)["FULL"]
    head = rows[0]
    at = {name: head.index(name) for name in ("REC", "Year", "Month", "Day", "LocName", "NumClicks")}
    first = head.index("ICI1")
    calls, train_dates, total = [], set(), 0
    for r in rows[1:]:
        r = r + [None] * (len(head) - len(r))
        total += 1
        date = f"{int(r[at['Year']])}-{int(r[at['Month']]):02d}-{int(r[at['Day']]):02d}"
        rec = r[at["REC"]] or ""
        if rec.startswith("sw") and rec[2:6] in t.TAGS:
            train_dates.add(date)
        gaps = t.eligible([t.number(v) for v in r[first:]], int(r[at["NumClicks"]]))
        if gaps:
            year = int(r[at["Year"]])
            era = next((f"{a}-{b}" for a, b in ERAS if a <= year <= b), "other years")
            place = {"DOM": "Dominica", None: "place unknown"}.get(r[at["LocName"]], "other named places")
            calls.append((date, gaps, {"era": era, "place": place, "loc": r[at["LocName"]] or "unknown"}))
    kept = [c for c in calls if c[0] not in train_dates]
    print(f"S28V: {total} rows, {len(calls)} eligible, {len(train_dates)} training dates left out, "
          f"{len(kept)} calls kept")
    return t.table(kept)


def local(target, k=t.K):
    same = target["date"][:, None] == target["date"][None, :]
    r = target["r"]
    return {"local full": t.crps(r[t.nearest(target["x"], target["x"], k, same)], r),
            "local none": t.crps_all(r, r, same),
            "local tempo": t.crps(r[t.nearest(target["span"], target["span"], k, same)], r)}


def decide_tempo(g):
    return "HELD" if g["gain"] >= 2 and g["low"] > 0 and 2 * g["better"] > g["dates"] else "NOT HELD"


def part(score, keep):
    return {k: v[keep] for k, v in score.items()}


def prediction_a(target, train):
    score = t.forecasts(target, train, local=False)
    d = target["date"]
    print(f"\n== A. Dominica forecast on other Caribbean dates: {len(d)} calls on {len(np.unique(d))} dates")
    none, tempo = t.gain(d, score, "full", "none"), t.gain(d, score, "full", "tempo")
    print(t.line("Full against no opening", none))
    print(t.line("Full against tempo", tempo))
    print("DECISION A", t.decide(none, tempo))
    years = np.array([int(x[:4]) for x in d])
    views = [("1. Without 2014 to 2016", (years < 2014) | (years > 2016))]
    views += [(f"2. Era {v}", target["strata"]["era"] == v) for v in sorted(set(target["strata"]["era"]))]
    views += [(f"3. {v}", target["strata"]["place"] == v) for v in sorted(set(target["strata"]["place"]))]
    views += [("6. Without three clicks", target["clicks"] > 3)]
    for label, keep in views:
        n = len(t.by_date(d[keep], score["full"][keep])[0])
        if n < 3:
            print(f"{label}: {int(keep.sum())} calls, {n} dates of 10 calls or more, not scored")
            continue
        for base in ("none", "tempo"):
            print(t.line(f"{label}, {int(keep.sum())} calls, {base}",
                         t.gain(d[keep], part(score, keep), "full", base)))
    moved = dict(target, x=target["x"][np.random.default_rng(t.SEED).permutation(len(d))])
    print(t.line("4. Openings moved, against no opening",
                 t.gain(d, {"full": t.forecasts(moved, train, local=False)["full"], "none": score["none"]},
                        "full", "none", draws=0)))
    for base in ("none", "tempo"):
        a, b = score["full"].mean(), score[base].mean()
        print(f"5. Every call once, {base}: {a:.6f} against {b:.6f} s, gain {100 * (1 - a / b):+.2f}%")


def prediction_b(name, target, planned_none):
    score = local(target)
    d = target["date"]
    print(f"\n== B. Learned on other dates of the same table, {name}: {len(d)} calls on {len(np.unique(d))} dates")
    none = t.gain(d, score, "local full", "local none")
    tempo = t.gain(d, score, "local full", "local tempo")
    print(t.line("Local full against local, no opening" + ("" if planned_none else " (seen before)"), none))
    print(t.line("Local full against local tempo", tempo))
    print("DECISION B", t.decide(none, tempo) if planned_none else decide_tempo(tempo))
    keep = target["clicks"] > 3
    for base in ("local none", "local tempo"):
        print(t.line(f"Without three clicks, {base}",
                     t.gain(d[keep], part(score, keep), "local full", base, draws=0)))
    for base in ("local none", "local tempo"):
        a, b = score["local full"].mean(), score[base].mean()
        print(f"Every call once, {base}: {a:.6f} against {b:.6f} s, gain {100 * (1 - a / b):+.2f}%")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("s19a", "s28v", "s02", "s782m", "s03"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    train = t.read_s19a(args.s19a)
    caribbean = read_s28v(args.s28v)
    prediction_a(caribbean, train)
    prediction_b("S28V Caribbean", caribbean, planned_none=True)
    prediction_b("S02 Pacific", t.read_s02(args.s02), planned_none=False)
    prediction_b("S782M Mediterranean", t.read_s782m(args.s782m), planned_none=False)
    prediction_b("S03 Galápagos 2023, reported only", t.read_s03(args.s03), planned_none=False)


if __name__ == "__main__":
    main()
