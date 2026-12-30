"""Check the enumerated transitions with a closed-form recount."""
import csv
import io
import json
import subprocess
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

REVISION = "17a427defdd6b1d084c02b253203027dbef7eb91"


def read(name):
    data = subprocess.check_output(["git", "show", f"{REVISION}:experiments/{name}"])
    return csv.DictReader(io.StringIO(data.decode("utf-8")))


def classify(names, label):
    if not names:
        return "empty"
    if len(names) > 1:
        return "multi"
    return "hit" if names == {label} else "wrong"


def recount(cutoff, excluded):
    dates = defaultdict(list)
    for row in read("id-sourcebalance-sessions.csv"):
        if (
            row["mode"] == "full" and row["method"] == "original"
            and row["tag"] != "sw106a" and int(row["valid"]) >= cutoff
            and row["label"] not in excluded
        ):
            dates[row["date"]].append((row["tag"], row["label"]))
    available = defaultdict(set)
    witnessed = defaultdict(set)
    compatible = defaultdict(set)
    for row in read("id-sourcefrontier-distances.csv"):
        if row["batch"] != "original" or row["target"] in excluded:
            continue
        key = (row["day"], row["tag"])
        if row["mode"] == "photo":
            witnessed[key].add(row["target"])
        else:
            available[key].add(row["target"])
            if Fraction(row["distance"]) <= Fraction(1, 10):
                compatible[key].add(row["target"])
    by_date = {}
    for day, queries in dates.items():
        photos = {name for tag, _ in queries for name in witnessed[day, tag]}
        outsiders = {name for tag, _ in queries for name in available[day, tag]} - photos
        counts = Counter(
            queries=len(queries), swaps=len(photos) * len(outsiders),
            wrong_queries=0, wrong_swaps=0,
        )
        flips_by_removed_label = defaultdict(set)
        for tag, label in queries:
            within_radius = compatible[day, tag]
            baseline = classify(within_radius & witnessed[day, tag], label)
            counts[f"photo_{baseline}"] += 1
            counts[f"full_{classify(within_radius, label)}"] += 1
            if baseline == "hit":
                rivals = within_radius & outsiders
                other_removals = len(photos) - 1
                other_insertions = len(outsiders) - len(rivals)
                counts["hit_to_wrong"] += len(rivals)
                counts["hit_to_empty"] += other_insertions
                counts["hit_to_multi"] += other_removals * len(rivals)
                counts["hit_to_hit"] += other_removals * other_insertions
                counts["wrong_queries"] += bool(rivals)
                flips_by_removed_label[label].update(rivals)
        counts["wrong_swaps"] = sum(map(len, flips_by_removed_label.values()))
        by_date[day] = {key: value for key, value in counts.items() if value}
    return by_date


if __name__ == "__main__":
    score = Path(__file__).with_name("score.py")
    reported = json.loads(subprocess.check_output([sys.executable, "-I", str(score)]))
    for cutoff in (128, 16):
        for suffix, excluded in (("", set()), ("_exclude_5720", {"5720"})):
            day_counts = recount(cutoff, excluded)
            panel = reported[f"{cutoff}{suffix}"]
            nonzero = {
                day: {key: value for key, value in counts.items() if value}
                for day, counts in panel["by_date"].items()
            }
            assert day_counts == nonzero
            totals = Counter()
            for counts in day_counts.values():
                totals.update(counts)
            assert totals == Counter(panel["totals"])
            assert panel["dates"] == len(day_counts)
            remaining = [totals["hit_to_wrong"] - day.get("hit_to_wrong", 0)
                         for day in day_counts.values()]
            assert panel["omission_range"] == [min(remaining, default=0), max(remaining, default=0)]
    print("CHECK PASS: four panels, daily counts and omission ranges")
