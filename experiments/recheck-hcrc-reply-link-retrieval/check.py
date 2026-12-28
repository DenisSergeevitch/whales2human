"""Independent HCRC XML reader, cohort reconstruction and model checks."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from zipfile import ZipFile
import json
import math
import sys

SPEC = spec_from_file_location("registered_score", Path(__file__).with_name("score.py"))
score = module_from_spec(SPEC)
sys.modules[SPEC.name] = score
SPEC.loader.exec_module(score)

from lxml import etree
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, softmax

QUESTIONS = {"check", "query_w", "query_yn"}
REPLIES = {"reply_w", "reply_y", "reply_n"}
C = "{http://nite.sourceforge.net/}child"


def wanted(archive, filename):
    return etree.fromstring(archive.read(f"maptaskv2-2/Data/{filename}.xml"))


def children(node, streams):
    for element in node.iterchildren(C):
        name, target = element.get("href").split("#")
        ids = [part.removeprefix("id(").removesuffix(")") for part in target.split("..")]
        records = streams[name]
        items = tuple(records)
        left = items.index(ids[0])
        right = items.index(ids[-1])
        if right < left or len(ids) > 2:
            raise ValueError("Bad child reference")
        yield from (records[i] for i in items[left:right + 1])


def by_key(nodes):
    return {n.get("id"): n for n in nodes if n.get("id") is not None}


def load(archive, key, shift):
    times, coverage, starts, moves, move_streams = {}, {}, {}, {}, {}
    for role in "fg":
        stem = key + "." + role
        clock = Decimal(shift if role == "f" else 0) / 10000
        units = by_key(wanted(archive, "timed-units/" + stem + ".timed-units"))
        time_name = stem + ".timed-units.xml"
        move_nodes = by_key(wanted(archive, "moves/" + stem + ".moves"))
        move_streams[stem + ".moves.xml"] = move_nodes
        starts[role], coverage[role] = [], []
        for uid, node in units.items():
            if node.tag in {"tu", "sil", "noi"}:
                s, e = (Decimal(node.get(field)) + clock for field in ("start", "end"))
                if e > s:
                    coverage[role].append((s, e))
                if node.tag == "tu":
                    times[uid] = (s, e)
                    starts[role].append(s)
        for order, (mid, node) in enumerate(move_nodes.items()):
            if node.tag == "move":
                units_of_move = {member.get("id") for member in children(node, {time_name: units})
                                 if member.tag == "tu"}
                starts_of_move = [times[unit][0] for unit in units_of_move]
                ends_of_move = [times[unit][1] for unit in units_of_move]
                bad = node.get("aban") == "true_aban" or node.get("meta") == "true_meta"
                moves[mid] = (role, node.get("label", ""), bad, min(starts_of_move, default=None),
                              max(ends_of_move, default=None), order)
    member_of, games, abandoned, gold = defaultdict(set), {}, set(), {}
    for node in wanted(archive, f"games/{key}.games").xpath(".//game"):
        gid = node.get("id")
        members = {move.get("id") for move in children(node, move_streams) if move.tag == "move"}
        games[gid] = (node.get("type"), members)
        for mid in members:
            member_of[mid].add(gid)
        if node.get("aban") == "true_aban":
            abandoned.add(gid)
    for gid, (game_type, members) in games.items():
        if gid in abandoned:
            continue
        aa = [m for m in members if moves[m][1] in QUESTIONS]
        bb = [m for m in members if moves[m][1] in REPLIES]
        if len(aa) == len(bb) == 1:
            qa, rb = aa[0], bb[0]
            ra, q, aflag, *_ = moves[qa]
            row_role, reply, bflag, *_ = moves[rb]
            if (ra != row_role and q == game_type and not aflag and not bflag
                    and (q == "query_w") == (reply == "reply_w")
                    and member_of[qa] == member_of[rb] == {gid}):
                gold[rb] = qa
    return moves, starts, coverage, member_of, abandoned, gold


def assess_coverage(spans, t):
    # Walk backward from the issue clock, connecting preceding intervals.
    frontier = t
    connected = False
    for start, finish in reversed(spans):
        if start >= t:
            continue
        if (not connected and finish >= t) or (connected and finish + Decimal("0.10") >= frontier):
            frontier = min(frontier, start)
            connected = True
            if frontier <= t - 15:
                return True
    return False


def check_opportunities(path, shift, corpus, vocabulary, results, counts):
    expected = {(row.dialogue, row.target.key): row for row in results}
    seen = set()
    positive = negative = unknown = total_gold = 0
    near_wrong = primary_count = 0
    with ZipFile(path) as archive:
        for dialogue, quartet, fold in corpus:
            moves, starts, spans, memberships, abandoned, gold = load(archive, dialogue, shift)
            total_gold += len(gold)
            unique = Counter(row[3] for row in moves.values())
            for role in "fg":
                spans[role].sort()
                starts[role].sort()
            question_bank = [(mid, role, lo, hi, order) for mid, (role, label, bad, lo, hi, order) in moves.items()
                             if label in QUESTIONS and not bad and lo is not None and hi > lo]
            for mid, (role, label, bad, t, end, _) in moves.items():
                if t is None or end <= t or unique[t] != 1:
                    continue
                if not all(assess_coverage(spans[r], t) for r in "fg"):
                    continue
                candidates = sorted((t - finish, t - start, order, q)
                                    for q, rr, start, finish, order in question_bank
                                    if role != rr and 0 < t - finish <= 15)
                if not candidates:
                    continue
                key = (dialogue, mid)
                seen.add(key)
                row = expected[key]
                ids = tuple(item[3] for item in candidates)
                assert ids == tuple(m.key for m in row.candidates)
                assert (quartet, fold) == (row.quartet, row.fold)
                recreated = []
                for i, (lag, age, _, qa) in enumerate(candidates):
                    gam_a, gam_b = memberships[qa], memberships[mid]
                    if gold.get(mid) == qa:
                        y = 1
                        positive += 1
                    elif (not bad and label in vocabulary - {"uncodable"} and len(gam_a) == len(gam_b) == 1
                          and gam_a.isdisjoint(gam_b) and not (gam_a | gam_b) & abandoned):
                        y = 0
                        negative += 1
                    else:
                        y = -1
                        unknown += 1
                    recreated.append(y)
                    lo, hi = t - age, t - lag
                    a_role = moves[qa][0]
                    f = [int(role == "f"), float(min(t, 600) / 600),
                         math.log1p(float(lag)) / math.log(16),
                         math.log1p(float(min(age, 30))) / math.log(31)]
                    for left, right, closed in [(hi, t, False), (lo, hi, True), (t - 10, t, False)]:
                        for r in (a_role, role):
                            arr = starts[r]
                            n = (bisect_right(arr, right) if closed else bisect_left(arr, right))
                            f.append(min(20, n - bisect_right(arr, left)) / 20)
                    np.testing.assert_allclose(f, row.features[i], rtol=1e-13, atol=1e-13)
                assert tuple(recreated) == row.truth
                if 1 in recreated and len(recreated) >= 2:
                    primary_count += 1
                    near_wrong += recreated[0] != 1
    assert seen == set(expected)
    assert (total_gold, positive, negative, unknown, primary_count, near_wrong) == tuple(
        counts[k] for k in ("reference_links", "positives", "negatives", "unknown_pairs",
                            "primary_issues", "primary_nearest_wrong"))


def loss_gradient(beta, rows, ranking, penalty_strength):
    z = np.einsum("ij,j->i", rows.x, beta)
    shrink = beta * penalty_strength
    if not ranking:
        shrink[0] = 0
        p = expit(z)
        loss = np.sum(rows.row_weights * (np.logaddexp(0, (1 - 2 * rows.y) * z)))
    else:
        p = np.concatenate([softmax(cell) for cell in np.split(z, rows.starts[1:])])
        loss = -np.sum(rows.row_weights[rows.y == 1] * np.log(p[rows.y == 1]))
    g = np.einsum("i,ij->j", rows.row_weights * (p - rows.y), rows.x) + shrink
    return loss + np.sum(beta * shrink) / 2, g


def audit_models(training, testing, models, ranking, penalty_strength=0.01):
    # Weaker shrinkage makes held-out scores more sensitive to optimizer error.
    gtol = 1e-9 if penalty_strength == score.SENSITIVITY_PENALTY else 2e-8
    for train, test, beta in zip(training, testing, models):
        fit = minimize(loss_gradient, np.zeros(len(beta)), args=(train, ranking, penalty_strength),
                       method="BFGS", jac=True,
                       options={"gtol": gtol, "maxiter": 2000})
        if not fit.success or not np.isfinite(fit.x).all():
            raise AssertionError(f"Independent BFGS failed: {fit.message}")
        np.testing.assert_allclose(loss_gradient(beta, train, ranking, penalty_strength)[0],
                                   fit.fun, atol=2e-11, rtol=0)
        left, right = test.x @ beta, test.x @ fit.x
        if ranking:
            for lo, count in zip(test.starts, test.lengths):
                a, b = left[lo:lo + count], right[lo:lo + count]
                assert np.argmax(a) == np.argmax(b)
                np.testing.assert_allclose(softmax(a), softmax(b), atol=5e-6, rtol=0)
        else:
            baseline = np.average((expit(left) - test.y) ** 2, weights=test.row_weights)
            independently_fitted = np.average((expit(right) - test.y) ** 2, weights=test.row_weights)
            np.testing.assert_allclose(baseline, independently_fitted, atol=5e-8, rtol=0)


def main():
    args = score.arguments()
    results, cases = score.execute(args.archive, audit=audit_models, independent=check_opportunities,
                                   broad_penalty_sensitivity=args.broad_penalty_sensitivity)
    if args.cases and json.loads(args.cases.read_text(encoding="utf-8")) != cases:
        raise AssertionError("Private case replay mismatch")
    compact = {shift: {"counts": report["counts"],
                       "primary": report["primary"].get("paired_accuracy", report["primary"]["status"]),
                       "broad": report["broad"].get("paired_brier", report["broad"]["status"])}
               for shift, report in results.items()}
    if args.broad_penalty_sensitivity:
        for shift, report in results.items():
            sensitivity = report["broad_penalty_sensitivity"]
            compact[shift]["broad_penalty_sensitivity"] = {
                "penalty": sensitivity["penalty"],
                "paired_brier": sensitivity.get("paired_brier"),
                "status": sensitivity["status"],
            }
    print(json.dumps(compact, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
