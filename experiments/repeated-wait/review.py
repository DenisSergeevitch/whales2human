"""Print a data-free recount, or remake the two review tables from --details."""
import argparse
import ast
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

EXCLUDE = ["edge", "no alternating A", "source", "copy", "due"]
STATUS = ["early", "missing", "disputed", "scored"]


def remake(dest, logs):
    def seconds(triple):
        return "-" if triple == "-" else f"{int(triple.split(',')[0])/50000:.5f}"

    with (dest/"coverage.tsv").open("w", newline="") as a, (dest/"calls.tsv").open("w", newline="") as b:
        coverage, calls = [csv.writer(f, delimiter="\t", lineterminator="\n") for f in (a, b)]
        keys = ["triples", "four", "conflict", "irregular", "regular", *EXCLUDE, "prefix", *STATUS]
        coverage.writerow(["file", "reference", "second", "third", *keys,
                           "shift_regular", "shift_prefix", "shift_scored"])
        calls.writerow(["file", "status", "b_prev_s", "a0_s", "b0_s", "a1_s", "candidate_s",
                        "own_ms", "wait_ms", "gap_ms", "saving_ms", "clean", "hidden_s"])
        for log in logs:
            for line in log.read_text(encoding="utf-8-sig").splitlines():
                if " peaks " in line:
                    name, _, x, y, z, data = line.split(maxsplit=5)
                    counts = Counter(ast.literal_eval(data))
                if line.startswith("displaced regular"):
                    coverage.writerow([name, x, y, z, *(counts[k] for k in keys), *line.split()[-3:]])
                if line.startswith("case\t"):
                    row = line.split("\t")
                    assert row[1] == name
                    times = [seconds(row[j]) for j in (11, 7, 12, 8, 13)]
                    u, v, t, s, r = [round(float(x)*50000) if x != "-" else None for x in times]
                    own, wait = t-u, s-v
                    gap = f"{(r-t)/50:.2f}" if r else "-"
                    gain = f"{(abs(r-t-own)-abs(r-t-wait))/50:.2f}" if row[2] == "scored" else "-"
                    clean, hidden = ("-", "-")
                    if row[2] == "scored":
                        clean = row[14]
                        hidden = seconds(row[15]) if not row[15].startswith("0,") else "-"
                    calls.writerow([name, row[2], *times, f"{own/50:.2f}", f"{wait/50:.2f}",
                                    gap, gain, clean, hidden])


def review(folder):
    def rows(name):
        with (folder/name).open(newline="") as f:
            return list(csv.DictReader(f, delimiter="\t"))

    files = rows("coverage.tsv")
    index = {r["file"]: r for r in files}
    assert len(index) == len(files), "Repeated file"
    cases = defaultdict(list)
    for row in rows("calls.tsv"):
        assert row["file"] in index
        cases[row["file"]].append(row)
    results = defaultdict(lambda: defaultdict(list))
    for f, data in index.items():
        n = {k: int(v) for k, v in data.items() if k != "file"}
        assert n["four"] == n["conflict"]+n["irregular"]+n["regular"]
        assert n["regular"] == sum(n[k] for k in EXCLUDE)+n["prefix"]
        counts = Counter(r["status"] for r in cases[f])
        assert n["prefix"] == len(cases[f]) and all(counts[k] == n[k] for k in STATUS)
        if f.endswith(".wav") or "22-10-00" in f:
            group = "buoy" if f.endswith(".wav") else "bottom check"
        elif f.endswith("--22-00-00.flac"):
            group = "dev" if f[:10] in {"2023-12-19", "2023-12-21"} else "transfer"
        else:
            group = "survey"
        if group == "survey":
            assert f[:10] in {"2023-12-18", "2023-12-22", "2023-12-29",
                              "2024-01-02", "2024-01-04", "2024-01-11"}
        day = results[group][f[:10]]
        for row in cases[f]:
            u, v, b, a = [round(float(row[k])*50000) for k in
                          ("b_prev_s", "a0_s", "b0_s", "a1_s")]
            own, wait = 2*b-u, a+b-v
            assert u < v < b < a and a+12500 < min(own, wait)
            if row["status"] == "missing":
                assert row["candidate_s"] == "-"
                continue
            r = round(float(row["candidate_s"])*50000)
            assert b < r <= b+100000 and (r <= a+12500) == (row["status"] == "early")
            if row["status"] != "scored":
                continue
            assert [round(float(row[k])*50) for k in ("own_ms", "wait_ms", "gap_ms", "saving_ms")] == [
                own-b, wait-b, r-b, abs(own-r)-abs(wait-r)]
            day.append((abs(own-r)/50, abs(wait-r)/50))
    for label, days in results.items():
        scored = [v for v in days.values() if v]
        print(label, "scored/total dates", len(scored), len(days),
              "scores", sum(map(len, scored)), "days >=10", sum(len(v) >= 10 for v in scored))
        if scored:
            errors = [list(map(mean, zip(*v))) for v in scored]
            print("  mean ms (own, wait)", *(round(mean(x), 4) for x in zip(*errors)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--remake", type=Path, help="directory for generated TSVs")
    parser.add_argument("logs", nargs="*", type=Path)
    opt = parser.parse_args()
    if opt.remake and opt.logs:
        remake(opt.remake, opt.logs)
    elif opt.remake or opt.logs:
        parser.error("Use --remake DIRECTORY LOG [LOG ...] or no arguments")
    review(opt.remake or Path(__file__).parent)
