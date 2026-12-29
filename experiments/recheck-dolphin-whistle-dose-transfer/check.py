"""Independently reconstruct cases and refit the two transfer models."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import sqlite3
from collections import Counter, defaultdict

SHA256 = "85ed68d65fccc06bfa125f0a565e8c4743ad9082ac12091b387fe34c350dfe4b"
DYADS = ("CA", "DR")


def integer(value):
    try:
        return int(value)
    except ValueError:
        return -1


def load(path):
    payload = Path(path).read_bytes()
    if hashlib.sha256(payload).hexdigest() != SHA256:
        raise ValueError("Unexpected S2537K input digest")
    records = csv.reader(payload.decode("utf-8-sig").splitlines())
    cols = next(records)
    ordered = [cols.index(key) for key in (
        "pair", "id", "date", "sess", "phase2", "delay_interval", "delayed dolphin",
        "numberof whistles", "whistle presence (binary)", "outcome", "time between button press",
    )]
    database = sqlite3.connect(":memory:")
    database.execute("""CREATE TABLE trials
        (pair, id, day, session, phase INTEGER, delay INTEGER, role, count INTEGER,
         presence, outcome, gap REAL, PRIMARY KEY (pair, id))""")
    for row in records:
        pair, trial, day, session, phase, delay, role, count, flag, outcome, gap = (
            row[index] for index in ordered
        )
        try:
            gap = float(gap)
        except ValueError:
            gap = None
        if gap is not None and not math.isfinite(gap):
            gap = None
        delay = integer(delay)
        database.execute("INSERT INTO trials VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
            pair, trial, day, session, integer(phase), delay, role.strip() if delay else "",
            integer(count), flag, outcome, gap,
        ))
    return database


def comparisons(database, mode, original_support=None):
    database.execute("DROP TABLE IF EXISTS screened")
    gap_rule = """
      WHEN gap IS NULL OR gap < 0 THEN 'missing or invalid gap'
      WHEN outcome = 'Success' AND gap > 1 THEN 'success gap above 1 s'
      WHEN outcome = 'Failure' AND NOT (
        gap > 1 AND gap <= 3 OR ? AND pair = 'DR' AND id = '151' AND gap = 1
      ) THEN 'failure outside near-miss rule'
    """ if mode != "all" else ""
    database.execute(f"""
      CREATE TEMP TABLE screened AS
      SELECT *, CASE
        WHEN pair NOT IN ('CA', 'DR') OR id = '' OR day = '' OR session = ''
          THEN 'invalid trial context'
        WHEN outcome NOT IN ('Success', 'Failure') THEN 'unknown outcome'
        WHEN phase NOT BETWEEN 0 AND 4 THEN 'phase outside 0–4'
        WHEN delay NOT BETWEEN 0 AND 20 THEN 'delay outside 0–20'
        WHEN delay > 0 AND role = '' THEN 'missing delayed dolphin'
        WHEN count < 0 THEN 'invalid whistle count'
        {gap_rule} END AS reason
      FROM trials
    """, (mode == "near",) if gap_rule else ())
    support = original_support
    if support is None:
        support = list(database.execute("""
          SELECT phase, delay FROM screened WHERE reason IS NULL
          GROUP BY phase, delay HAVING COUNT(DISTINCT pair) = 2 ORDER BY phase, delay
        """))
    database.execute("DROP TABLE IF EXISTS shared")
    database.execute("CREATE TEMP TABLE shared (phase INTEGER, delay INTEGER)")
    database.executemany("INSERT INTO shared VALUES (?, ?)", support)
    database.execute("""
      UPDATE screened SET reason = 'phase and delay outside common support'
      WHERE reason IS NULL AND (phase, delay) NOT IN (SELECT phase, delay FROM shared)
    """)
    database.execute("DROP TABLE IF EXISTS blocks")
    database.execute("""
      CREATE TEMP TABLE blocks AS
      SELECT pair, day, session, phase, delay, role, COUNT(*) AS n,
        SUM(outcome = 'Success') AS wins, SUM(outcome = 'Failure') AS failures
      FROM screened WHERE reason IS NULL GROUP BY pair, day, session, phase, delay, role
    """)
    block_key = "(pair, day, session, phase, delay, role)"
    database.execute(f"""
      UPDATE screened SET reason = CASE WHEN {block_key} IN (
        SELECT pair, day, session, phase, delay, role FROM blocks WHERE wins > 0 AND failures > 0
      ) THEN 'scored' ELSE 'block with one endpoint' END WHERE reason IS NULL
    """)
    coverage = {pair: Counter() for pair in DYADS}
    dispositions = list(database.execute("SELECT pair, id, reason FROM screened ORDER BY pair, id"))
    for pair in DYADS:
        counts = coverage[pair]
        counts["row_dispositions"] = dict(Counter(reason for p, _, reason in dispositions if p == pair))
        (counts["flag_disagreements"],) = database.execute("""
          SELECT COUNT(*) FROM trials WHERE pair = ? AND count >= 0
          AND presence != CAST(count > 0 AS TEXT)
        """, (pair,)).fetchone()
        counts["common_blocks"], counts["common_rows"] = database.execute(
            "SELECT COUNT(*), COALESCE(SUM(n), 0) FROM blocks WHERE pair = ?", (pair,)
        ).fetchone()

    rows = database.execute("""
      SELECT s.pair, s.day, s.session, s.phase, s.delay, s.role, s.id, f.id, s.count, f.count
      FROM screened s JOIN screened f USING (pair, day, session, phase, delay, role)
      WHERE s.reason = 'scored' AND f.reason = 'scored'
        AND s.outcome = 'Success' AND f.outcome = 'Failure'
      ORDER BY s.pair, s.day, s.session, s.phase, s.delay, s.role, s.id, f.id
    """)
    by_pair = {pair: defaultdict(dict) for pair in DYADS}
    for pair, day, session, phase, delay, role, win_id, fail_id, win, fail in rows:
        block = by_pair[pair][day].setdefault((session, phase, delay, role), [])
        block.append((win_id, fail_id, win, fail))
    for pair in DYADS:
        counts = coverage[pair]
        days = by_pair[pair]
        counts["days"] = len(days)
        for daily in days.values():
            day_changes = False
            for members in daily.values():
                counts["blocks"] += 1
                counts["successes"] += len({win_id for win_id, _, _, _ in members})
                counts["failures"] += len({fail_id for _, fail_id, _, _ in members})
                counts["comparisons"] += len(members)
                for _, _, win, fail in members:
                    if win > 0 and fail > 0:
                        counts["positive_comparisons"] += 1
                        if win != fail:
                            counts["different_positive_counts"] += 1
                            day_changes = True
            counts["dose_days"] += day_changes
    return support, coverage, by_pair, dispositions


def weights(blocks, positive=False):
    retained = []
    for members in blocks.values():
        selected = [(win, fail) for _, _, win, fail in members if not positive or (win and fail)]
        if selected:
            retained.append(Counter(selected))
    table = Counter()
    for block in retained:
        denominator = sum(block.values()) * len(retained)
        for (win, fail), count in block.items():
            table[features(win, fail)] += count / denominator
    return table


def features(win, fail):
    presence = int(bool(win)) - int(bool(fail))
    win_value = math.log1p(win) - math.log(2) if win else 0.0
    fail_value = math.log1p(fail) - math.log(2) if fail else 0.0
    return presence, win_value - fail_value


def combine(daily):
    merged = Counter()
    for row in daily:
        for feature, weight in row.items():
            merged[feature] += weight / len(daily)
    return [(x, y, weight) for (x, y), weight in merged.items()]


def objective(beta, samples):
    a, b = beta
    vals = [(a*x + b*y, weight) for x, y, weight in samples]
    return math.fsum(w * (math.log1p(math.exp(-abs(z))) - min(0.0, z)) for z, w in vals)


def solve(samples, count_model):
    # Univariate Newton steps on one coefficient at a time; independent of the joint Hessian fit.
    beta = [0.0, 0.0]
    for _ in range(300):
        for index in range(2 if count_model else 1):
            for _ in range(60):
                first = 0.01 * beta[index]
                second = 0.01
                for x, y, weight in samples:
                    col = (x, y)[index]
                    p = 1 / (1 + math.exp(beta[0]*x + beta[1]*y))
                    first -= weight * p * col
                    second += weight * p * (1-p) * col**2
                if abs(first) < 1e-12:
                    break
                beta[index] -= min(1.0, max(-1.0, first / second))
            else:
                raise ArithmeticError("Coordinate update failed")
        # The last coordinate update can disturb an earlier converged gradient.
        grad = [0.01 * value for value in beta]
        for x, y, weight in samples:
            tail = weight / (1 + math.exp(beta[0]*x + beta[1]*y))
            grad[0] -= x * tail
            grad[1] -= y * tail
        if max(abs(v) for v in grad[:2 if count_model else 1]) < 1e-10:
            return tuple(beta)
    raise ArithmeticError("Coordinate optimizer failed to converge")


def evaluate(donor, target, positive=None):
    if not donor or not target:
        return None
    training = combine(donor)
    coefficients = solve(training, False), solve(training, True)
    testing = combine(target)
    binary, dose = [objective(beta, testing) for beta in coefficients]
    positive_gain = None
    if positive:
        testing_positive = combine(positive)
        positive_gain = objective(coefficients[0], testing_positive) - objective(coefficients[1], testing_positive)
    return dict(presence_loss=binary, count_loss=dose, both_whistled_gain=positive_gain,
                presence_beta=coefficients[0][:1], count_beta=coefficients[1],
                gain=binary-dose, presence_gain=math.log(2)-binary)


def interval(values):
    if not values:
        return [None, None]
    values.sort()
    points = []
    for tail in (0.0125, 0.9875):
        fraction, ordinal = math.modf((len(values)-1)*tail)
        floor, ceil = int(ordinal), math.ceil(ordinal + fraction)
        points.append((1-fraction)*values[floor]+fraction*values[ceil])
    return points


def analyze(db, mode, original_support=None):
    support, coverage, pairs, rows = comparisons(db, mode, original_support)
    days = {pair: {day: weights(blocks) for day, blocks in sorted(pairs[pair].items())} for pair in DYADS}
    directions = {}
    misses = []
    for a, b in (DYADS, DYADS[::-1]):
        positives = [w for day in pairs[b].values() if (w := weights(day, positive=True))]
        result = evaluate(list(days[a].values()), list(days[b].values()), positives)
        directions[f"{a}->{b}"] = result
        if result is None:
            continue
        ranks = Counter()
        for day in pairs[b].values():
            for block in day.values():
                for win_id, fail_id, win, fail in block:
                    x, y = features(win, fail)
                    labels = []
                    for name in ("presence_beta", "count_beta"):
                        beta = result[name]
                        z = beta[0]*x + (beta[1]*y if len(beta) > 1 else 0)
                        label = "miss" if z < 0 else "hit" if z > 0 else "tie"
                        labels.append(label)
                        ranks[f"{name}:{label}"] += 1
                    if labels != ["hit", "hit"]:
                        misses.append([b, win_id, fail_id, *labels])
        result["comparison_ranks"] = dict(ranks)
    if mode == "near":
        randomizer = random.Random(2537)
        outcomes = {d: [] for d in directions}
        for _ in range(2000):
            sample = {}
            for pair in DYADS:
                source = list(days[pair].values())
                sample[pair] = [source[randomizer.randrange(len(source))] for _ in source]
            for a, b in (DYADS, DYADS[::-1]):
                try:
                    point = evaluate(sample[a], sample[b])
                except ArithmeticError:
                    point = None
                if point:
                    outcomes[f"{a}->{b}"].append(point["gain"])
        eligible = all(c["days"] >= 6 and c["dose_days"] >= 3 for c in coverage.values())
        for a, b in (DYADS, DYADS[::-1]):
            name = f"{a}->{b}"
            evaluated = directions[name]
            if evaluated is None:
                continue
            omitted = []
            for pair in DYADS:
                for day in sorted(days[pair]):
                    leave_a = [w for label, w in days[a].items() if (a, label) != (pair, day)]
                    leave_b = [w for label, w in days[b].items() if (b, label) != (pair, day)]
                    point = evaluate(leave_a, leave_b)
                    omitted.append([pair, day, point["gain"] if point else None])
            gains = [row[2] for row in omitted if row[2] is not None]
            lo, hi = interval(outcomes[name])
            failures = 2000 - len(outcomes[name])
            verdict = "unresolved" if eligible else "insufficient coverage"
            if eligible and failures == 0 and gains and len(gains) == len(omitted):
                if lo > 0 and min(gains) > 0:
                    verdict = "supports gain"
                if hi <= 0 and max(gains) <= 0:
                    verdict = "fails positive gain"
            evaluated.update(
                interval=[lo, hi], failed_draws=failures, omissions=omitted,
                eligible_for_verdict=eligible, verdict=verdict,
                omission_range=[min(gains), max(gains)] if gains else None,
            )
    aggregate = {"support": support, "coverage": coverage, "directions": directions}
    return aggregate, {"rows": rows, "misses_and_ties": sorted(misses)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--cases", type=Path, help="compare the independent replay to this private case file")
    args = parser.parse_args()
    with load(args.csv) as db:
        near, near_cases = analyze(db, "near")
        broad, broad_cases = analyze(db, "all")
        drop, drop_cases = analyze(db, "drop", near["support"])
    if args.cases:
        expected = json.loads(args.cases.read_text(encoding="utf-8"))
        for mode, cases in (("near", near_cases), ("all", broad_cases), ("drop_rounded", drop_cases)):
            decoded = json.loads(json.dumps(cases))
            if any(sorted(expected[mode][key]) != sorted(decoded[key]) for key in decoded):
                raise ValueError(f"Independent cases disagree for {mode}")
    print(json.dumps({"near": near, "all": broad, "drop_rounded": drop},
                     indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
