"""Export frozen cycle summaries from the incremental JSONL stream."""
import csv
import json
import sys


def flatten(record):
    row = {}
    for key, value in record.items():
        if key in ("kind", "case_gains"):
            continue
        if isinstance(value, dict):
            row.update({f"{key}_{k}": v for k, v in value.items()})
        elif key == "wtl":
            row.update(zip(("wins", "ties", "losses"), value, strict=True))
        else:
            row[key] = value
    return {k: format(v, ".10g") if isinstance(v, float) else v
            for k, v in row.items()}


if __name__ == "__main__":
    records = [flatten(r) for r in map(json.loads, sys.stdin) if r["kind"] == "summary"]
    if [r["cycle"] for r in records] != list(range(1, 2001)):
        sys.exit("Expected one ordered summary per cycle, 1 through 2000")
    writer = csv.DictWriter(sys.stdout, fieldnames=records[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
