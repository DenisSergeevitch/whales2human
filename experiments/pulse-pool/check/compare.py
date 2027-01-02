"""Compare independently generated decisions and weighted summaries to published outputs."""

import argparse
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import EPS, NAMES, PERMS, load

TOL = 2e-10


def controls(out, primary):
    rec = load(out / "similarities.tsv")
    sim = np.array(
        [[[float(r[f"x{i}y{j}"]) for j in range(6)] for i in range(3)] for r in rec]
    )
    for path, kind in (
        (primary / "ordered.tsv", "C"),
        (primary / "unordered.tsv", "U"),
    ):
        rows = load(path)
        assert len(rows) == len(rec) == 520 and list(rows[0]) == ["row", *NAMES]
        assert [int(r["row"]) for r in rows] == list(range(520))
        expected = np.array([[float(r[p]) for p in NAMES] for r in rows])
        if kind == "C":
            actual = np.stack(
                [(sim[:, 0, a] + sim[:, 1, b] + sim[:, 2, c]) / 3 for a, b, c in PERMS],
                axis=1,
            )
        else:
            actual = np.stack(
                [
                    (
                        sim[:, :, a].sum(axis=1)
                        + sim[:, :, b].sum(axis=1)
                        + sim[:, :, c].sum(axis=1)
                    )
                    / 9
                    for a, b, c in PERMS
                ],
                axis=1,
            )
        delta = np.abs(expected - actual)
        assert delta.max() <= TOL
        print(kind, delta.size, "scores, max absolute difference", float(delta.max()))


def weights(rows):
    # Separate cardinality-based calculation, rather than nested-list traversal.
    days = {r["day"] for r in rows}
    files = defaultdict(set)
    cases = defaultdict(set)
    nref = Counter()
    for r in rows:
        d, f, c = r["day"], r["file"], r["case"]
        files[d].add(f)
        cases[d, f].add(c)
        nref[d, f, c] += 1
    return {
        r["row"]: F(
            1,
            len(days)
            * len(files[r["day"]])
            * len(cases[r["day"], r["file"]])
            * nref[r["day"], r["file"], r["case"]],
        )
        for r in rows
    }


def equivalent(expected, actual, context):
    if isinstance(expected, (int, float, F)):
        assert actual != "" and abs(float(actual) - float(expected)) <= TOL, (
            context,
            expected,
            actual,
        )
    else:
        assert str(expected) == actual, (context, expected, actual)


def indexed(rows, fields):
    result = {tuple(r[k] for k in fields): r for r in rows}
    assert len(result) == len(rows)
    return result


