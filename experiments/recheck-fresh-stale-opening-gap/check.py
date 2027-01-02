"""Independent SQLite window reconstruction and weighted ridge normal equations."""
import argparse
from collections import Counter, defaultdict
import csv
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import sqlite3

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PRIMARY = dict(zip(
    "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 2016-05-12 2016-05-13".split(),
    "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw115b sw133a sw134a".split()))
MODELS = ("persistence", "history", "stale", "fresh")

def parse_number(raw):
    try:
        val = float(raw)
    except (ValueError, TypeError):
        return None
    return val if math.isfinite(val) else None

def dataset(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise RuntimeError("S19A release mismatch")
    all_ids, primary_ids = defaultdict(set), defaultdict(set)
    inserts = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), start=2):
            tag = row["Tag"].strip()
            day = (dt.date(int(row["Date"].strip()[-4:]), 1, 1) +
                   dt.timedelta(int(tag[2:5]) - 1)).isoformat()
            if day not in PRIMARY:
                raise ValueError("Unexpected date")
            explicit = row["Date"].strip().split("-")
            if len(explicit) == 3 and all(v.isdecimal() for v in explicit):
                d, m, y = map(int, explicit)
                if dt.date(y, m, d).isoformat() != day:
                    raise ValueError("Date mismatch")
            focal, whale, wearer, start, clicks, gap = (parse_number(row[name]) for name in
                                                       ("Focal", "Whale", "IDN", "TsTo", "nClicks", "ICI1"))
            if not ((focal, whale) == (1, 1) or (focal == 0 and whale is not None and
                                                  whale >= 2 and int(whale) == whale)):
                whale = None
            primary = PRIMARY[day] == tag
            if whale == 1 and wearer is not None and wearer > 0 and wearer != 9999 and wearer == int(wearer) and tag != "sw133b":
                all_ids[day].add(int(wearer))
                if primary:
                    primary_ids[day].add(int(wearer))
            labels = row["REC"].strip(), row["Bout"].strip()
            if primary and not any(s.lower() in ("", "nan", "none", "null") for s in labels):
                valid_gap = gap if clicks is not None and clicks >= 2 and gap is not None and gap > 0 else None
                inserts.append((line, day, *labels, start, whale, valid_gap))
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE marks(id INTEGER PRIMARY KEY, day, rec, bout, t REAL, role REAL, gap REAL)")
    db.executemany("INSERT INTO marks VALUES (?,?,?,?,?,?,?)", inserts)
    return db, all_ids, primary_ids

QUERY = """
WITH clean AS (
  SELECT day,rec,bout FROM marks GROUP BY day,rec,bout
  HAVING count(*) = count(DISTINCT t)
), ordered AS (
  SELECT *, lag(id,1) OVER by_role AS a0, lag(id,2) OVER by_role AS a1,
            lead(id) OVER in_bout AS b
  FROM marks JOIN clean USING(day,rec,bout)
  WINDOW by_role AS (PARTITION BY day,rec,bout,role ORDER BY t),
         in_bout AS (PARTITION BY day,rec,bout ORDER BY t)
), potential AS (
  SELECT o.*,
    (SELECT w.id FROM marks w WHERE w.day=o.day AND w.rec=o.rec AND w.bout=o.bout
      AND w.role=1 AND w.t<o.t ORDER BY w.t DESC LIMIT 1) AS b0,
    (SELECT w.id FROM marks w WHERE w.day=o.day AND w.rec=o.rec AND w.bout=o.bout
      AND w.role=1 AND w.t<o.t ORDER BY w.t DESC LIMIT 1 OFFSET 1) AS b1
  FROM ordered o WHERE o.role>=2 AND o.gap IS NOT NULL
)
SELECT p.day,p.id,a0.id,a1.id,b0.id,b1.id,b.id,p.t,p.gap,a0.t,a0.gap,a1.gap,b0.t,b0.gap,b1.t,b1.gap,b.t,b.gap,
       (SELECT count(*) FROM marks m WHERE m.day=p.day AND m.rec=p.rec AND m.bout=p.bout
          AND m.role=1 AND m.t>=p.t-16 AND m.t<p.t),
       (SELECT count(*) FROM marks m WHERE m.day=p.day AND m.rec=p.rec AND m.bout=p.bout
          AND (m.role IS NULL OR m.role!=1) AND m.t>=p.t-16 AND m.t<p.t)
FROM potential p
JOIN marks a0 ON p.a0=a0.id JOIN marks a1 ON p.a1=a1.id
JOIN marks b0 ON p.b0=b0.id JOIN marks b1 ON p.b1=b1.id JOIN marks b ON p.b=b.id
WHERE b.role=1 AND b.gap IS NOT NULL AND b.t-(p.t+p.gap) BETWEEN 0.10 AND 10
  AND a0.t+a0.gap < p.t AND a1.t+a1.gap < p.t AND b0.t+b0.gap < p.t AND b1.t+b1.gap < p.t
  AND p.t-a0.t<=60 AND p.t-a1.t<=60 AND p.t-b0.t<=60 AND p.t-b1.t<=60
ORDER BY p.day,p.id
"""

