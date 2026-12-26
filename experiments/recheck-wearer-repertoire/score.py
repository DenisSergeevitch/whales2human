"""Replay the frozen T-1443 three-way wearer-form comparison."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from fractions import Fraction
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess

SOURCE_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ATTACH_HASH = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
ATTACH_PATH = "experiments/behaviour-labels/deployments.csv"
BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
DATES = frozenset("""
2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31
2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 2016-05-12 2016-05-13
""".split())
FORMS = frozenset(("1+1+3", "5R1", "4R2", "10i", "5R2"))
OUTCOMES = ("H", "M", "P", "neither")


def read_pinned(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Pinned input digest mismatch")
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))


@dataclass(frozen=True)
class Mark:
    row: int
    tag: str
    date: str
    bout: str
    wearer: bool
    identity: str
    start: float
    duration: float
    form: str
    count: int
    gaps: tuple

    @property
    def end(self):
        return self.start + self.duration


def marks(source):
    for index, row in enumerate(read_pinned(source.read_bytes(), SOURCE_HASH), 2):
        if row["Tag"] in {"sw133b", "sw114a"} or row["Focal"] not in {"0.0", "1.0"}:
            continue
        day, month, year = row["Date"].split("-")
        date = f"{year}-{ {'מרץ': '03', 'מאי': '05'}.get(month, month) }-{day}"
        if date not in DATES:
            raise ValueError(f"Unregistered date {date}")
        count = int(row["nClicks"])
        yield Mark(index, row["Tag"], date, row["Bout"], row["Focal"] == "1.0",
                   row["IDN"], float(row["TsTo"]), float(row["Duration"]), row["guy_coda_type"],
                   count, tuple(float(row[f"ICI{i}"]) for i in range(1, min(count, 41))))


def attachment():
    path = Path(__file__).resolve().parents[2] / ATTACH_PATH
    data = path.read_bytes() if path.is_file() else subprocess.check_output(
        ["git", "show", f"{BASE}:{ATTACH_PATH}"], cwd=path.parents[2]
    )
    intervals = {}
    for row in read_pinned(data, ATTACH_HASH):
        year, tag = row["tag"][2:].split("_")
        intervals["20" + year, "sw" + tag] = float(row["on_whale_s"]), float(row["off_whale_s"])
    return intervals


def cohorts(rows):
    links = defaultdict(set)
    for mark in rows:
        keys = [mark.date]
        if mark.wearer and mark.identity not in {"", "0", "9999"}:
            keys.append("IDN " + mark.identity)
        for key in keys:
            links[mark.tag].add(key)
            links[key].add(mark.tag)
    groups = {}
    for tag in sorted({mark.tag for mark in rows}):
        if tag in groups:
            continue
        pending, component = [tag], set()
        while pending:
            key = pending.pop()
            if key not in component:
                component.add(key)
                pending.extend(links[key] - component)
        for key in component:
            if key.startswith("sw"):
                groups[key] = tag
    return groups


def twin(a, b):
    return a.count == b.count and all(abs(u - v) <= .002 for u, v in zip(a.gaps, b.gaps))


def attached(mark, limits):
    interval = limits.get((mark.date[:4], mark.tag))
    return interval is not None and interval[0] <= mark.start and mark.end <= interval[1]


def parent(p, x, other):
    if not (1 <= x.start - p.end <= 20):
        return None
    done = [h for h in other if h.start > p.end and h.end <= x.start - .5]
    if not done or any(h.start < x.start and h.end > x.start - .5 for h in other):
        return None
    h = done[-1]
    return h if p.form and h.form and x.form else None


def same_bout(mark, p):
    return mark.date == p.date and mark.bout == p.bout and bool(p.bout)


def overlaps(a, b):
    return min(a.end, b.end) > max(a.start, b.start)


def cue_twin(h, wearer):
    return any(abs(h.start - w.start) <= 2 and twin(h, w) for w in wearer)


def tied(h, other):
    return sum(o.start == h.start for o in other) > 1


def valid_old(a, following, p, limits, double):
    return (same_bout(a, p) and math.isfinite(a.duration) and a.duration >= 0
            and all(math.isfinite(gap) and gap > 0 for gap in a.gaps)
            and a.start < following.start and a.end <= following.start
            and attached(a, limits) and a.row not in double)


def forecasts(p, h, old, limits, double, other):
    if not same_bout(h, p):
        return "cue outside P date and bout", None
    if len(old) != 3:
        return "fewer than three earlier wearer marks", None
    if not all(valid_old(a, b, p, limits, double) for a, b in zip(old, old[1:] + [p])):
        return "earlier wearer mark fails integrity screen", None
    if any(mark.form not in FORMS for mark in [p, h, *old]):
        return "a candidate or history mark is outside five forms", None
    m, count = Counter(mark.form for mark in old).most_common(1)[0]
    if count < 2:
        return "no older majority", None
    if len({p.form, h.form, m}) != 3:
        return "fewer than three distinct destinations", None
    if tied(h, other):
        return "cue onset tied", None
    return None, {"H": h.form, "M": m, "P": p.form}


def class_of(mark):
    return mark.form if mark.form in FORMS else "other"


def at_onset(p, h, old, limits, double, recording, onset):
    audible_marks = [o for o in recording if not o.wearer and o.start <= onset]
    return forecasts(p, h, old, limits, double, audible_marks)


def tally(items):
    counts = Counter(items)
    return {key: counts[key] for key in OUTCOMES}


def contrast(counts):
    return counts["H"] - counts["M"]


def run(rows, limits):
    by_tag, by_date_count = defaultdict(list), defaultdict(list)
    for mark in rows:
        by_tag[mark.tag].append(mark)
        if mark.wearer:
            by_date_count[mark.date, mark.count].append(mark)
    group_for = cohorts(rows)
    double = {mark.row for same_date in by_date_count.values() for mark in same_date
              if any(mark.tag != other.tag and twin(mark, other) for other in same_date)}
    counts, guards, exclusions = Counter(), Counter(), Counter()
    corrected_dates = Counter()
    cases, by_date, by_group, strict, same_x = [], defaultdict(list), defaultdict(list), [], []
    decoy = Counter()
    for tag, available in sorted(by_tag.items()):
        ordered = sorted(available, key=lambda mark: (mark.start, mark.row))
        wearer = [mark for mark in ordered if mark.wearer]
        other = [mark for mark in ordered if not mark.wearer]
        for i, (p, x) in enumerate(zip(wearer, wearer[1:])):
            h = parent(p, x, other)
            if h is None:
                continue
            counts["unadjusted"] += 1
            reasons = []
            if not attached(p, limits) or not attached(x, limits):
                reasons.append("attachment")
            if p.row in double or x.row in double:
                reasons.append("cross-tag wearer twin")
            if cue_twin(h, wearer):
                reasons.append("same-tag wearer twin for H")
            guards.update(reasons)
            case = {"rows": [p.row, h.row, x.row], "date": x.date, "group": group_for[tag]}
            cases.append(case)
            if reasons:
                case.update(parent_exclusions=reasons)
                continue
            counts["corrected"] += 1
            counts[f"group {group_for[tag]}"] += 1
            corrected_dates[x.date] += 1
            if class_of(p) != class_of(h):
                counts["parent H!=P"] += 1
                counts["parent matches H when H!=P"] += class_of(h) == class_of(x)
            old = wearer[max(0, i - 3):i]
            why, choice = forecasts(p, h, old, limits, double, other)
            # The corrected cohort is held fixed. Delete the later marks, then
            # insert a changed X and a corrupted later nonwearer mark.
            past = [o for o in ordered if o.start < x.start]
            future = replace(h, start=x.start + .001, form="changed")
            onsets = [o for o in ordered if o.start == x.start and o.row != x.row]
            for alt in (past + onsets, past + onsets + [replace(x, form="changed"), future]):
                if at_onset(p, h, old, limits, double, alt, x.start) != (why, choice):
                    raise ValueError("Forecast depends on later marks")
            if why:
                exclusions[why] += 1
                case.update(extension_exclusion=why)
                continue
            outcome = next((key for key, form in choice.items() if form == class_of(x)), "neither")
            case.update(outcome=outcome, forms=choice, earlier=[e.row for e in old])
            by_date[x.date].append(outcome)
            by_group[group_for[tag]].append(outcome)
            if not any(o.row != h.row and overlaps(o, h) for o in ordered):
                strict.append(outcome)
            if same_bout(x, p):
                same_x.append(outcome)
            older_cues = [o for o in other if same_bout(o, p) and o.end <= p.start - .5]
            if older_cues:
                d = older_cues[-1]
                if d.form in FORMS - set(choice.values()) and not tied(d, other) and not cue_twin(d, wearer):
                    decoy.update({"n": 1, "H": outcome == "H", "M": outcome == "M",
                                  "decoy": class_of(x) == d.form})
    parent_counts = {k: counts[k] for k in ("unadjusted", "corrected", "parent H!=P",
                                               "parent matches H when H!=P")}
    parent_counts["groups"] = sum(k.startswith("group ") for k in counts)
    if tuple(parent_counts.values()) != (155, 145, 65, 10, 8):
        raise ValueError(f"Parent reconstruction disagrees: {parent_counts}")
    dates = {date: tally(by_date[date]) for date in sorted(DATES)}
    groups = {group: tally(labels) for group, labels in sorted(by_group.items())}
    total = tally(label for labels in by_group.values() for label in labels)
    n = sum(total.values())
    drop = {group: contrast(total) - contrast(ct) for group, ct in groups.items()}
    equal = sum((Fraction(contrast(ct), sum(ct.values())) for ct in groups.values()), Fraction())
    equal = equal / len(groups) if groups else None
    hit_groups = sum(ct["H"] + ct["M"] > 0 for ct in groups.values())
    verdict = "feasibility only"
    if n >= 12 and len(groups) >= 3 and total["H"] + total["M"] >= 6 and hit_groups >= 3:
        sign = contrast(total)
        if sign * equal > 0 and all(sign * remaining > 0 for remaining in drop.values()):
            verdict = "directional lead for H" if sign > 0 else "directional lead for M"
        else:
            verdict = "unresolved"
    return {"parent": parent_counts, "parent_guards": dict(guards), "exclusions": dict(exclusions),
            "corrected_by_date": {date: corrected_dates[date] for date in sorted(DATES)},
            "corrected_by_group": {key[6:]: counts[key] for key in sorted(counts) if key.startswith("group ")},
            "total": total, "by_date": dates, "by_group": groups, "drop_group_net_H_minus_M": drop,
            "equal_group_H_minus_M": str(equal) if equal is not None else None,
            "strict_overlap": tally(strict), "same_X_bout": tally(same_x),
            "decoy": {key: decoy[key] for key in ("n", "H", "M", "decoy")},
            "verdict": verdict}, cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    report, cases = run(list(marks(args.source)), attachment())
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.private_cases:
        args.private_cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
