"""Check published T-921/T-936 arithmetic and the T-2669 crosswalk, offline.

python3 -I path/to/check.py /path/to/whales2human
Uses only repository text. No sensor files, model fitting or posture correction.
"""
import argparse
import ast
import csv
from decimal import Decimal as D
from pathlib import Path
from statistics import mean


def require(ok, label):
    if not ok:
        raise ValueError(label)


def num(s):
    return D(s.replace("−", "-"))


def values(seq):
    return " ".join(f"{x:+.7f}" for x in seq)


def rows(path, header):
    """Find the named table independently of preceding notes and line numbers."""
    lines = path.read_text(encoding="utf-8").splitlines()

    def fields(line):
        return [x.strip() for x in line.strip().strip("|").split("|")]

    i, = [i for i, line in enumerate(lines) if fields(line) == header]
    for line in lines[i+2:]:
        if not line.startswith("|"):
            break
        row = fields(line)
        require(len(row) == len(header), f"unexpected row in {path}")
        yield row


def by_key(path, header):
    data = list(rows(path, header))
    out = {r[0]: r[1:] for r in data}
    require(len(out) == len(data), f"duplicate key in {header}")
    return out


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check_indices(path):
    # Read the scorer as text. Do not run it. Column numbering is zero-based.
    tree = ast.parse(path.read_text(encoding="utf-8"))
    desc, = [x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "describe"]
    rhs, = [x.value for x in desc.body if isinstance(x, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "gains" for t in x.targets)]
    require(isinstance(rhs, ast.BinOp) and isinstance(rhs.op, ast.Sub), "gain definition")
    cols = [ast.literal_eval(side.slice.elts[1]) for side in (rhs.left, rhs.right)]
    pairs = list(zip(*cols, strict=True))
    require(pairs == [(2, 3), (4, 3), (5, 3), (6, 3), (0, 1)], "changed gain columns")
    print("T-936 scorer MAE column pairs", pairs, "last pair replays T-921")


def original(article, transfer):
    print("Derived from rounded tables. Gains are control MAE minus cue MAE.")
    summary = list(rows(article, ["Panel", "Measure", "History", "With cue",
                                  "Substitution", "Training median", "Wins over history"]))
    daily = list(rows(article, ["Date", "Tag", "Windows", "Radius", "Return", "Cross", "Revisit"]))
    measures = ["Radius", "Return", "Cross", "Revisit"]
    print("T-921 alternate history gains by date", *measures)
    for row in daily:
        print(*row[:3], values(map(num, row[3:])))
    old = {}
    print("T-921 panel gains by measure vs history, substitution, training median")
    for panel, measure, history, cue, sub, median, wins in summary:
        gains = [num(x)-num(cue) for x in (history, sub, median)]
        print(panel, measure, values(gains))
        if panel == "Alternate":
            k = 3 + measures.index(measure)
            dates = [num(r[k]) for r in daily]
            # Mean of rounded daily gains vs a difference of two rounded means.
            require(abs(mean(dates)-gains[0]) <= D(".0000015"), measure)
            require(wins == f"{sum(x > 0 for x in dates)}/{len(dates)}", wins)
            print("  daily mean", f"{mean(dates):+.7f}", "dates won", wins)
        if measure == "Radius":
            old[panel] = (num(history), num(cue))

    scores = by_key(transfer, ["Panel", "n", "T-921 history", "T-921 + first",
                               "Unordered", "+ first", "+ second", "+ third", "Ensemble"])
    days = list(rows(transfer, ["Date", "Tag", "n", "Unordered",
                                "+ first", "+ second", "+ third", "Ensemble"]))
    counts = by_key(transfer, ["Panel", "Dates won", "Gain", "Central 95%", "Omission range"])
    print("T-936 gains vs unordered, second, third, ensemble")
    prior, matched = {}, set()
    for panel, (won, gain, *_) in counts.items():
        n = int(won.split("/")[1])
        part, days = days[:n], days[n:]
        size, prev, prev_first, *controls = scores[panel]
        require(len({r[0] for r in part}) == n, panel)
        require(sum(int(r[2]) for r in part) == int(size), panel)
        if panel == "Alternate":
            require([r[:3] for r in part] == [r[:3] for r in daily], "alternate windows")
        if panel in old:
            require(old[panel] == (num(prev), num(prev_first)), "replayed MAEs")
            matched.add(panel)
        print(panel, "n", size, "dates", n, "supported", n >= 5 and int(size) >= 30)
        daily_losses = [list(map(num, r[3:])) for r in part]
        for col, overall in zip(zip(*daily_losses), controls, strict=True):
            # Two independent roundings to nearest 10^-6, each within half a unit.
            require(abs(mean(col)-num(overall)) <= D(".000001"), "date weights")
        contrasts = []
        for r, losses in zip(part, daily_losses):
            diffs = [losses[j]-losses[1] for j in (0, 2, 3, 4)]
            contrasts.append(diffs)
            print(*r[:3], values(diffs))
        gains = [mean(v) for v in zip(*contrasts)]
        wins = [sum(x > 0 for x in v) for v in zip(*contrasts)]
        require(int(won.split("/")[0]) == wins[0], "history wins")
        require(abs(gains[0]-num(gain)) <= D(".0000015"), "date gains")
        print("  mean of date gains", values(gains), "dates won", *wins)
        diffs = [num(controls[j])-num(controls[1]) for j in (0, 2, 3, 4)]
        replay = num(prev)-num(prev_first)
        print("  from panel MAEs", values(diffs), "minimum", min(diffs),
              "T-921 replay", replay, "five-output minimum", min(*diffs, replay))
        prior[panel] = (replay, diffs)
    require(not days and matched == {"Original", "Alternate"}, "panel coverage")
    return prior


