"""Independently reconstruct file witnesses and interval grades using SQLite."""

from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import re
import runpy
import sqlite3
from decimal import Decimal


api = runpy.run_path(str(Path(__file__).with_name("score.py")))
layout = api["inventory_layout"]()
issues, pace = api["read_inputs"]()
mapped = {deployment for deployment, _ in layout.values()}

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE issue (id INTEGER PRIMARY KEY, deployment TEXT, start INTEGER, target INTEGER,
    status TEXT, leverage_integer INTEGER);
CREATE TABLE pace (deployment TEXT, start INTEGER, stems INTEGER, PRIMARY KEY (deployment, start));
CREATE TABLE manifest (deployment TEXT, start INTEGER, source TEXT, stem TEXT, valid INTEGER, line INTEGER);
CREATE INDEX manifest_starts ON manifest(deployment, start);
""")
db.executemany("INSERT INTO issue VALUES (?, ?, ?, ?, ?, ?)", [
    (i, issue.deployment, issue.time, issue.target, issue.status, int(issue.leverage * 10**8))
    for i, issue in enumerate(issues)
])
db.executemany("INSERT INTO pace VALUES (?, ?, ?)", [
    (deployment, time, len(stems)) for deployment, starts in pace.items()
    for time, stems in starts.items()
])

inventory = []
errors = []
for source, label, filename, line in api["inventory_rows"]():
    if (source, label) not in layout:
        continue
    deployment, directory = layout[source, label]
    parent, _, basename = filename.rpartition("/")
    canonical = re.sub(r"(?i)\.(wav|flac)$", "", basename).casefold()
    tags = [part for part in canonical.split(".") if re.fullmatch(r"\d{8}t\d{6}z", part)]
    if len(tags) != 1:
        errors.append((source, label, line))
        continue
    time = int(datetime.strptime(tags[0], "%Y%m%dt%H%M%Sz").replace(tzinfo=timezone.utc).timestamp())
    expected_recorder = api["DEPLOYMENTS"][deployment][2].casefold()
    valid = canonical.partition(".")[0] == expected_recorder and parent in {"", directory}
    inventory.append((deployment, time, source, canonical, int(valid), line))
db.executemany("INSERT INTO manifest VALUES (?, ?, ?, ?, ?, ?)", inventory)

db.executescript("""
CREATE TABLE relevant AS
SELECT DISTINCT m.* FROM issue i JOIN manifest m ON m.deployment = i.deployment
AND ((m.start > i.start + 720 AND m.start < i.start + 5400)
     OR m.start = i.start OR m.start = i.target);
CREATE TABLE verified AS
SELECT r.deployment, r.start, r.source,
    CASE WHEN MIN(r.valid) <> 1 OR COUNT(DISTINCT r.stem) <> 1
              OR COALESCE(p.stems, 0) > 1
         THEN 'ambiguous' ELSE r.source END AS grade
FROM relevant r LEFT JOIN pace p USING (deployment, start)
GROUP BY r.deployment, r.start, r.source;
CREATE INDEX verified_starts ON verified(deployment, start);
CREATE INDEX relevant_starts ON relevant(deployment, start);
""")
anchors_and_counts = db.execute("""
SELECT i.id,
    (SELECT COUNT(*) FROM pace p WHERE p.deployment = i.deployment
        AND p.start > i.start + 720 AND p.start < i.start + 5400) AS pace_count,
    EXISTS(SELECT 1 FROM verified v WHERE v.deployment = i.deployment AND v.start = i.start
        AND v.grade <> 'ambiguous') AS index_witness,
    CASE WHEN i.target IS NOT NULL THEN
        EXISTS(SELECT 1 FROM verified v WHERE v.deployment = i.deployment AND v.start = i.target
            AND v.grade <> 'ambiguous') END AS target_witness
FROM issue i ORDER BY i.id
""").fetchall()
grades = defaultdict(lambda: defaultdict(set))
locators = defaultdict(lambda: defaultdict(list))
for i, offset, grade in db.execute("""
SELECT i.id, v.start - i.start, v.grade
FROM issue i JOIN verified v ON v.deployment = i.deployment
AND v.start > i.start + 720 AND v.start < i.start + 5400
ORDER BY i.id, v.start, v.grade
"""):
    grades[i][offset].add(grade)
for i, offset, source, line in db.execute("""
SELECT i.id, r.start - i.start, r.source, r.line
FROM issue i JOIN relevant r ON r.deployment = i.deployment
AND r.start > i.start + 720 AND r.start < i.start + 5400
ORDER BY i.id, r.start, r.source, r.line
"""):
    locators[i][offset].append((source, line))

sql_decisions = []
for i, pace_count, index, target in anchors_and_counts:
    issue = issues[i]
    window = grades[i]
    flags = set().union(*window.values())
    if "detector_input" in flags:
        grade = "detector_input"
    elif "archive_list" in flags:
        grade = "archive_list"
    elif "ambiguous" in flags:
        grade = "ambiguous"
    else:
        grade = "no_attestation" if issue.deployment in mapped else "unmapped"
    observations = [
        (offset, issue.time + offset in pace[issue.deployment], tuple(sorted(at_start)),
         tuple(locators[i][offset]))
        for offset, at_start in sorted(window.items())
    ]
    sql_decisions.append((grade, pace_count, observations, bool(index),
                          bool(target) if target is not None else None))

verified, primary_mapped, main_errors = api["witnesses"](issues, pace)
main_decisions = api["classify"](issues, pace, verified, primary_mapped)
if errors != main_errors or sql_decisions != main_decisions or mapped != primary_mapped:
    mismatch = [i for i, (first, second) in enumerate(zip(sql_decisions, main_decisions, strict=True))
                if first != second]
    raise ValueError(f"SQL witness disagreement: rows {mismatch}, parse errors {errors} vs {main_errors}")

if len(issues) != 386 or sum(issue.status == "no_rows" for issue in issues) != 45:
    raise ValueError("Expected frozen parent cases")
summary = api["report"](issues, sql_decisions, errors)
primary = summary["groups"]["status"]["no_rows"]
witnessed, witnessed_units = db.execute("""
SELECT COUNT(*), SUM(i.leverage_integer) FROM issue i WHERE i.status = 'no_rows'
AND EXISTS (
    SELECT 1 FROM verified v WHERE v.deployment = i.deployment
    AND v.start > i.start + 720 AND v.start < i.start + 5400 AND v.grade <> 'ambiguous'
)
""").fetchone()
if (witnessed != sum(primary["grades"].get(grade, 0) for grade in ("detector_input", "archive_list"))
        or Decimal(witnessed_units or 0).scaleb(-8) != Decimal(primary["witnessed_no_rows_leverage"])):
    raise ValueError("SQL aggregate witness count or leverage disagrees")
print(f"SQLite agrees on status, grade, all file witnesses and locators for {len(issues)} issues.")
print(f"No pace rows: {primary['grades']}; distinct extra starts: {primary['distinct_extra_files']}.")
print(f"All issues: {summary['all']['index_witnesses']} issue starts and "
      f"{summary['all']['target_witnesses']} target starts attested.")
print("Independent comparisons use the same immutable inputs and are not encounter replications.")
