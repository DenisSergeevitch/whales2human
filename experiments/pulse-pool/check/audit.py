"""Independent pool reconstruction, single-channel controls, and weighted decisions."""

import argparse
import csv
import hashlib
import itertools as it
import json
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

import numpy as np

EPS = 1e-8
PERMS = tuple(it.permutations(range(6), 3))
SETS = tuple(it.combinations(range(6), 3))
NAMES = tuple("p" + "".join(map(str, p)) for p in PERMS)
SHORT = tuple(it.permutations(range(3)))
INDEX = {p: i for i, p in enumerate(PERMS)}
PSETS = np.array([SETS.index(tuple(sorted(p))) for p in PERMS])
DELETIONS = [
    np.array([i for i, p in enumerate(PERMS) if k not in p], dtype=np.int64)
    for k in range(6)
]
SET_INDICES = [np.flatnonzero(PSETS == i) for i in range(len(SETS))]
MASK_PIN = "6d3c8852615ff9618ce727925aaffa7fbad5a245c40b216ff97070b14c97dd08"
W_PIN = "f57d36d269f66cd6ba9d4fc2741bf4c6d04beeda2c12b7e1e98255defb882147"
OLD_PINS = (
    "37cdcc2b30f6b6886d22bd6536c3dbf1198a15208dfb1a2cb02aea8dbc24c1cb",
    "7a681a485a324d239e035a0e8cee84e13f1ed9f2a9d18689611af14c2d34d0ae",
    "ef81951be5450d62f313141aa887f56fd79b4545d443eb0495306a039957f733",
)


