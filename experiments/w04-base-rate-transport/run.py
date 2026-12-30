"""Score probability transport on the published W04 date counts."""

import csv
import hashlib
import json
import random
import subprocess
from statistics import mean

PIN = "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/fourth-by-day.csv"
DIGEST = "3de3ff597dc7d3962c66cfab909993a2fbf16572fb127cbcf119f39296637843"
SOURCES = {"Dominica", "historical", "May", "birth"}
MODELS = ("absolute", "adjusted", "local")
FIELDS = ("sharp", "sharp_seven", "mild", "mild_seven")


def read_counts():
    raw = subprocess.check_output(["git", "show", PIN])
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("W04 date table digest mismatch")
    rows = []
    for row in csv.DictReader(raw.decode("utf-8").splitlines()):
        if row["source"] not in SOURCES or row["date"] == "2014-04-16":
            continue
        for field in FIELDS:
            row[field] = int(row[field])
        if not (0 <= row["sharp_seven"] <= row["sharp"] and
                0 <= row["mild_seven"] <= row["mild"]):
            raise ValueError("Invalid W04 counts")
        rows.append(row)
    if len({row["date"] for row in rows}) != len(rows):
        raise ValueError("Duplicate retained date")
    return sorted(rows, key=lambda row: row["date"])


def pooled(rows, opening):
    count = sum(row[opening] for row in rows)
    if not count:
        raise ValueError("Empty training pool")
    reached = sum(row[opening + "_seven"] for row in rows)
    return (reached + 0.5) / (count + 1)


def odds(probability):
    return probability / (1 - probability)


def forecast(rows):
    results = []
    for row in rows:
        if row["source"] == "birth" or not row["sharp"]:
            continue
        external = [other for other in rows if other["source"] != row["source"]]
        local = [other for other in rows if other["source"] == row["source"]
                 and other["date"] != row["date"]]
        sharp_rate = pooled(external, "sharp")
        mild_rate = pooled(external, "mild")
        local_rate = pooled(local, "mild")
        adjusted_odds = odds(local_rate) * odds(sharp_rate) / odds(mild_rate)
        probabilities = (sharp_rate, adjusted_odds / (1 + adjusted_odds), local_rate)
        n, y = row["sharp"], row["sharp_seven"]
        losses = [(y * (1 - p) ** 2 + (n - y) * p ** 2) / n for p in probabilities]
        results.append({
            "date": row["date"], "source": row["source"], "n": n, "y": y,
            "p": dict(zip(MODELS, probabilities)), "loss": dict(zip(MODELS, losses)),
        })
    return results


def means(rows):
    return {model: mean(row["loss"][model] for row in rows) for model in MODELS}


def intervals(rows, candidate, rival):
    gains = [row["loss"][rival] - row["loss"][candidate] for row in rows]
    rng = random.Random(261229)
    draws = sorted(mean(rng.choices(gains, k=len(gains))) for _ in range(10_000))
    return [draws[249], draws[9749]]


def analyze(rows):
    main = forecast(rows)
    largest = min(main, key=lambda row: (-row["n"], row["date"]))["date"]
    without_birth = forecast([row for row in rows if row["source"] != "birth"])
    without_largest = forecast([row for row in rows if row["date"] != largest])
    average, birth_sensitivity, date_sensitivity = map(
        means, (main, without_birth, without_largest))
    n = sum(row["n"] for row in main)
    candidate = min(MODELS, key=average.__getitem__)
    limits = {rival: intervals(main, candidate, rival)
              for rival in MODELS if rival != candidate}
    supported = n >= 30 and len(main) >= 5 and all(
        average[rival] > average[candidate] and limits[rival][0] > 0
        and birth_sensitivity[rival] > birth_sensitivity[candidate]
        and date_sensitivity[rival] > date_sensitivity[candidate]
        for rival in limits)
    return {
        "dates": main,
        "counts": {
            source: {field: sum(row[field] for row in rows if row["source"] == source)
                     for field in FIELDS}
            for source in sorted(SOURCES)
        },
        "mean": average,
        "mean_by_source": {
            source: means([row for row in main if row["source"] == source])
            for source in sorted({row["source"] for row in main})
        },
        "without_birth": birth_sensitivity, "largest": largest,
        "without_largest": date_sensitivity, "best": candidate,
        "limits": limits, "verdict": candidate if supported else "unresolved",
    }


if __name__ == "__main__":
    print(json.dumps(analyze(read_counts()), indent=2))
