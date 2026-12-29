"""Replay #3045 on hash-checked working files and strengthen its gap bound."""
from collections import Counter
from itertools import groupby
from pathlib import Path
import runpy
import sqlite3

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "experiments/recheck-slow-listener-prefix"


def bound(counts, pace):
    positive = [i for i, value in enumerate(pace) if value]
    runs = 0
    for i in positive:
        if not i or not pace[i-1] or not counts[2*i-1] or not counts[2*i]:
            runs += 1
    return 3 * len(positive) + runs


def verify(cases, bounds):
    # Second selector and gap calculation. Count four per positive bin,
    # subtracting each boundary that permits overlap.
    check = runpy.run_path(str(PARENT / "check.py"))
    db = sqlite3.connect(":memory:")
    db.executescript(check["SCHEMA"])
    check["load"].__globals__["source"] = lambda path: (ROOT / path).read_bytes()
    check["load"](db)
    assert sorted(db.execute(check["QUERY"])) == sorted(tuple(c.audit_row()) for c in cases)
    for c in cases:
        n, = db.execute("""
            SELECT sum(4 - EXISTS (
                SELECT 1 FROM pacebin q
                WHERE q.season=p.season AND q.id=p.id AND q.step=p.step+1
                AND q.pace>0 AND (q.step+1)*10000<=b.begin-5
                AND (SELECT count(*) FROM clickbin x WHERE x.season=p.season
                     AND x.id=p.id AND x.step IN (2*p.step+1,2*p.step+2)
                     AND x.count>0)=2))
            FROM pacebin p JOIN bout b ON b.season=p.season
            WHERE p.season=? AND b.id=? AND p.id=? AND p.pace>0
              AND (p.step+1)*10000<=b.begin-5
        """, (c.season, c.bout, c.row)).fetchone()
        assert (n or 0) == bounds[c]
    # Eight clicks at 5,...,12 seconds: endpoints 7,8,9 and 10,11,12.
    assert bound([0, 5, 3, 0], [1000, 1000]) == 7
    assert bound([5, 0, 5, 0], [1000, 1000]) == 8
    print("SQLite and chain checks passed", len(cases))


def score(rows):
    if not rows:
        return "NA"
    return f"{sum(c.post-c.pre for c in rows)/(12*len(rows)):+.6f}"


def report(rows, bounds):
    old = [c for c in rows if c.group == "certified"]
    added = [c for c in rows if c.group != "certified" and
             c.clicks_lower >= 30 and bounds[c] >= 20]
    for label, sample in [("all", rows), ("old", old), ("added", added),
                          ("revised", old + added)]:
        weeks = {c.week for c in sample}
        print(label, len(sample), "files", len({c.recording for c in sample}),
              "dates", len({c.date for c in sample}), "weeks", len(weeks), score(sample))
        if sample:
            deleted = [[c for c in sample if c.week != w] for w in weeks]
            scores = [score(x) for x in deleted]
            limits = ("NA", "NA") if "NA" in scores else (
                min(scores, key=float), max(scores, key=float))
            print("delete week: n", min(map(len, deleted)), max(map(len, deleted)),
                  "scores", *limits)
    print("date cases old added total_score revised_score")
    for date, group in groupby(sorted(rows, key=lambda c: c.date), key=lambda c: c.date):
        day = list(group)
        a = [c for c in day if c in old]
        b = [c for c in day if c in added]
        print(date, len(day), len(a), len(b), score(day), score(a+b))
    print("season bout listener (zero-based data rows) lower_clicks old_gap new_gap E B A")
    for c in rows:
        if c.clicks_lower >= 30 and c.gaps_lower == 18:
            print(c.season, c.bout, c.row, c.clicks_lower, 18, bounds[c],
                  c.earlier, c.before, c.after)


def main():
    parent = runpy.run_path(str(PARENT / "score.py"))
    tables = parent["tables"]
    tables.__globals__["blob"] = lambda path: (ROOT / path).read_bytes()
    data = tables()
    cases, inventory = parent["select"](data)
    bounds = {}
    for c in cases:
        row = data[c.season, "listeners"][c.row]
        begin = data[c.season, "bouts"][c.bout]["begin"]
        cutoff = parent["centiseconds"](begin)*10 - 5
        counts = [int(v, 36) for v in row["clicks_in_5s"][:cutoff//5000]]
        pace = list(map(int, row["pace_in_10s_ms"].split()[:cutoff//10000]))
        bounds[c] = bound(counts, pace)
    verify(cases, bounds)
    print(inventory)
    for years in [(2022, 2024), (2022,), (2024,), (2023,)]:
        rows = [c for c in cases if c.season in years]
        print(years, Counter(c.group for c in rows))
        report(rows, bounds)


if __name__ == "__main__":
    main()
