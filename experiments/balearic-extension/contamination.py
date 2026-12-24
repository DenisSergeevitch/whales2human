"""Post hoc S782M contamination sensitivity for the locked Balearic panels."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from runpy import run_path


HERE = Path(__file__).resolve().parent


def check(old_path, new_path):
    primary = run_path(str(HERE / "run.py"))
    old = primary["load"](old_path, True)
    new = primary["load"](new_path, False)
    legacy, linked = primary["lineage"](old, new)
    if linked["missing"] or linked["discordant"]:
        raise ValueError("S782M linkage failed")
    with new_path.open(encoding="utf-8-sig", newline="") as source:
        flags = {r["codanum"].strip(): r["codacontam"]
                 for r in csv.DictReader(source) if r["loc"] == "BAL"}
    if new.keys() != flags.keys() or set(flags.values()) - {"clean", "contam"}:
        raise ValueError("unexpected flag coverage")
    kept = primary["collapse"](primary["eligible"](new.values(), True))
    cases = {}
    for label, want_legacy in (("legacy", True), ("separated", False)):
        full = [r for r in kept if (r.day in legacy) == want_legacy]
        cases[label] = full
        cases[f"{label} clean"] = [r for r in full if flags[r.key] == "clean"]

    independent = run_path(str(HERE / "check.py"))
    digest_a, digest_b = primary["HASHES"]
    a = independent["inventory"](old_path, "recloc", digest_a)
    b = independent["inventory"](new_path, "loc", digest_b)
    alternative_days, alternative_links = independent["measure_links"](a, b)
    assert alternative_days == legacy and alternative_links == linked
    with new_path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source)
        columns = next(rows)
        loc, key, flag = map(columns.index, ("loc", "codanum", "codacontam"))
        clean = {row[key].strip() for row in rows if row[loc] == "BAL" and row[flag] == "clean"}
    first = {}
    for key, (day, gaps) in b.items():
        if len(gaps) >= 4 and independent["complete"](gaps):
            first.setdefault((day, gaps), key)

    for label, sample in cases.items():
        expected, _ = primary["scores"](sample)
        independent_rows = [(day, gaps) for (day, gaps), key in first.items()
                            if (day in alternative_days) == label.startswith("legacy")
                            and (not label.endswith("clean") or key in clean)]
        observed = independent["estimate"](independent_rows)
        independent["compare"](json.loads(json.dumps(expected, default=float)), observed, label)
        early, median = (float(observed["errors"][name]) for name in ("early", "median"))
        lo, hi = map(float, observed["interval"])
        print(f"{label}: {observed['calls']} codas / {observed['dates']} dates / {observed['years']} years; "
              f"early {early:.5f} ms; median {median:.5f} ms; gain {float(observed['gain']):+.5f} ms; "
              f"paired-year interval [{lo:+.5f}, {hi:+.5f}] ms")
        if label == "separated clean":
            print("  clean separated year gains and omissions (ms): " + "; ".join(
                f"{year} {float(year_values[2]):+.5f} / {float(year_values[3]):+.5f}"
                for year, year_values in observed["year_summary"].items()))

    for label in ("legacy", "separated"):
        flagged = [r for r in cases[label] if flags[r.key] == "contam"]
        wins = sum(loss[1] < loss[2] for loss in map(primary["errors"], flagged))
        alternate_flagged = [(day, gaps) for (day, gaps), key in first.items()
                             if (day in alternative_days) == (label == "legacy") and key not in clean]
        verifier_losses = [independent["loss"](gaps) for _, gaps in alternate_flagged]
        verifier_wins = sum(loss[1] < loss[2] for loss in verifier_losses)
        assert len(alternate_flagged) == len(flagged) and verifier_wins == wins
        years = Counter(r.day.year for r in flagged)
        print(f"{label} flagged: {len(flagged)} codas across {len({r.day for r in flagged})} dates; "
              f"early-mean wins {wins}; by year {dict(sorted(years.items()))}")
    print("Independent exact-rational replay agrees.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("idcall", type=Path)
    parser.add_argument("s782m", type=Path)
    args = parser.parse_args()
    check(args.idcall, args.s782m)
