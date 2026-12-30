import csv
from collections import Counter
import hashlib
from io import StringIO
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

BLOB = "70eb52a28c97acc112f5c9d93d14f6a95eee285d"
SHA256 = "d35dc3b7e2d525dd491daf484dfaddc26c6bace47f9aba18c7c728c94c310230"

QUERY = """
WITH spans AS (
    SELECT recorder, donor, level,
           CASE WHEN found = 'yes' AND steady >= 60 AND uneven >= 0.5
                AND uneven < 10 AND fit >= 70 THEN seconds END AS span
    FROM trials
)
SELECT CASE
    WHEN lo.span IS NULL AND hi.span IS NULL THEN 'neither'
    WHEN lo.span IS NULL THEN 'high_only'
    WHEN hi.span IS NULL THEN 'low_only'
    WHEN hi.span - lo.span >= hi.span / 10.0 THEN 'shorter'
    WHEN lo.span - hi.span >= lo.span / 10.0 THEN 'longer'
    ELSE 'small'
END
FROM spans lo JOIN spans hi USING (recorder, donor)
WHERE lo.level = ? AND hi.level = 20
"""


def main():
    raw = subprocess.check_output(["git", "cat-file", "blob", BLOB])
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Unexpected calibration bytes")

    def fields():
        for row in csv.DictReader(StringIO(raw.decode("utf-8"))):
            if row["kind"] == "fast" and row["version"] == "all":
                yield (
                    row["recorder"], row["recording"], int(row["level"]), row["found"],
                    *(float(row[name]) if row[name] else None
                      for name in ("steady", "uneven", "fit", "seconds")),
                )

    with sqlite3.connect(":memory:") as db:
        db.execute(
            "CREATE TABLE trials(recorder, donor, level, found, steady, uneven, fit, seconds)"
        )
        db.executemany("INSERT INTO trials VALUES (?, ?, ?, ?, ?, ?, ?, ?)", fields())
        independent = {
            level: Counter(category for (category,) in db.execute(QUERY, (level,)))
            for level in (14, 16)
        }

    score = Path(__file__).with_name("score.py")
    results = json.loads(subprocess.check_output([sys.executable, "-I", str(score)]))
    for level, rows in independent.items():
        result = results[str(level)]
        paired = rows["shorter"] + rows["longer"] + rows["small"]
        if rows != Counter(result["counts"]) or rows.total() != 66 or paired != result["eligible"]:
            raise ValueError(f"Independent category or denominator mismatch at {level} dB")
        print(
            f"{level} vs 20 dB: {rows['shorter']} shorter, {rows['longer']} longer; "
            f"{paired}/66 paired; {rows['low_only']} low only, "
            f"{rows['high_only']} high only, {rows['neither']} neither"
        )
    print("Independent SQL recount agrees on all categories at both levels.")


if __name__ == "__main__":
    main()