def crosswalk(folder, prior):
    print("Reported in T-2669. This table check can be run without sensor files.")
    cmds = {r["id"]: r for r in read_csv(folder / "commands.csv")}
    decisions = read_csv(folder / "decisions.csv")
    summary = list(rows(folder / "README.md", ["Study", "What its rule asks",
                                                "As published", "Posture put right", "Verdict"]))
    audit = {}
    for key, command in [("T-921", "0321"), ("T-936", "0327")]:
        cmd = cmds[command]
        require(cmd["tested"] == "yes" and cmd["posture"] == "whole posture", command)
        for panel in ("Original", "Alternate"):
            entry, = [r for r in decisions if r["study"] == key
                      and r["quantity"].endswith(panel.lower()+" tags")]
            require(entry["commands"] == command and entry["program"] == cmd["program"],
                    "command mapping")
            triple = [num(entry[t]) for t in ("published", "repaired", "mixed")]
            require(abs(prior[panel][0]-triple[0]) <= D(".000006"), "T-921 replay rounding")
            if panel in audit:
                require(audit[panel] == triple, "different T-921 and T-936 audit entries")
            audit[panel] = triple
            print(command, panel, "published, whole, mixed", *triple)
    _, _, published, repaired, _ = next(r for r in summary if "T-936" in r[0])
    before, replay_before = map(num, published.split(";"))
    after, replay_after = map(num, repaired.split(";"))
    require([replay_before, replay_after] == audit["Alternate"][:2], "README replay")
    require(abs(before-prior["Alternate"][1][0]) <= D(".000006"), "README history")
    print("T-936 alternate vs unordered, posture-audit README", before, "to", after)
    print("T-921 alternate vs history", replay_before, "to", replay_after)
    print("Each supported comparison needs a positive gain. Loss or tie retires it.")
    print("Reported whole-posture gains fail separately", after <= 0, replay_after <= 0)
    print("Use recount.py with S06 to recover all four repaired T-936 gains.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="repository root")
    root = parser.parse_args().root
    exp = root / "experiments"
    articles = root / "theories" / "current"
    check_indices(exp / "motion_transfer_test.py")
    prior = original(articles / "motion-context.md", articles / "motion-transfer-test.md")
    crosswalk(exp / "posture-audit", prior)