def join_check(out, primary):
    refs = load(out / "references.tsv")
    om = load(out / "omissions.tsv")
    cuts = load(out / "cutoffs.tsv")
    training = load(out / "cutoff-weights.tsv")
    by_ref = defaultdict(list)
    by_om = defaultdict(list)
    by_fold = defaultdict(list)
    one = defaultdict(list)
    for r in refs:
        by_ref[r["label"], r["link"], r["reader"]].append(r)
    for r in om:
        by_om[r["label"], r["link"], r["reader"]].append(r)
        one[r["row"], r["reader"]].append(r)
    for r in training:
        by_fold[r["label"], r["link"], r["reader"], r["held_date"]].append(r)
    main_refs = indexed(load(primary / "references.tsv"), ("row", "reader"))
    main_five = indexed(load(primary / "five.tsv"), ("row", "reader", "omitted"))
    main_cuts = indexed(
        load(primary / "cutoffs.tsv"), ("label", "link", "reader", "day")
    )
    meta = ("row", "label", "day", "file", "case", "link", "u", "adjacent", "reader")
    for key, rs in by_ref.items():
        w = weights(rs)
        assert sum(w.values()) == 1
        for r in rs:
            assert F(r["weight"]) == w[r["row"]]
        omitted = by_om[key]
        counts = Counter((r["row"], r["complete"]) for r in omitted)
        assert set(counts.values()) == {3} and len(counts) == 2 * len(rs)
        for r in omitted:
            assert F(r["weight"]) == w[r["row"]] / 3
    for r in refs:
        ident = r["row"], r["reader"]
        primary_row = main_refs.pop(ident)
        vals = {k: r[k] for k in meta}
        vals.update(assigned=r["truth"], set=r["six_set"])
        if r["reader"] != "U":
            o = one[ident]
            yes = [x for x in o if x["complete"] == "1"]
            no = [x for x in o if x["complete"] == "0"]
            vals.update(
                exact=r["six_exact"],
                given=r["given_exact"],
                lost=r["lost_given"],
                wrong_set=1 - int(r["six_set"]),
                right_set_wrong=int(r["six_set"]) - int(r["six_exact"]),
                six_top=r["six_winner"].removeprefix("p"),
                six_best=float(r["six_best"]),
                six_margin=float(r["six_margin"]),
                margin_auc=float(r["ordinal_margin"]) / 9,
                score_auc=float(r["ordinal_score"]) / 9,
                strict=r["strict_sep"],
                correct=sum(int(x["correct_accept"]) for x in yes) / 3,
                bad=sum(int(x["incorrect_accept"]) for x in yes) / 3,
                false=sum(int(x["false_accept"]) for x in no) / 3,
                abstain_yes=sum(int(x["abstain"]) for x in yes) / 3,
                abstain_no=sum(int(x["abstain"]) for x in no) / 3,
            )
        else:
            vals.update(
                dict.fromkeys(
                    (
                        "exact",
                        "given",
                        "lost",
                        "wrong_set",
                        "right_set_wrong",
                        "six_top",
                        "six_best",
                        "six_margin",
                        "margin_auc",
                        "score_auc",
                        "strict",
                        "correct",
                        "bad",
                        "false",
                        "abstain_yes",
                        "abstain_no",
                    ),
                    "",
                )
            )
        for k, v in vals.items():
            equivalent(v, primary_row[k], (ident, k))
    ref_lookup = {(r["row"], r["reader"]): r for r in refs}
    for r in om:
        ref = ref_lookup[r["row"], r["reader"]]
        complete = r["complete"] == "1"
        assert complete == (r["omitted"] not in ref["correct_set"])
        assert (r["set"] == "1") == (r["set_winner"] == ref["correct_set"] and complete)
        if r["reader"] == "U":
            continue
        exact = r["exact"] == "1"
        assert exact == (r["winner"].removeprefix("p") == ref["truth"] and complete)
        accepted = (
            float(r["margin"]) - float(r["threshold"]) > EPS
            and float(r["margin"]) > EPS
        )
        assert int(r["accept"]) == accepted and int(r["abstain"]) == 1 - accepted
        assert int(r["correct_accept"]) == (accepted and complete and exact)
        assert int(r["incorrect_accept"]) == (accepted and complete and not exact)
        assert int(r["false_accept"]) == (accepted and not complete)
        ident = r["row"], r["reader"], r["omitted"]
        primary_row = main_five.pop(ident)
        vals = {
            k: r[k]
            for k in (*meta, "omitted", "complete", "exact", "set", "accept", "abstain")
        }
        vals.update(
            found=r["winner"].removeprefix("p"),
            best=float(r["best"]),
            correct=r["correct_accept"],
            bad=r["incorrect_accept"],
            false=r["false_accept"],
            margin=float(r["margin"]),
        )
        for k, v in vals.items():
            equivalent(v, primary_row[k], (ident, k))
    for cut in cuts:
        key = cut["label"], cut["link"], cut["reader"]
        held = cut["held_date"]
        rs = [r for r in by_ref[key] if r["day"] != held]
        w = weights(rs)
        expected = {
            (r["row"], r["omitted"]): float(r["margin"])
            for r in by_om[key]
            if r["day"] != held and r["complete"] == "0"
        }
        actual = by_fold[(*key, held)]
        assert len(expected) == len(actual) == int(cut["train_omissions"]) and len(
            rs
        ) == int(cut["train_references"])
        seen = set()
        before = F(0)
        after = F(0)
        cutoff = float(cut["cutoff"])
        for r in actual:
            index = r["row"], r["omitted"]
            assert index not in seen
            seen.add(index)
            value = float(r["margin"])
            weight = F(r["weight"])
            assert expected[index] == value and weight == w[r["row"]] / 3
            if value < cutoff:
                before += weight
            if value <= cutoff:
                after += weight
        assert (
            seen == set(expected)
            and before == F(cut["cumulative_before"])
            and after == F(cut["cumulative_at"])
            and before < F(95, 100) - F(1, 10**12) <= after
        )
        match = main_cuts.pop((*key, held))
        assert int(match["train_missing"]) == len(actual)
        held_rows = [r for r in by_om[key] if r["day"] == held and r["complete"] == "0"]
        assert int(match["held"]) == len(held_rows)
        equivalent(cutoff, match["cut"], (*key, held))
    assert not main_refs and not main_five and not main_cuts
    print(
        len(refs),
        "references,",
        sum(r["reader"] != "U" for r in om),
        "five-pool decisions,",
        len(cuts),
        "cutoffs,",
        len(training),
        "training weights all agree",
    )
    return refs, om


