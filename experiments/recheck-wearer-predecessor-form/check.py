"""Independent chronological recount using decimal marks and a transition matrix."""
import argparse
from collections import Counter, defaultdict
from csv import DictReader
from datetime import date
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from subprocess import check_output


FORMS = ("1+1+3", "5R1", "4R2", "10i", "5R2")
ALLOW = """2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26
2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24
2016-05-12 2016-05-13""".split()
CLEARANCE = Decimal("0.5")
SLOP = Decimal("0.002")


def load_rows(data, expected):
    if sha256(data).hexdigest() != expected:
        raise ValueError("Wrong input version")
    return DictReader(StringIO(data.decode("utf-8-sig")))


def read_marks(path):
    input_rows = load_rows(path.read_bytes(),
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    marks = {}
    for row_id, row in enumerate(input_rows, start=2):
        tag = row["Tag"]
        if tag in ("sw133b", "sw114a") or row["Focal"] not in ("0.0", "1.0"):
            continue
        d, m, y = row["Date"].split("-")
        day = date(int(y), int({"מרץ": "3", "מאי": "5"}.get(m, m)), int(d)).isoformat()
        if day not in ALLOW:
            raise ValueError(day)
        t, span = Decimal(row["TsTo"]), Decimal(row["Duration"])
        count = int(row["nClicks"])
        intervals = tuple(Decimal(row["ICI" + str(i)]) for i in range(1, min(count, 41)))
        form = row["guy_coda_type"]
        marks[row_id] = dict(tag=tag, date=day, identity=row["IDN"], wearer=row["Focal"] == "1.0",
            start=t, end=t + span, form=form, count=count, gaps=intervals,
            section=(day, row["Bout"], row["REC"]),
            valid=form in FORMS and count >= 2 and t.is_finite() and span.is_finite()
                  and span >= 0 and all(g.is_finite() and g > 0 for g in intervals))
    return marks


def attachment_windows():
    repo = Path(__file__).resolve().parents[2]
    blob = ("b03d103cabc09ad190b9404eef9f31bd250adbb5:"
            "experiments/behaviour-labels/deployments.csv")
    data = check_output(["git", "show", blob], cwd=repo)
    table = load_rows(data, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    return {r["tag"]: (Decimal(r["on_whale_s"]), Decimal(r["off_whale_s"])) for r in table}


def components(tags, marks):
    links = {tag: {tag} for tag in tags}
    dates, wearers = defaultdict(set), defaultdict(set)
    for row in marks.values():
        dates[row["date"]].add(row["tag"])
        if row["wearer"] and row["identity"] not in ("", "0", "9999"):
            wearers[row["identity"]].add(row["tag"])
    for family in [*dates.values(), *wearers.values()]:
        for tag in family:
            links[tag].update(family)
    result = {}
    for tag in sorted(tags):
        if tag in result:
            continue
        visit = [tag]
        while visit:
            node = visit.pop()
            if node not in result:
                result[node] = tag
                visit.extend(links[node] - result.keys())
    return result


def same_clicks(a, b):
    return a["count"] == b["count"] and max(
        (abs(g - h) for g, h in zip(a["gaps"], b["gaps"])), default=Decimal(0)
    ) <= SLOP


def intersection(a, b):
    return a["start"] < b["end"] and b["start"] < a["end"] and (
        a["end"] > a["start"] and b["end"] > b["start"])


def mode(votes):
    top = max(votes, default=0)
    return FORMS[votes.index(top)] if top >= 2 and votes.count(top) == 1 else None


def forecast(old_pairs, marks, p_form):
    matrix = [[0] * len(FORMS) for _ in FORMS]
    for earlier, later in old_pairs:
        matrix[FORMS.index(marks[earlier]["form"])][FORMS.index(marks[later]["form"])] += 1
    return mode(matrix[FORMS.index(p_form)]), mode([sum(col) for col in zip(*matrix)])


def recount(marks, windows):
    tags, date_counts = defaultdict(list), defaultdict(list)
    for i, m in marks.items():
        tags[m["tag"]].append(i)
        if m["wearer"]:
            date_counts[m["date"], m["count"]].append(i)
    group = components(tags, marks)
    disputed = set()
    for eligible in date_counts.values():
        for j, i in enumerate(eligible):
            for k in eligible[:j]:
                if marks[k]["tag"] != marks[i]["tag"] and same_clicks(marks[i], marks[k]):
                    disputed.update((i, k))

    def on_whale(m):
        key = "sw" + m["date"][2:4] + "_" + m["tag"][2:]
        return key in windows and windows[key][0] <= m["start"] <= m["end"] <= windows[key][1]

    def by_time(row_id):
        return marks[row_id]["start"], row_id

    gaps_by_form = Counter()
    exclusions = Counter()
    cases, corrected, good = [], [], []
    for tag in sorted(tags):
        timeline = sorted(tags[tag], key=by_time)
        all_wearer = [i for i in timeline if marks[i]["wearer"]]
        other = [i for i in timeline if not marks[i]["wearer"]]

        def wearer_twin(i, pool):
            row = marks[i]
            return any(abs(row["start"] - marks[j]["start"]) <= 2 and same_clicks(row, marks[j])
                       for j in pool)

        def overlapping(i, until):
            return any(i != j and intersection(marks[i], marks[j]) for j in until)

        for ordinal in range(1, len(all_wearer)):
            pid, xid = all_wearer[ordinal - 1:ordinal + 1]
            p, x = marks[pid], marks[xid]
            if x["start"] - p["end"] < 1 or x["start"] - p["end"] > 20:
                continue
            horizon = x["start"] - CLEARANCE
            prefix = [i for i in timeline if marks[i]["start"] < x["start"]]
            if any(marks[j]["end"] > horizon for j in prefix if not marks[j]["wearer"]):
                continue
            hid = next((j for j in reversed(other)
                        if p["end"] < marks[j]["start"] and marks[j]["end"] <= horizon), None)
            if hid is None:
                continue
            h = marks[hid]
            if "" in (p["form"], h["form"], x["form"]):
                continue
            row = {"rows": [pid, hid, xid], "date": x["date"], "group": group[tag]}
            cases.append(row)
            row["guards"] = []
            if not on_whale(p) or not on_whale(x):
                row["guards"].append("attachment")
            if {pid, xid} & disputed:
                row["guards"].append("cross_tag_twin")
            if wearer_twin(hid, all_wearer):
                row["guards"].append("cue_twin")
            if row["guards"]:
                continue
            corrected.append(row)
            p_type, h_type, x_type = (m["form"] if m["form"] in FORMS else "other" for m in (p, h, x))
            row.update(outcome=x_type, parent_HP=h_type != p_type, parent_HX=h_type == x_type,
                       same_section=x["section"] == p["section"])
            same = Counter((marks[i]["wearer"], marks[i]["start"]) for i in prefix)
            section = p["section"]
            if section != h["section"] or not all(section):
                row["why"] = "cue_section"
            elif same[False, h["start"]] != 1:
                row["why"] = "cue_tie"
            elif same[True, p["start"]] != 1:
                row["why"] = "prior_tie"
            elif overlapping(hid, prefix):
                row["why"] = "cue_overlap"
            elif not (p["valid"] and h["valid"]):
                row["why"] = "cue_or_prior_quality"
            if "why" in row:
                continue
            older = [i for i in all_wearer[:ordinal - 1] if marks[i]["start"] < p["start"]]
            earlier_starts = Counter(marks[i]["start"] for i in older)
            pre_twin, selected = [], []
            per_case = Counter()
            for i, j in zip(older, older[1:]):
                a, b = marks[i], marks[j]
                if a["date"] != p["date"] or b["date"] != p["date"] or a["section"] != b["section"] or not all(a["section"]):
                    per_case["history_section"] += 1
                    continue
                if not (a["start"] < b["start"] and 1 <= b["start"] - a["end"] <= 20 and b["end"] <= p["start"]):
                    per_case["history_time"] += 1
                    continue
                if not a["valid"] or not b["valid"]:
                    per_case["history_quality"] += 1
                    continue
                if not on_whale(a) or not on_whale(b):
                    per_case["history_attachment"] += 1
                    continue
                if earlier_starts[a["start"]] != 1 or earlier_starts[b["start"]] != 1:
                    per_case["history_tie"] += 1
                    continue
                pre_twin.append([i, j])
                if i in disputed or j in disputed:
                    per_case["history_twin"] += 1
                else:
                    selected.append([i, j])
            per_case.setdefault("history_twin", 0)
            m_form, u_form = forecast(selected, marks, p_type)
            row.update(history=selected, history_reasons=dict(per_case),
                       before_twin=list(forecast(pre_twin, marks, p_type)), after_twin=[m_form, u_form])
            if u_form is None:
                row["why"] = "no_unique_unconditional_mode"
            elif m_form is None:
                row["why"] = "no_unique_predecessor_mode"
            elif m_form == h_type or m_form == u_form:
                row["why"] = "no_disagreement"
            else:
                row["why"] = "eligible"
                row["forms"] = {"P": p_type, "H": h_type, "U": u_form, "M": m_form}
                slots = [marks[i]["form"] == p_type for i, _ in selected]
                successors = [marks[j]["form"] for _, j in selected]
                row["rotations"] = []
                for shift in range(1, len(slots)):
                    sequence = successors[shift:] + successors[:shift]
                    counts = Counter(s for s, selected_slot in zip(sequence, slots) if selected_slot)
                    row["rotations"].append(mode([counts[k] for k in FORMS]))
                past = [j for j in prefix if not marks[j]["wearer"] and marks[j]["section"] == section
                        and marks[j]["end"] <= p["start"] - CLEARANCE and marks[j]["start"] < p["start"]]
                row["decoy"] = None
                if past:
                    d = past[-1]
                    mark = marks[d]
                    if mark["valid"] and mark["form"] != h_type and same[False, mark["start"]] == 1:
                        if not overlapping(d, prefix) and not wearer_twin(
                                d, [i for i in prefix if marks[i]["wearer"]]):
                            row["decoy"] = mark["form"]
                good.append(row)

    parent = (len(cases), len(corrected), len({c["group"] for c in corrected}),
              sum(c["parent_HP"] for c in corrected),
              sum(c["parent_HP"] and c["parent_HX"] for c in corrected))
    if parent != (155, 145, 8, 65, 10):
        raise ValueError(parent)
    for c in corrected:
        exclusions[c["why"]] += 1
        gaps_by_form.update(c.get("history_reasons", {}))

    def assess(records):
        def hits(key, subset):
            return sum(c["outcome"] == c["forms"][key] for c in subset)

        labels = {c["group"] for c in records}
        slices = {tag: [c for c in records if c["group"] == tag] for tag in sorted(labels)}
        compare = {}
        for k in ("U", "H", "P"):
            net = hits("M", records) - hits(k, records)
            local = {tag: hits("M", block) - hits(k, block) for tag, block in slices.items()}
            fractions = [Fraction(local[tag], len(slices[tag])) for tag in slices]
            compare[k] = {"net": net,
                          "equal_group": str(sum(fractions) / len(fractions)) if fractions else None,
                          "drop_group": {tag: net - diff for tag, diff in local.items()}}
        return {"n": len(records), **{key: hits(key, records) for key in ("M", "U", "H", "P")},
                "none": sum(c["outcome"] not in c["forms"].values() for c in records),
                "contrasts": compare}

    all_rotation_options = sum(len(c["rotations"]) for c in good)
    trials = [(c, [r for r in c["rotations"] if r and r not in (c["forms"]["U"], c["forms"]["H"])])
              for c in good]
    with_valid = [(c, r) for c, r in trials if r]
    shifted_rate = (sum(Fraction(r.count(c["outcome"]), len(r)) for c, r in with_valid)
                    / len(with_valid)) if with_valid else None
    return {"parent": parent, "case_exclusions": dict(exclusions), "history_exclusions": dict(gaps_by_form),
            "total": assess(good), "distinct_M_from_P": assess([c for c in good if c["forms"]["M"] != c["forms"]["P"]]),
            "rotation": {"valid": sum(len(r) for _, r in with_valid), "all": all_rotation_options,
                         "n": len(with_valid), "no_valid": len(good) - len(with_valid),
                         "real_M_hits": sum(c["outcome"] == c["forms"]["M"] for c, _ in with_valid),
                         "shifted_hit_rate": str(shifted_rate) if shifted_rate is not None else None}}, cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    report, cases = recount(read_marks(args.source), attachment_windows())
    if args.private_cases:
        args.private_cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
