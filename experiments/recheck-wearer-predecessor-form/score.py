"""Score the frozen predecessor-conditioned form comparison."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from fractions import Fraction
import hashlib
from io import StringIO
import json
from math import isfinite
from pathlib import Path
import subprocess

BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
ATTACHMENT = "experiments/behaviour-labels/deployments.csv"
DATES = """2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26
2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24
2016-05-12 2016-05-13""".split()
TYPES = {"1+1+3", "5R1", "4R2", "10i", "5R2"}
CANDIDATES = ("M", "U", "H", "P")
EXPECTED = (155, 145, 8, 65, 10)


def verified_csv(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Pinned input digest mismatch")
    return csv.DictReader(StringIO(data.decode("utf-8-sig"), newline=""))


@dataclass(frozen=True)
class Mark:
    row: int
    tag: str
    date: str
    rec: str
    bout: str
    form: str
    start: float
    duration: float
    count: int
    gaps: tuple
    focal: bool
    identity: str

    @property
    def end(self):
        return self.start + self.duration

    @property
    def section(self):
        return self.date, self.bout, self.rec

    @property
    def quality(self):
        return (self.count >= 2 and self.form in TYPES and isfinite(self.start)
                and isfinite(self.duration) and self.duration >= 0
                and all(isfinite(gap) and gap > 0 for gap in self.gaps))


def inputs(source):
    marks = []
    for i, r in enumerate(verified_csv(source.read_bytes(),
                         "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"), 2):
        if r["Tag"] in {"sw133b", "sw114a"} or r["Focal"] not in {"0.0", "1.0"}:
            continue
        day, month, year = r["Date"].split("-")
        date = "-".join((year, {"מרץ": "03", "מאי": "05"}.get(month, month), day))
        if date not in DATES:
            raise ValueError(f"Unregistered date {date}")
        count = int(r["nClicks"])
        marks.append(Mark(i, r["Tag"], date, r["REC"], r["Bout"], r["guy_coda_type"],
                          float(r["TsTo"]), float(r["Duration"]), count,
                          tuple(float(r[f"ICI{j}"]) for j in range(1, min(count, 41))),
                          r["Focal"] == "1.0", r["IDN"]))
    root = Path(__file__).resolve().parents[2]
    table = subprocess.check_output(["git", "show", f"{BASE}:{ATTACHMENT}"], cwd=root)
    bounds = {}
    for r in verified_csv(table, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"):
        year, tag = r["tag"][2:].split("_")
        bounds["20" + year, "sw" + tag] = float(r["on_whale_s"]), float(r["off_whale_s"])
    return marks, bounds


def attached(mark, bounds):
    lo, hi = bounds.get((mark.date[:4], mark.tag), (float("inf"), -float("inf")))
    return lo <= mark.start and mark.end <= hi


def twin(a, b):
    return a.count == b.count and all(abs(i - j) <= .002 for i, j in zip(a.gaps, b.gaps))


def local_twin(mark, wearer):
    return any(abs(mark.start - a.start) <= 2 and twin(mark, a) for a in wearer)


def overlap(a, b):
    return min(a.end, b.end) > max(a.start, b.start)


def group_tags(marks):
    groups = {m.tag: m.tag for m in marks}
    anchors = {}
    for m in marks:
        keys = [("date", m.date)]
        if m.focal and m.identity not in {"", "0", "9999"}:
            keys.append(("identity", m.identity))
        for key in keys:
            first = anchors.setdefault(key, m.tag)
            a, b = groups[m.tag], groups[first]
            if a != b:
                groups = {tag: min(a, b) if group in (a, b) else group
                          for tag, group in groups.items()}
    return groups


def historical(p, old, bounds):
    rejected = Counter()
    kept = []
    times = Counter(m.start for m in old)
    for a, b in zip(old, old[1:]):
        if a.date != p.date or b.date != p.date or a.section != b.section or not a.rec or not a.bout:
            rejected["history_section"] += 1
        elif not (a.start < b.start and 1 <= b.start - a.end <= 20 and b.end <= p.start):
            rejected["history_time"] += 1
        elif not a.quality or not b.quality:
            rejected["history_quality"] += 1
        elif not (attached(a, bounds) and attached(b, bounds)):
            rejected["history_attachment"] += 1
        elif times[a.start] != 1 or times[b.start] != 1:
            rejected["history_tie"] += 1
        else:
            kept.append((a, b))
    return kept, rejected


def mode(forms):
    top = Counter(forms).most_common(2)
    if top and top[0][1] >= 2 and (len(top) == 1 or top[0][1] > top[1][1]):
        return top[0][0]
    return None


def classify(p, h, older, recording, bounds, cross_twins):
    if p.section != h.section or not p.bout or not p.rec:
        return {"why": "cue_section"}
    if sum(not a.focal and a.start == h.start for a in recording) != 1:
        return {"why": "cue_tie"}
    if sum(a.focal and a.start == p.start for a in recording) != 1:
        return {"why": "prior_tie"}
    if any(a.row != h.row and overlap(h, a) for a in recording):
        return {"why": "cue_overlap"}
    if not p.quality or not h.quality:
        return {"why": "cue_or_prior_quality"}
    history, history_reasons = historical(p, older, bounds)
    kept = [(a, b) for a, b in history if a.row not in cross_twins and b.row not in cross_twins]
    history_reasons["history_twin"] += len(history) - len(kept)

    def proposals(pairs):
        u = mode(b.form for a, b in pairs)
        m = mode(b.form for a, b in pairs if a.form == p.form)
        return m, u

    m, u = proposals(kept)
    before_m, before_u = proposals(history)
    details = {"history": [[a.row, b.row] for a, b in kept],
               "history_reasons": dict(history_reasons), "before_twin": [before_m, before_u],
               "after_twin": [m, u]}
    if u is None:
        return details | {"why": "no_unique_unconditional_mode"}
    if m is None:
        return details | {"why": "no_unique_predecessor_mode"}
    if m in {u, h.form}:
        return details | {"why": "no_disagreement"}
    successors = [b.form for _, b in kept]
    positions = [i for i, (a, _) in enumerate(kept) if a.form == p.form]
    rotations = [mode(successors[(i + s) % len(kept)] for i in positions)
                 for s in range(1, len(kept))]
    decoys = [a for a in recording if not a.focal and a.section == p.section
              and a.end <= p.start - .5 and a.start < p.start]
    decoy = decoys[-1] if decoys else None
    if decoy is not None and (not decoy.quality or decoy.form == h.form
            or sum(not a.focal and a.start == decoy.start for a in recording) != 1
            or local_twin(decoy, (a for a in recording if a.focal))
            or any(a.row != decoy.row and overlap(a, decoy) for a in recording)):
        decoy = None
    return details | {"why": "eligible", "forms": dict(zip(CANDIDATES, (m, u, h.form, p.form))),
                      "rotations": rotations, "decoy": decoy.form if decoy else None}


def parent_cases(marks, bounds, twins):
    tags = defaultdict(list)
    for m in marks:
        tags[m.tag].append(m)
    for tag in sorted(tags):
        ordered = sorted(tags[tag], key=lambda a: (a.start, a.row))
        wearer = [a for a in ordered if a.focal]
        other = [a for a in ordered if not a.focal]
        for i, (p, x) in enumerate(zip(wearer, wearer[1:])):
            if not 1 <= x.start - p.end <= 20:
                continue
            during = [a for a in other if a.start > p.end and a.end <= x.start - .5]
            if not during or any(a.start < x.start and a.end > x.start - .5 for a in other):
                continue
            h = during[-1]
            if not all(m.form for m in (p, h, x)):
                continue
            guards = []
            if not attached(p, bounds) or not attached(x, bounds):
                guards.append("attachment")
            if p.row in twins or x.row in twins:
                guards.append("cross_tag_twin")
            if local_twin(h, wearer):
                guards.append("cue_twin")
            yield p, h, x, wearer[:i], ordered, guards


def totals(cases):
    n = len(cases)
    hits = Counter(key for case in cases for key, form in case["forms"].items()
                   if case["outcome"] == form)
    return {"n": n, **{key: hits[key] for key in CANDIDATES},
            "none": sum(case["outcome"] not in case["forms"].values() for case in cases)}


def compare(cases):
    groups = {g: totals([c for c in cases if c["group"] == g])
              for g in sorted({c["group"] for c in cases})}
    overall = totals(cases)
    h_m = [c for c in cases if c["outcome"] in (c["forms"]["H"], c["forms"]["M"])]
    support = len(cases) >= 12 and len(groups) >= 3 and len(h_m) >= 6 and len({c["group"] for c in h_m}) >= 3
    contrasts, signs = {}, []
    for rival in CANDIDATES[1:]:
        net = overall["M"] - overall[rival]
        equal = sum((Fraction(g["M"] - g[rival], g["n"]) for g in groups.values()), Fraction())
        equal = equal / len(groups) if groups else None
        drop = {key: net - (g["M"] - g[rival]) for key, g in groups.items()}
        contrasts[rival] = {"net": net, "equal_group": str(equal) if equal is not None else None,
                            "drop_group": drop}
        values = [net, equal or 0, *drop.values()]
        signs.append(1 if min(values) > 0 else (-1 if max(values) < 0 else 0))
    verdict = "feasibility only"
    if support:
        verdict = "M leads" if signs == [1, 1, 1] else ("M loses" if -1 in signs else "unstable or tied")
    return {"total": overall, "groups": groups, "contrasts": contrasts, "verdict": verdict,
            "largest_group_n": max((g["n"] for g in groups.values()), default=0),
            "M_or_H_hits": len(h_m), "M_or_H_hit_groups": len({c["group"] for c in h_m})}


def score(marks, bounds):
    same = defaultdict(list)
    for m in marks:
        if m.focal:
            same[m.date, m.count].append(m)
    twins = {m.row for rows in same.values() for m in rows
             if any(a.tag != m.tag and twin(m, a) for a in rows)}
    groups = group_tags(marks)
    cases = []
    for p, h, x, older, ordered, guards in parent_cases(marks, bounds, twins):
        case = {"rows": [p.row, h.row, x.row], "date": x.date, "group": groups[x.tag], "guards": guards}
        cases.append(case)
        if guards:
            continue
        prefix = [a for a in ordered if a.start < x.start]
        features = classify(p, h, older, prefix, bounds, twins)
        # Keep retrospective caller vetoes fixed and rebuild the decision
        # prefix after deleting all later rows or adding marks at and after X.
        changed = [replace(x, form="changed"), replace(h, start=x.start + .001)]
        for altered in (prefix, prefix + changed):
            available = [a for a in altered if a.start < x.start]
            previous = [a for a in available if a.focal and a.start < p.start]
            if features != classify(p, h, previous, available, bounds, twins):
                raise ValueError("Forecast depends on future marks")
        label = lambda a: a.form if a.form in TYPES else "other"
        case.update(features, outcome=label(x), parent_HP=(label(h) != label(p)),
                    parent_HX=(label(h) == label(x)), same_section=(p.section == x.section))
    corrected = [c for c in cases if not c["guards"]]
    parent = (len(cases), len(corrected), len({c["group"] for c in corrected}),
              sum(c["parent_HP"] for c in corrected),
              sum(c["parent_HP"] and c["parent_HX"] for c in corrected))
    if parent != EXPECTED:
        raise ValueError(f"Parent reconstruction disagrees: {parent}")
    kept = [c for c in corrected if c["why"] == "eligible"]
    rotations = [[m for m in c["rotations"] if m not in (None, c["forms"]["H"], c["forms"]["U"])]
                 for c in kept]
    control = [(c, r) for c, r in zip(kept, rotations) if r]
    decoy = [c for c in kept if c["decoy"] is not None]
    exclusions = Counter()
    for c in corrected:
        exclusions.update(c.get("history_reasons", {}))
    report = {
        "parent": parent,
        "parent_guards": dict(Counter(g for c in cases for g in c["guards"])),
        "corrected_by_date": {d: sum(c["date"] == d for c in corrected) for d in DATES},
        "corrected_by_group": dict(Counter(c["group"] for c in corrected)),
        "case_exclusions": dict(Counter(c["why"] for c in corrected)),
        "history_exclusions": dict(exclusions),
        "history_pair_uses": sum(len(c.get("history", [])) for c in corrected),
        "distinct_history_rows": len({i for c in corrected for pair in c.get("history", []) for i in pair}),
        "history_twin_mode_changes": sum(c.get("before_twin") != c.get("after_twin") for c in corrected),
        "history_twin_affected_cases": sum(c.get("history_reasons", {}).get("history_twin", 0) > 0 for c in corrected),
        "total": compare(kept),
        "by_date": {d: totals([c for c in kept if c["date"] == d]) for d in DATES},
        "distinct_M_from_P": compare([c for c in kept if c["forms"]["M"] != c["forms"]["P"]]),
        "same_X_section": totals([c for c in kept if c["same_section"]]),
        "coincident_candidates": dict(Counter("=".join((a, b)) for c in kept
             for i, a in enumerate(CANDIDATES) for b in CANDIDATES[i + 1:] if c["forms"][a] == c["forms"][b])),
        "rotation": {"valid": sum(map(len, rotations)), "all": sum(len(c["rotations"]) for c in kept),
                     "n": len(control), "no_valid": len(kept) - len(control),
                     "real_M_hits": sum(c["outcome"] == c["forms"]["M"] for c, _ in control),
                     "shifted_hit_rate": str(sum((Fraction(r.count(c["outcome"]), len(r))
                                                 for c, r in control), Fraction()) / len(control)) if control else None},
        "decoy": {"n": len(decoy), "H": sum(c["outcome"] == c["forms"]["H"] for c in decoy),
                  "D": sum(c["outcome"] == c["decoy"] for c in decoy)},
        "prefix_checks": len(corrected)
    }
    return report, cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    report, cases = score(*inputs(args.source))
    if args.private_cases:
        args.private_cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