def rows(db, exclude_ambiguous=False):
    query = QUERY
    if exclude_ambiguous:
        query = query.replace("ORDER BY p.day,p.id",
                              "AND NOT (p.day='2015-03-02' AND p.rec='sw061b00' AND p.role=2) "
                              "ORDER BY p.day,p.id")
    for line in db.execute(query):
        day, *ids = line[:7]
        at, ag, a0t, a0g, a1g, b0t, b0g, b1t, b1g, bt, bg, own, other = line[7:]
        yield day, ids, bg, b0g, [math.log(b0g), math.log(b1g), math.log(a0g),
                                  *map(math.log1p, (at-b0t, at-a0t, b0t-b1t, own, other)),
                                  math.log(a0g/a1g), math.log(ag/a0g)]

def predict(training, score, choice):
    count = Counter(item[0] for item in training)
    weights = np.array([1/(len(count)*count[item[0]]) for item in training])
    values = np.array([item[4] for item in training])[:, choice].T
    testing = np.array([item[4] for item in score])[:, choice].T
    means = (values * weights).sum(axis=1)
    centered = values - means[:, None]
    sd = np.sqrt((centered**2 * weights).sum(axis=1))
    nonconstant = np.array([len(set(row)) != 1 for row in values])
    scale = np.where(nonconstant, sd, 1)
    stable = (centered / scale[:, None]) * nonconstant[:, None]
    testing = ((testing - means[:, None]) / scale[:, None]) * nonconstant[:, None]
    response = np.log([item[2] for item in training])
    intercept = float(np.sum(weights * response))
    lhs = (stable * weights) @ stable.T + 0.1 * np.eye(len(choice))
    rhs = stable @ (weights * (response - intercept))
    beta = np.linalg.solve(lhs, rhs)
    return np.exp(intercept + beta @ testing)

def close(test, expected, text):
    if not math.isclose(test, expected, abs_tol=1e-9, rel_tol=0):
        raise AssertionError(f"{text}: {test} vs {expected}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("summary", type=Path)
    parser.add_argument("details", type=Path)
    parser.add_argument("--exclude-ambiguous-cue", action="store_true")
    args = parser.parse_args()
    db, all_ids, primary_ids = dataset(args.source)
    summary = json.loads(args.summary.read_text(encoding="utf-8-sig"))
    all_cases = list(rows(db))
    restricted = list(rows(db, exclude_ambiguous=True))
    cases = restricted if args.exclude_ambiguous_cue else all_cases
    if (summary["excluded_ambiguous_cues"] != args.exclude_ambiguous_cue or
            summary["ambiguous_cue_count"] != len(all_cases) - len(restricted)):
        raise AssertionError("Ambiguous cue screening differs")
    details = {tuple(r["lines"]): r for r in json.loads(args.details.read_text(encoding="utf-8-sig"))}
    if dict(Counter(r[0] for r in cases)) != summary["resolved_by_date"]:
        raise AssertionError("Per-date resolved case counts differ")
    eligible = {d for d, ids in primary_ids.items() if len(ids) == 1}
    if eligible != set(summary["identified_dates"]):
        raise AssertionError("Wearer ID eligibility differs")
    generated = set()
    differences = []
    for day in sorted(eligible):
        train = [r for r in cases if r[0] in eligible and r[0]!=day and all_ids[day].isdisjoint(all_ids[r[0]])]
        score = [r for r in cases if r[0]==day]
        if not score or len({r[0] for r in train}) < 3:
            continue
        if sorted({r[0] for r in train}) != summary["folds"][day]["training_dates"]:
            raise AssertionError("Training fold differs")
        base = list(range(8))
        columns = (base, base+[8], base+[9])
        fixed = [[r[3] for r in score]] + [predict(train, score, cols) for cols in columns]
        predictions = dict(zip(MODELS, fixed))
        direction_counts = Counter()
        for case, stale, fresh in zip(score, predictions["stale"], predictions["fresh"]):
            signs = [0 if abs(gap - case[3]) <= 1e-12 else (1 if gap > case[3] else -1)
                     for gap in (case[2], stale, fresh)]
            truth, old, new = signs
            if not all(signs):
                direction_counts["ties"] += 1
            elif old != new:
                direction_counts["disagreements"] += 1
                direction_counts["fresh_correct"] += truth == new
                direction_counts["stale_correct"] += truth == old
        if dict(direction_counts) != summary["main"]["dates"][day]["directions"]:
            raise AssertionError("Directional counts differ")
        for model, forecasts in predictions.items():
            errors = []
            for r, p in zip(score, forecasts):
                key = tuple(r[1])
                generated.add(key)
                expected = details[key]
                close(r[2], expected["observed_s"], "truth")
                close(p, expected["predicted_s"][model], "prediction")
                differences.append(abs(p - expected["predicted_s"][model]))
                errors.append(1000*abs(p-r[2]))
            close(math.fsum(errors)/len(errors), summary["main"]["dates"][day][model], "date MAE")
    if generated != set(details):
        raise AssertionError("Scored row IDs differ")
    print(f"PASS: {len(cases)} resolved cases; {len(generated)} scored row tuples; "
          f"four predictions and date MAEs agree; max prediction delta {max(differences, default=0):.3g} s.")

if __name__ == "__main__":
    main()