def load(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write(path, rows):
    assert rows
    with path.open("w", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def verify(path, pin):
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == pin, path.name


def sha(s):
    return hashlib.sha256(s.encode("ascii")).digest()


def old_scores(path):
    rows = load(path)
    columns = ["p" + "".join(map(str, p)) for p in SHORT]
    assert list(rows[0]) == ["row", *columns] and [int(r["row"]) for r in rows] == list(
        range(len(rows))
    )
    return np.array([[float(r[p]) for p in columns] for r in rows])


def questions(key, bank, masked):
    groups = defaultdict(list)
    for r in load(key):
        groups[int(r["case"]), r["link"], int(r["u"])].append(r)
    assert len(groups) == len(masked) == 520
    packets = np.load(bank, mmap_mode="r", allow_pickle=False)
    assert packets.shape == (1040, 2, 3, 256, 4)
    result = []
    for row, (case, link, u) in enumerate(
        sorted(groups, key=lambda g: sha(f"question-v1|{g[0]}|{g[1]}|{g[2]}"))
    ):
        pair = groups[case, link, u]
        assert len(pair) == 2
        same = next(r for r in pair if int(r["v"]) == u)
        other = next(r for r in pair if int(r["v"]) != u)
        for k in ("case", "label", "day", "file", "adjacent", "i", "j", "link", "u"):
            assert same[k] == other[k]
        a, b = int(same["row"]), int(other["row"])
        assert np.array_equal(packets[a, 0], packets[b, 0])
        assert {int(same["v"]), int(other["v"])} == {int(same["i"]), int(same["j"])}
        p = tuple(sorted(range(6), key=lambda k: sha(f"pool-v1|{case}|{link}|{u}|{k}")))
        expected = np.concatenate(
            (packets[a, 0], np.concatenate((packets[a, 1], packets[b, 1]))[list(p)])
        )
        assert np.array_equal(expected, masked[row]), ("masked input mismatch", row)
        truth = tuple(p.index(int(t)) for t in same["want"])
        correct = tuple(sorted(p.index(i) for i in range(3)))
        assert set(truth) == set(correct)
        result.append(
            {
                "row": row,
                "case": case,
                "label": same["label"],
                "day": same["day"],
                "file": same["file"],
                "link": link,
                "u": u,
                "adjacent": int(same["adjacent"]),
                "same_row": a,
                "distractor_row": b,
                "perm": p,
                "truth": truth,
                "correct": correct,
            }
        )
    assert len({q["case"] for q in result}) == 65
    assert Counter(q["label"] for q in result) == {"E": 440, "D": 80}
    return result


def fir():
    k = np.arange(-16, 17, dtype=float)
    lo, hi = 1800 / 16000, 7200 / 16000
    impulse = (2 * hi * np.sinc(2 * hi * k) - 2 * lo * np.sinc(2 * lo * k)) * (
        0.5 + 0.5 * np.cos(np.pi * k / 16)
    )
    return impulse / np.sum(impulse * np.cos(2 * np.pi * (lo + hi) / 2 * k))


def similarities(raw):
    t = np.abs(np.arange(-96, 160))
    w = np.zeros(len(t))
    w[t <= 32] = 1
    shoulder = (t > 32) & (t < 80)
    w[shoulder] = 0.5 + 0.5 * np.cos(np.pi * (t[shoulder] - 32) / 48)
    x = np.array(raw[:, :, 2], dtype=float)
    x -= x[:, 0, None]
    h = fir()
    x = np.stack([np.convolve(v, h, mode="same") * w for v in x])
    norm = np.linalg.norm(x, axis=1)
    out = np.zeros((3, 6))
    for i, j in it.product(range(3), range(6)):
        if norm[i] > 0 and norm[j + 3] > 0:
            correlation = np.correlate(x[i], x[j + 3], mode="full")[255 - 64 : 255 + 65]
            out[i, j] = np.max(np.abs(correlation)) / (norm[i] * norm[j + 3])
    return out


def ordered_scores(sim):
    return np.array([np.mean(sim[np.arange(3), p]) for p in PERMS])


def unordered_scores(sim):
    return np.array([np.mean(sim[:, p]) for p in PERMS])


def outcome(values, indices, truth, correct):
    score = values[indices]
    order = np.argsort(score, kind="stable")
    best = int(indices[order[-1]])
    gap = float(score[order[-1]] - score[order[-2]])
    top = float(score[order[-1]])
    subset = np.array(
        [
            np.max(values[si]) if len(si := np.intersect1d(group, indices)) else -np.inf
            for group in SET_INDICES
        ]
    )
    order_set = np.argsort(subset, kind="stable")
    bestset = int(order_set[-1])
    setgap = (
        float(subset[order_set[-1]] - subset[order_set[-2]])
        if np.isfinite(subset[order_set[-2]])
        else float("inf")
    )
    exact = gap > EPS and PERMS[best] == truth
    set_exact = setgap > EPS and SETS[bestset] == correct
    return {
        "best": top,
        "margin": gap,
        "winner": NAMES[best] if gap > EPS else "",
        "exact": int(exact),
        "set_best": float(subset[bestset]),
        "set_margin": setgap,
        "set_winner": "".join(map(str, SETS[bestset])) if setgap > EPS else "",
        "set": int(set_exact),
    }


def pairwise(complete, incomplete):
    return sum(
        1 if a - b > EPS else 0.5 if abs(a - b) <= EPS else 0
        for a, b in it.product(complete, incomplete)
    )


def assess(q, values, reader):
    correct = q["correct"]
    truth = q["truth"]
    given = np.array([INDEX[p] for p in it.permutations(correct)])
    own = outcome(values, given, truth, correct)
    six = outcome(values, np.arange(120), truth, correct)
    if reader == "U":
        assert not six["exact"] and not own["exact"]
    assert not six["exact"] or own["exact"]
    # Full-pool set success implies the corresponding order was present, but not uniquely identified.
    ref = {
        **{
            k: q[k]
            for k in ("row", "case", "label", "day", "file", "link", "u", "adjacent")
        },
        "reader": reader,
        "truth": "".join(map(str, truth)),
        "correct_set": "".join(map(str, correct)),
        "given_exact": own["exact"] if reader != "U" else "",
        **{f"six_{k}": v for k, v in six.items()},
        "lost_given": own["exact"] - six["exact"] if reader != "U" else "",
    }
    omissions = []
    for omitted, indices in enumerate(DELETIONS):
        complete = omitted not in correct
        result = outcome(values, indices, truth, correct)
        assert complete or not result["exact"] and not result["set"]
        assert not result["exact"] or own["exact"]
        omissions.append(
            {
                **{
                    k: ref[k]
                    for k in (
                        "row",
                        "case",
                        "label",
                        "day",
                        "file",
                        "link",
                        "u",
                        "adjacent",
                        "reader",
                    )
                },
                "omitted": omitted,
                "complete": int(complete),
                **result,
            }
        )
    for metric in ("margin", "best"):
        yes = [r[metric] for r in omissions if r["complete"]]
        no = [r[metric] for r in omissions if not r["complete"]]
        ref["ordinal_margin" if metric == "margin" else "ordinal_score"] = (
            pairwise(yes, no) if reader != "U" else ""
        )
        if metric == "margin":
            ref["strict_sep"] = int(min(yes) - max(no) > EPS) if reader != "U" else ""
    assert six["exact"] <= six["set"]
    ref["wrong_set"] = 1 - six["set"] if reader != "U" else ""
    ref["right_set_wrong"] = six["set"] - six["exact"] if reader != "U" else ""
    if reader == "U":
        for k in ("six_exact", "six_margin", "six_winner", "six_best"):
            ref[k] = ""
        for r in omissions:
            for k in ("exact", "margin", "winner", "best"):
                r[k] = ""
    return ref, omissions


def reference_weights(refs):
    hierarchy = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for r in refs:
        hierarchy[r["day"]][r["file"]][r["case"]].append(r)
    weights = {}
    for days in hierarchy.values():
        for files in days.values():
            for cases in files.values():
                for r in cases:
                    weights[r["row"]] = F(
                        1, len(hierarchy) * len(days) * len(files) * len(cases)
                    )
    assert sum(weights.values()) == 1
    return weights


def quantile(incomplete, weights):
    items = sorted(incomplete, key=lambda r: (r["margin"], r["row"], r["omitted"]))
    cumulative = F(0)
    target = F(95, 100) - F(1, 10**12)
    selected = None
    for r in items:
        cumulative += weights[r["row"]] / 3
        if selected is None and cumulative >= target:
            selected = r["margin"]
    assert cumulative == 1 and selected is not None
    before = sum(weights[r["row"]] / 3 for r in items if r["margin"] < selected)
    after = sum(weights[r["row"]] / 3 for r in items if r["margin"] <= selected)
    assert before < target <= after
    return selected, before, after, items


def apply_thresholds(refs, omissions):
    grouped = defaultdict(list)
    deleted = defaultdict(list)
    for r in refs:
        grouped[r["label"], r["link"], r["reader"]].append(r)
    for r in omissions:
        deleted[r["label"], r["link"], r["reader"]].append(r)
    cutoffs = []
    training = []
    for key, rs in sorted(grouped.items()):
        os = deleted[key]
        weights = reference_weights(rs)
        for r in rs:
            r["weight"] = str(weights[r["row"]])
        for r in os:
            r["weight"] = str(weights[r["row"]] / 3)
        if key[2] == "U":
            for r in os:
                r.update(
                    threshold="",
                    accept="",
                    correct_accept="",
                    incorrect_accept="",
                    false_accept="",
                    abstain="",
                )
            continue
        for day in sorted({r["day"] for r in rs}):
            others = [r for r in rs if r["day"] != day]
            w = reference_weights(others)
            incomplete = [r for r in os if not r["complete"] and r["day"] != day]
            cutoff, before, after, items = quantile(incomplete, w)
            cutoffs.append(
                dict(
                    zip(("label", "link", "reader"), key, strict=True),
                    held_date=day,
                    cutoff=cutoff,
                    train_references=len(others),
                    train_omissions=len(items),
                    cumulative_before=str(before),
                    cumulative_at=str(after),
                )
            )
            for r in items:
                training.append(
                    dict(
                        zip(("label", "link", "reader"), key, strict=True),
                        held_date=day,
                        row=r["row"],
                        omitted=r["omitted"],
                        margin=r["margin"],
                        weight=str(w[r["row"]] / 3),
                    )
                )
            for r in os:
                if r["day"] != day:
                    continue
                accept = int(r["margin"] - cutoff > EPS and r["margin"] > EPS)
                r.update(
                    threshold=cutoff,
                    accept=accept,
                    correct_accept=int(accept and r["complete"] and r["exact"]),
                    incorrect_accept=int(accept and r["complete"] and not r["exact"]),
                    false_accept=int(accept and not r["complete"]),
                    abstain=1 - accept,
                )
    return cutoffs, training


def aggregate(refs, omissions):
    groups = defaultdict(list)
    om_by_ref = defaultdict(list)
    for r in refs:
        groups[r["label"], r["link"], r["reader"]].append(r)
    for r in omissions:
        om_by_ref[r["row"], r["reader"]].append(r)
    result = []
    for (label, link, reader), rs in sorted(groups.items()):
        dates = sorted({r["day"] for r in rs})
        subsets = {
            "all": rs,
            **{f"day-{d}": [r for r in rs if r["day"] == d] for d in dates},
            **{f"omit-{d}": [r for r in rs if r["day"] != d] for d in dates},
        }
        subsets["adjacent"] = [r for r in rs if r["adjacent"]]
        for subset, group in subsets.items():
            if not group:
                continue
            weight = reference_weights(group)
            os = [o for r in group for o in om_by_ref[r["row"], reader]]
            complete = [r for r in os if r["complete"]]
            incomplete = [r for r in os if not r["complete"]]

            def add(
                metric,
                records,
                field,
                scale=1,
                omission=False,
                *,
                weight=weight,
                subset=subset,
                label=label,
                link=link,
                reader=reader,
            ):
                denominator = len(records) * scale
                numerator = sum(r[field] for r in records)
                weighted = sum(
                    weight[r["row"]] * F(r[field]) / scale / (3 if omission else 1)
                    for r in records
                )
                result.append(
                    {
                        "subset": subset,
                        "label": label,
                        "link": link,
                        "reader": reader,
                        "metric": metric,
                        "numerator": numerator,
                        "denominator": denominator,
                        "weighted": float(weighted),
                        "weighted_fraction": str(weighted),
                    }
                )

            add("six_set", group, "six_set")
            add("five_complete_set", complete, "set", omission=True)
            if reader == "U":
                continue
            for metric in (
                "six_exact",
                "given_exact",
                "lost_given",
                "wrong_set",
                "right_set_wrong",
                "strict_sep",
            ):
                add(metric, group, metric)
            for metric in ("ordinal_margin", "ordinal_score"):
                add(metric, group, metric, scale=9)
            for metric in (
                "exact",
                "correct_accept",
                "incorrect_accept",
                "accept",
                "abstain",
            ):
                add("complete_" + metric, complete, metric, omission=True)
            for metric in ("false_accept", "abstain"):
                add("incomplete_" + metric, incomplete, metric, omission=True)
            gained = [
                {
                    **r,
                    "lost": next(
                        ref["given_exact"] for ref in group if ref["row"] == r["row"]
                    )
                    - r["exact"],
                }
                for r in complete
            ]
            add("five_lost_given", gained, "lost", omission=True)
    return result


def primary(aggregates):
    table = {
        (r["subset"], r["reader"], r["metric"]): r["weighted"]
        for r in aggregates
        if r["label"] == "E" and r["link"] == "AC"
    }
    get = lambda reader, metric: table["all", reader, metric]
    full = get("W", "six_exact")
    c = get("C", "six_exact")
    loo = {
        s[5:]: v
        for (s, r, m), v in table.items()
        if s.startswith("omit-") and r == "W" and m == "six_exact"
    }
    correct = get("W", "complete_correct_accept")
    wrong = get("W", "complete_incorrect_accept")
    false = get("W", "incomplete_false_accept")
    gates = {
        "six_W_ge_point60": full >= 0.60,
        "six_min_date_omission_ge_point50": min(loo.values()) >= 0.50,
        "six_W_minus_C_ge_point05": full - c >= 0.05,
        "complete_correct_accept_ge_point50": correct >= 0.50,
        "incomplete_false_accept_le_point10": false <= 0.10,
        "complete_wrong_accept_le_point05": wrong <= 0.05,
    }
    return {
        "six_W": full,
        "six_C": c,
        "six_W_minus_C": full - c,
        "leave_date_out_W": loo,
        "W_set": get("W", "six_set"),
        "U_set": get("U", "six_set"),
        "W_given_exact": get("W", "given_exact"),
        "complete_correct_accept": correct,
        "incomplete_false_accept": false,
        "complete_wrong_accept": wrong,
        "gates": gates,
    }


def run(key, bank, earlier, masked_file, w_file, out):
    for p, pin in zip((key, bank, earlier), OLD_PINS, strict=True):
        verify(p, pin)
    verify(masked_file, MASK_PIN)
    verify(w_file, W_PIN)
    masked = np.load(masked_file, mmap_mode="r", allow_pickle=False)
    assert masked.shape == (520, 9, 256, 4)
    qs = questions(key, bank, masked)
    prev = old_scores(earlier)
    assert prev.shape == (1040, 6)
    given = load(w_file)
    assert len(given) == 520 and list(given[0]) == ["row", *NAMES]
    assert [int(r["row"]) for r in given] == list(range(520))
    w = np.array([[float(r[p]) for p in NAMES] for r in given])
    assert np.isfinite(w).all()
    deltas = []
    refs = []
    omissions = []
    sims = []
    for q in qs:
        row = q["row"]
        p = q["perm"]
        for offset, oldrow in ((0, q["same_row"]), (3, q["distractor_row"])):
            for i, perm in enumerate(SHORT):
                code = INDEX[tuple(p.index(offset + j) for j in perm)]
                deltas.append(abs(w[row, code] - prev[oldrow, i]))
        sim = similarities(masked[row])
        sims.append(
            {
                "row": row,
                **{f"x{i}y{j}": sim[i, j] for i, j in it.product(range(3), range(6))},
            }
        )
        for model, values in [
            ("W", w[row]),
            ("C", ordered_scores(sim)),
            ("U", unordered_scores(sim)),
        ]:
            r, o = assess(q, values, model)
            refs.append(r)
            omissions.extend(o)
    assert max(deltas) <= 1e-12, (max(deltas), sum(x > 1e-12 for x in deltas))
    print(
        "520 masked questions exact; previous W fields",
        len(deltas),
        "max absolute difference",
        max(deltas),
        flush=True,
    )
    cutoffs, training = apply_thresholds(refs, omissions)
    agg = aggregate(refs, omissions)
    result = primary(agg)
    out.mkdir(exist_ok=True, parents=True)
    write(out / "references.tsv", refs)
    write(out / "omissions.tsv", omissions)
    write(out / "cutoffs.tsv", cutoffs)
    write(out / "cutoff-weights.tsv", training)
    write(out / "aggregate.tsv", agg)
    write(out / "similarities.tsv", sims)
    (out / "primary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("key", "bank", "earlier", "masked", "W", "out"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    run(a.key, a.bank, a.earlier, a.masked, a.W, a.out)


if __name__ == "__main__":
    main()