def expected_summary(refs, om):
    w = weights(refs)
    assert sum(w.values()) == 1
    result = {
        "refs": len(refs),
        "cases": len({r["case"] for r in refs}),
        "dates": len({r["day"] for r in refs}),
        "files": len({r["file"] for r in refs}),
    }

    def add(name, values, scale=1):
        n = sum(value for row, value in values)
        rate = sum(w[row] * F(value) / scale for row, value in values)
        result[name + "_n"] = n
        result[name] = float(rate)

    add("set", [(r["row"], int(r["six_set"])) for r in refs])
    if refs[0]["reader"] == "U":
        for name in (
            "exact",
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
        ):
            result[name + "_n"] = ""
            result[name] = ""
        return result
    for name, field in [
        ("exact", "six_exact"),
        ("given", "given_exact"),
        ("lost", "lost_given"),
        ("strict", "strict_sep"),
    ]:
        add(name, [(r["row"], int(r[field])) for r in refs])
    add("wrong_set", [(r["row"], 1 - int(r["six_set"])) for r in refs])
    add(
        "right_set_wrong",
        [(r["row"], int(r["six_set"]) - int(r["six_exact"])) for r in refs],
    )
    for name, field in [
        ("margin_auc", "ordinal_margin"),
        ("score_auc", "ordinal_score"),
    ]:
        add(name, [(r["row"], F(r[field])) for r in refs], 9)
    yes = [r for r in om if r["complete"] == "1"]
    no = [r for r in om if r["complete"] == "0"]
    for name, field, group in [
        ("correct", "correct_accept", yes),
        ("bad", "incorrect_accept", yes),
        ("false", "false_accept", no),
        ("abstain_yes", "abstain", yes),
        ("abstain_no", "abstain", no),
    ]:
        add(name, [(r["row"], int(r[field])) for r in group], 3)
    return result


def summaries(refs, om, primary):
    count = 0
    for stem in ("summary", "dates", "without"):
        rows = load(primary / f"{stem}.tsv")
        for row in rows:

            def choose(r, row=row, stem=stem):
                if any(r[k] != row[k] for k in ("label", "link", "reader")):
                    return False
                if stem == "summary":
                    return row["sample"] == "all" or (
                        row["sample"] == "adjacent" and r["adjacent"] == "1"
                    )
                if stem == "dates":
                    return r["day"] == row["sample"]
                return r["day"] != row["sample"]

            selected = [r for r in refs if choose(r)]
            missing = [r for r in om if choose(r)]
            if not selected:
                # Explicit zero-denominator rows, if any, are not estimable.
                assert int(row["refs"]) == 0
                continue
            expected = expected_summary(selected, missing)
            for k, v in expected.items():
                equivalent(
                    v,
                    row[k],
                    (stem, row["sample"], row["label"], row["link"], row["reader"], k),
                )
                count += 1
        print(stem, len(rows), "summary rows agree")
    print(count, "aggregate fields checked")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("independent", type=Path)
    p.add_argument("primary", type=Path)
    a = p.parse_args()
    controls(a.independent, a.primary)
    refs, om = join_check(a.independent, a.primary)
    summaries(refs, om, a.primary)


if __name__ == "__main__":
    main()
