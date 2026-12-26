"""Independent chronological and decimal-time recount of the T-1443 extension."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output

SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ATTACH = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
DEPLOY = "experiments/behaviour-labels/deployments.csv"
BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
FORMS = {"1+1+3", "5R1", "4R2", "10i", "5R2"}
RESULTS = ("H", "M", "P", "neither")
EXCLUSIONS = (
    "cue outside P date and bout",
    "fewer than three earlier wearer marks",
    "earlier wearer mark fails integrity screen",
    "a candidate or history mark is outside five forms",
    "no older majority",
    "fewer than three distinct destinations",
    "cue onset tied",
)


def read_table(raw, expected):
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Input does not match pinned SHA-256 digest")
    return csv.DictReader(raw.decode("utf-8-sig").splitlines())


def ticks(text):
    return Decimal(text) * 1000000


def same_click_pattern(a, b):
    return len(a["gap"]) == len(b["gap"]) and a["nClicks"] == b["nClicks"] and max(
        (abs(u - v) for u, v in zip(a["gap"], b["gap"])), default=0
    ) <= 2000


def input_rows(path):
    for number, row in enumerate(read_table(path.read_bytes(), SOURCE), 2):
        if row["Tag"] in ("sw114a", "sw133b") or row["Focal"] not in ("0.0", "1.0"):
            continue
        day, month, year = row["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
        row["day"] = f"{year}-{month}-{day}"
        row["start"] = ticks(row["TsTo"])
        row["end"] = row["start"] + ticks(row["Duration"])
        row["gap"] = [ticks(row[f"ICI{i}"]) for i in range(1, min(41, int(row["nClicks"])))]
        row["line"] = number
        yield row


def load_on_whale():
    root = Path(__file__).resolve().parents[2]
    path = root / DEPLOY
    raw = path.read_bytes() if path.is_file() else check_output(
        ("git", "show", BASE + ":" + DEPLOY), cwd=root
    )
    return {d["tag"]: (ticks(d["on_whale_s"]), ticks(d["off_whale_s"]))
            for d in read_table(raw, ATTACH)}


def connected_groups(all_marks):
    # Repeated contraction of intersecting attribute sets.
    sets = defaultdict(set)
    for row in all_marks:
        name = row["Tag"]
        sets[name].update((name, row["day"]))
        if row["Focal"] == "1.0" and row["IDN"] not in ("", "0", "9999"):
            sets[name].add("wearer " + row["IDN"])
    components = list(sets.values())
    while True:
        for i, j in combinations(range(len(components)), 2):
            if components[i] & components[j]:
                components[i].update(components.pop(j))
                break
        else:
            break
    return {tag: min(component & sets.keys()) for component in components
            for tag in component & sets.keys()}


def recount(source):
    limits = load_on_whale()
    rows = list(input_rows(source))
    allowed_dates = {
        "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
        "2015-03-26", "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10",
        "2016-04-12", "2016-04-24", "2016-05-12", "2016-05-13",
    }
    if {r["day"] for r in rows} - allowed_dates:
        raise ValueError("Unregistered encounter")
    group_by_tag = connected_groups(rows)
    tallies, excluded, guards, parent_groups = Counter(), Counter(), Counter(), set()
    corrected_dates, corrected_groups = Counter(), Counter()
    date_hits, group_hits = defaultdict(Counter), defaultdict(Counter)
    overlap_hits, same_bout_hits, decoy_hits = Counter(), Counter(), Counter()
    confirmed, cases = {}, {}
    for tag, group in sorted(group_by_tag.items()):
        chronology = sorted((r for r in rows if r["Tag"] == tag), key=lambda r: r["start"])
        other_marks = [r for r in chronology if r["Focal"] == "0.0"]
        wearer_marks = [r for r in chronology if r["Focal"] == "1.0"]

        def on_whale(mark):
            key = "sw" + mark["day"][2:4] + "_" + tag[2:]
            on, off = limits.get(key, (Decimal("Infinity"), Decimal("-Infinity")))
            return on <= mark["start"] and mark["end"] <= off

        def two_wearers(mark):
            return any(o["Focal"] == "1.0" and o["day"] == mark["day"] and o["Tag"] != tag
                       and same_click_pattern(o, mark) for o in rows)

        def wearer_copy(cue):
            return any(abs(w["start"] - cue["start"]) <= 2000000
                       and same_click_pattern(w, cue) for w in wearer_marks)

        history, pending = [], []
        for x in chronology:
            if x["Focal"] == "0.0":
                pending.append(x)
                continue
            if not history:
                history.append(x)
                pending.clear()
                continue
            p, old = history[-1], history[-4:-1]
            history.append(x)
            possible = [r for r in reversed(pending)
                        if r["start"] > p["end"] and r["end"] <= x["start"] - 500000]
            pending.clear()
            if not 1000000 <= x["start"] - p["end"] <= 20000000 or not possible:
                continue
            if any(r["start"] < x["start"] and x["start"] - 500000 < r["end"] for r in other_marks):
                continue
            h = possible[0]
            p_form, h_form, x_form = (r["guy_coda_type"] for r in (p, h, x))
            if not (p_form and h_form and x_form):
                continue
            locator = (p["line"], h["line"], x["line"])
            tallies["unadjusted"] += 1
            bad = [reason for reject, reason in (
                (not on_whale(p) or not on_whale(x), "attachment"),
                (two_wearers(p) or two_wearers(x), "cross-tag wearer twin"),
                (wearer_copy(h), "same-tag wearer twin for H"),
            ) if reject]
            guards.update(bad)
            if bad:
                cases[locator] = bad
                continue
            tallies["corrected"] += 1
            parent_groups.add(group)
            corrected_dates[x["day"]] += 1
            corrected_groups[group] += 1
            p_class = p_form if p_form in FORMS else "other"
            h_class = h_form if h_form in FORMS else "other"
            x_class = x_form if x_form in FORMS else "other"
            if h_class != p_class:
                tallies["parent H!=P"] += 1
                tallies["parent matches H when H!=P"] += x_class == h_class

            def co_bout(r):
                return (r["day"], r["Bout"]) == (p["day"], p["Bout"]) and bool(p["Bout"])

            def untied(r):
                return sum(o["start"] == r["start"] for o in other_marks) == 1

            old_forms = [row["guy_coda_type"] for row in old]
            majorities = [form for form in set(old_forms) if old_forms.count(form) >= 2]
            if not co_bout(h):
                skip = 0
            elif len(old) < 3:
                skip = 1
            elif any(not (co_bout(a) and on_whale(a) and not two_wearers(a)
                          and a["start"].is_finite() and a["end"].is_finite()
                          and a["start"] <= a["end"] <= b["start"] and a["start"] < b["start"]
                          and all(g.is_finite() and g > 0 for g in a["gap"]))
                     for a, b in zip(old, old[1:] + [p])):
                skip = 2
            elif {p_form, h_form, *old_forms} - FORMS:
                skip = 3
            elif not majorities:
                skip = 4
            elif len({p_form, h_form, majorities[0]}) < 3:
                skip = 5
            elif not untied(h):
                skip = 6
            else:
                skip = None
            if skip is not None:
                reason = EXCLUSIONS[skip]
                cases[locator] = reason
                excluded[reason] += 1
                continue
            m = majorities[0]
            choice = {h_form: "H", m: "M", p_form: "P"}
            result = choice.get(x_class, "neither")
            cases[locator] = result
            confirmed[locator] = [r["line"] for r in old]
            date_hits[x["day"]][result] += 1
            group_hits[group][result] += 1
            if co_bout(x):
                same_bout_hits[result] += 1
            for r in chronology:
                if r is not h and min(r["end"], h["end"]) > max(r["start"], h["start"]):
                    break
            else:
                overlap_hits[result] += 1
            candidate = next((o for o in reversed(other_marks)
                              if co_bout(o) and o["end"] <= p["start"] - 500000), None)
            if candidate is not None:
                name = candidate["guy_coda_type"]
                if name in FORMS and name not in choice and untied(candidate) and not wearer_copy(candidate):
                    decoy_hits.update({"n": 1, "H": result == "H", "M": result == "M",
                                       "decoy": x_class == name})

    tallies["groups"] = len(parent_groups)
    return {
        "parent": dict(tallies), "parent_guards": dict(guards), "exclusions": dict(excluded),
        "corrected_by_date": {day: corrected_dates[day] for day in sorted(allowed_dates)},
        "corrected_by_group": dict(corrected_groups),
        "total": {key: sum(counter[key] for counter in date_hits.values()) for key in RESULTS},
        "by_date": {day: {key: date_hits[day][key] for key in RESULTS} for day in sorted(allowed_dates)},
        "by_group": {group: {key: counts[key] for key in RESULTS}
                     for group, counts in sorted(group_hits.items())},
        "strict_overlap": {key: overlap_hits[key] for key in RESULTS},
        "same_X_bout": {key: same_bout_hits[key] for key in RESULTS},
        "decoy": {key: decoy_hits[key] for key in ("n", "H", "M", "decoy")},
    }, cases, confirmed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--against", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    report, observed, histories = recount(args.source)
    if args.against:
        parsed = json.loads(args.against.read_text(encoding="utf-8-sig"))
        differences = [key for key in report if report[key] != parsed.get(key)]
        if differences:
            raise ValueError(f"Recount disagrees in {differences}")
    if args.cases:
        expected = {}
        earlier = {}
        for case in json.loads(args.cases.read_text(encoding="utf-8")):
            rows = tuple(case["rows"])
            expected[rows] = case.get("parent_exclusions", case.get("extension_exclusion", case.get("outcome")))
            if "earlier" in case:
                earlier[rows] = case["earlier"]
        if observed != expected or histories != earlier:
            raise ValueError("Recount disagrees on private case classification")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
