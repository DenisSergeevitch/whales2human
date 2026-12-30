"""Score immutable blinded predictions, preserving date and omission clusters."""

import csv
import hashlib
import itertools
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCALE = 10**12
EPS = 10**4
FULL = ["".join(z) for z in itertools.permutations("012345", 3)]
OLD = ["".join(z) for z in itertools.permutations("012")]
WEIGHTS = ("day", "file", "case", "u")
METRICS = (
    "exact",
    "set",
    "given",
    "lost",
    "wrong_set",
    "right_set_wrong",
    "margin_auc",
    "score_auc",
    "strict",
    "correct",
    "bad",
    "false",
    "abstain_yes",
    "abstain_no",
)


def records(p):
    with p.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def dump(p, rows):
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], delimiter="\t", lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow(
                {
                    k: f"{float(v):.12f}" if isinstance(v, (float, Fraction)) else v
                    for k, v in row.items()
                }
            )


def verify(d, slug):
    for line in (HERE / slug).read_text().splitlines():
        dg, name = line.split()
        with (d / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != dg:
                raise ValueError(f"Bad digest {name}")


def scores(path, keys):
    rows = records(path)
    assert list(rows[0]) == ["row", *["p" + x for x in keys]]
    ret = []
    for j, row in enumerate(rows):
        assert j == int(row["row"])
        values = {x: int(Decimal(row["p" + x]) * SCALE) for x in keys}
        assert all(abs(q) <= SCALE + 2 for q in values.values())
        ret.append(values)
    return ret


def split(rows, fields):
    ret = defaultdict(list)
    for row in rows:
        ret[tuple(row[k] for k in fields)].append(row)
    return sorted(ret.items())


def weights(rows):
    if not rows:
        raise ValueError("Empty stratum")

    def layer(part, f, wt):
        if not f:
            for r in part:
                yield r, wt / len(part)
            return
        sub = split(part, f[:1])
        for _, q in sub:
            yield from layer(q, f[1:], wt / len(sub))

    yield from layer(rows, WEIGHTS, Fraction(1))


def q95(negative):
    seq = sorted((r["delta"], wt) for r, wt in weights(negative))
    mass = Fraction()
    for x, wt in seq:
        mass += wt
        if mass + Fraction(1, SCALE) >= Fraction(19, 20):
            return x
    raise AssertionError("probabilities")


def top(score):
    ordered = sorted(score, key=score.get, reverse=True)
    margin = score[ordered[0]] - score[ordered[1]]
    return ordered[0] if margin > EPS else "", score[ordered[0]], margin


def peak(scores_by_order, target):
    sets = defaultdict(lambda: -2 * SCALE)
    for k, v in scores_by_order.items():
        key = "".join(sorted(k))
        sets[key] = max(sets[key], v)
    found, best, delta = top(scores_by_order)
    found_set = top(sets)[0] if len(sets) > 1 else next(iter(sets))
    return {
        "found": found,
        "best": best,
        "delta": delta,
        "exact": int(found == target),
        "set": int(found_set == "".join(sorted(target))),
    }


def compare(a, b):
    if abs(a - b) <= EPS:
        return Fraction(1, 2)
    return Fraction(a > b)


def check_group(key, original, w):
    seq = key["perm"]
    diffs = []
    for base, num in ((0, key["self"]), (3, key["other"])):
        for p, v in original[int(num)].items():
            mapped = "".join(str(seq.index(str(int(a) + base))) for a in p)
            diffs.append(abs(v - w[mapped]))
    return diffs


def unit(key, reader, z):
    row = {
        k: key[k]
        for k in (
            "row",
            "label",
            "day",
            "file",
            "case",
            "link",
            "u",
            "adjacent",
            "assigned",
        )
    }
    row["reader"] = reader
    truth = key["assigned"]
    all_six = peak(z, truth)
    row["set"] = all_six["set"]
    if reader == "U":
        return row, []
    given = peak({k: v for k, v in z.items() if set(k) == set(truth)}, truth)
    assert given["exact"] >= all_six["exact"] and all_six["set"] >= all_six["exact"]
    row.update(
        exact=all_six["exact"],
        given=given["exact"],
        lost=given["exact"] - all_six["exact"],
        wrong_set=1 - all_six["set"],
        right_set_wrong=all_six["set"] - all_six["exact"],
        six_top=all_six["found"],
        six_best=all_six["best"] / SCALE,
        six_margin=all_six["delta"] / SCALE,
    )
    om = []
    for j in "012345":
        r = {
            k: row[k]
            for k in (
                "row",
                "label",
                "day",
                "file",
                "case",
                "link",
                "u",
                "adjacent",
                "reader",
            )
        }
        sub = {k: v for k, v in z.items() if j not in k}
        assert len(sub) == 60
        r.update(peak(sub, truth))
        r["omitted"] = j
        r["complete"] = int(j not in truth)
        assert r["complete"] or not r["exact"]
        om.append(r)
    yes = [q for q in om if q["complete"]]
    no = [q for q in om if not q["complete"]]
    assert len(yes) == len(no) == 3
    for var, field in (("delta", "margin_auc"), ("best", "score_auc")):
        row[field] = sum(compare(p[var], q[var]) for p in yes for q in no) / 9
    row["strict"] = int(
        min(p["delta"] for p in yes) > max(p["delta"] for p in no) + EPS
    )
    return row, om


def cutoff(rows):
    cuts = []
    for (label, link, reader), group in split(rows, ("label", "link", "reader")):
        for (day,), test in split(group, ("day",)):
            other = [r for r in group if r["day"] != day and not r["complete"]]
            th = q95(other)
            cuts.append(
                {
                    "label": label,
                    "link": link,
                    "reader": reader,
                    "day": day,
                    "train_missing": len(other),
                    "held": len(test) // 2,
                    "cut": th / SCALE,
                }
            )
            for r in test:
                take = int(r["delta"] > th + EPS)
                r.update(
                    accept=take,
                    correct=take * r["exact"],
                    bad=take * (1 - r["exact"]) * r["complete"],
                    false=take * (1 - r["complete"]),
                    abstain=1 - take,
                )
                assert r["correct"] + r["bad"] + r["false"] == take
    return cuts


def assemble(refs, om):
    by_row = {(r["row"], r["reader"]): r for r in refs}
    for (i, k), trials in split(om, ("row", "reader")):
        a = by_row[i, k]
        a.update(
            correct=Fraction(sum(x["correct"] for x in trials), 3),
            bad=Fraction(sum(x["bad"] for x in trials), 3),
            false=Fraction(sum(x["false"] for x in trials), 3),
        )
        a["abstain_yes"] = 1 - a["correct"] - a["bad"]
        a["abstain_no"] = 1 - a["false"]


def summary(rows, part):
    r = rows[0]
    weighted = list(weights(rows))
    dates = {q["day"] for q in rows}
    assert sum(w for _, w in weighted) == 1
    y = {
        "sample": part,
        **{k: r[k] for k in ("label", "link", "reader")},
        "refs": len(rows),
        "cases": len({q["case"] for q in rows}),
        "dates": len(dates),
        "files": len({q["file"] for q in rows}),
    }
    for metric in METRICS:
        if metric not in r:
            continue
        coeff = (
            3
            if metric in ("correct", "bad", "false", "abstain_yes", "abstain_no")
            else 1
        )
        if metric.endswith("_auc"):
            coeff = 9
        raw = sum(x[metric] for x in rows) * coeff
        y[metric + "_n"] = int(raw) if int(raw) == raw else float(raw)
        y[metric] = sum(x[metric] * w for x, w in weighted)
    return y


def report(refs, d):
    aggregate = []
    by_day = []
    omit = []
    for _, group in split(refs, ("label", "link", "reader")):
        aggregate.append(summary(group, "all"))
        near = [q for q in group if int(q["adjacent"])]
        if near:
            aggregate.append(summary(near, "adjacent"))
        for (day,), subgroup in split(group, ("day",)):
            by_day.append(summary(subgroup, day))
            omit.append(summary([q for q in group if q["day"] != day], day))
    for file, items in (
        ("summary.tsv", aggregate),
        ("dates.tsv", by_day),
        ("without.tsv", omit),
    ):
        dump(d / file, items)
    early = [
        q
        for q in aggregate
        if q["label"] == "E" and q["link"] == "AC" and q["sample"] == "all"
    ]
    w, c, u = ({q["reader"]: q for q in early}[k] for k in ("W", "C", "U"))
    assert w["dates"] == 7 and w["refs"] == 110
    worst = min(
        q["exact"]
        for q in omit
        if (q["label"], q["link"], q["reader"]) == ("E", "AC", "W")
    )
    print(
        "sample label link reader n given exact set | weighted exact set margin-AUC correct bad false"
    )
    for a in aggregate:
        if a["reader"] == "U":
            print(
                a["sample"],
                a["label"],
                a["link"],
                "U",
                a["refs"],
                "- -",
                a["set_n"],
                f"| - {float(a['set']):.6f}",
            )
        else:
            print(
                *(
                    a[k]
                    for k in (
                        "sample",
                        "label",
                        "link",
                        "reader",
                        "refs",
                        "given_n",
                        "exact_n",
                        "set_n",
                    )
                ),
                "|",
                *(
                    f"{float(a[k]):.6f}"
                    for k in ("exact", "set", "margin_auc", "correct", "bad", "false")
                ),
            )
    lead = w["exact"] - c["exact"]
    find = w["exact"] >= Fraction(3, 5) and worst >= Fraction(1, 2)
    extra = lead >= Fraction(1, 20)
    safe = (
        w["correct"] >= Fraction(1, 2)
        and w["false"] <= Fraction(1, 10)
        and w["bad"] <= Fraction(1, 20)
    )
    print(
        f"E AC W worst date omission {float(worst):.8f}, lead vs C {float(lead):.8f}, set gap vs U {float(w['set'] - u['set']):.8f}"
    )
    print(
        "Ordered recovery",
        find,
        "cost advantage",
        extra,
        "abstention criteria",
        safe,
        "all",
        find and extra and safe,
    )


def main(source, d):
    verify(d, "input.sha256")
    verify(d, "reader.sha256")
    verify(d, "control.sha256")
    verify(source, "../episode-or-pulse/stages.sha256")
    old = scores(source / "reader.tsv", OLD)
    w, c, u = [
        scores(d / f, FULL) for f in ("blind.tsv", "ordered.tsv", "unordered.tsv")
    ]
    key = records(d / "answers.tsv")
    assert len(key) == 520
    refs, om, checks = [], [], []
    for i, (r, v, o, g) in enumerate(zip(key, w, c, u, strict=True)):
        assert i == int(r["row"])
        checks.extend(check_group(r, old, v))
        for reader, z in (("W", v), ("C", o), ("U", g)):
            row, rows = unit(r, reader, z)
            refs.append(row)
            om.extend(rows)
    assert len(checks) == 6240 and max(checks) <= 100
    print(
        "Presupplied assignments checked", len(checks), "max error", max(checks) / SCALE
    )
    cuts = cutoff(om)
    assemble(refs, om)
    for r in om:
        r["best"] = r["best"] / SCALE
        r["margin"] = r.pop("delta") / SCALE
    assert len(refs) == 1560 and len(om) == 6240
    dump(d / "references.tsv", refs)
    dump(d / "five.tsv", om)
    dump(d / "cutoffs.tsv", cuts)
    report(refs, d)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python assess.py GROUPED_BANK SCRATCH")
    main(*map(Path, sys.argv[1:]))
