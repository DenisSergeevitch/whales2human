"""Rebuild the T01 review windows into a fresh external directory."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from comparison import clock, reference
from forecast import EARLY, LATE, EXTRA, SEC as S, dialogues, sensor
from movement import evaluate, exits, runs
from review import make, write
from selection import append_windows, audit_tag, recording_date, schedule, summary
from timing import paired, project


def by_date(tags, exits_kept, dives):
    """Keep the all-minute count separate from the depth-matched subset."""
    table = []
    for tag in tags:
        day = [r for r in dives if r["tag"] == tag]
        timing = paired(day, "any_30m")
        depth = paired(day, "depth")
        table.append(dict(date=recording_date(tag), tag=tag,
                          exits=sum(r["tag"] == tag for r in exits_kept), reached=len(day),
                          before=timing.get("first"), after=timing.get("second"),
                          paired=depth["n"], down=depth.get("second"), up=depth.get("first")))
    return table


def panel(root, groups, tags, keys, out=None, trim=False):
    rows, omitted, dives, jobs, windows = [], [], [], [], []
    yields = defaultdict(list)
    for tag in tags:
        z, pitch, step = sensor(root, tag)
        stop = int(runs(z >= 10, 30*S//step)[-1, 1])
        if trim:
            z, pitch = z[:stop], pitch[:stop]
        events, excluded = exits(tag, z, pitch, step)
        rows.extend(events)
        omitted.extend(excluded)
        expanded = schedule(events, step, 120)
        append_windows(windows, tag, expanded, stop*step)
        calls = groups[tag]
        for name, cuts in (("expanded", expanded), ("bracket", expanded),
                           ("short", schedule(events, step, 30))):
            stats = audit_tag(calls, cuts, len(z)*step, name == "bracket")
            yields[name].append(dict(tag=tag, **stats))
        hits, cuts = project(events, calls, (z, pitch, step))
        dives.extend(hits)
        jobs.extend(cuts)

    for d in dives:
        d["rule94"] = int((d["tag"], d["sample"]) in keys)
    early = [d for d in dives if d["tag"] in tags[:7]]
    later = [d for d in dives if d["tag"] in tags[7:]]
    shared = [d for d in early if d["rule94"]]
    checks = sorted({name for d in dives for name in d["tests"]})
    result = dict(eligible=len(rows), excluded=len(omitted), hits=len(dives),
                  median_lead_s=float(np.median([r["lead"] for r in rows if r["target"]])),
                  other_before_exit=sum(d["other_before_exit"] for d in dives),
                  seconds_each=sum(d["seconds"] for d in dives),
                  no_wide_window=sum(not r["wide"] for r in rows),
                  checks={name: paired(dives, name) for name in checks},
                  schedules={name: summary(data) for name, data in yields.items()},
                  shared_early=[len(shared), len(early)],
                  fast_other_both_limits=sum(bool(d["fast_other_before10"] and d["fast_other_before30"])
                                             for d in shared),
                  later_rule94=[sum(d["rule94"] for d in later), len(later)],
                  shared={k: paired(shared, k) for k in checks if k.endswith(("10m", "30m"))})
    for name, data in yields.items():
        result["schedules"][name + "_later"] = summary(data[7:])
    result["without_061b"] = paired([d for d in dives if d["tag"] != "061b"], "any_30m")
    result["early_without_061b"] = paired([d for d in early if d["tag"] != "061b"], "equal_budget")
    for target in ("target", "away20"):
        result[target], predictions = evaluate(rows, tags[:7], target)
        if out:
            write(out / (target + ".csv"), predictions)

    if out:
        write(out / "daily.csv", by_date(tags, rows, dives))
        write(out / "exits.csv", rows)
        write(out / "excluded.csv", omitted)
        write(out / "yield.csv", yields["expanded"])
        write(out / "directions.csv", [
            {**{k: v for k, v in d.items() if k != "tests"},
             **{k: " ".join(map(str, d["tests"].get(k) or ())) for k in checks}}
            for d in dives])
        if out.name == "primary":
            with (out / "windows.csv").open("x", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(windows[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(windows)
            make(jobs, out)
    return result


def main(root, out, table):
    dates = EARLY + LATE[:3] + ("103a",) + LATE[3:]
    primary = [d[:3] + d[-1] for d in dates]
    alternate = [d[:4] for d in dates]
    groups = dialogues(root, {day[:3] for day in EARLY + LATE})
    groups.update(dialogues(root, {"103"}, EXTRA))
    keys, audit = reference(root, groups, primary + alternate, table)
    moved = clock(root, groups, alternate)
    print("#94", audit)
    out.mkdir(parents=True, exist_ok=False)
    results = {"reference": audit}
    variants = [("primary", primary, groups), ("alternate", alternate, groups),
                ("trimmed", primary, groups), ("clock133a", alternate, {**groups, "133a": moved})]
    for name, tags, labels in variants:
        dst = out / name if name in ("primary", "alternate") else None
        r = panel(root, labels, tags, keys, dst, name == "trimmed")
        results[name] = r
        for method, order in (("any_30m", "before/after"), ("depth", "up/down")):
            p = r["checks"][method]
            print(name, method, "n", p["n"], order, p["first"], p["second"])
        y = r["schedules"]["expanded"]
        print(name, "windows", y["segments"], "prefixes", y["full"], "/", y["available"],
              "shift", round(y["expected"], 2), "early intersection", r["shared_early"])
    for k, p in results["primary"]["shared"].items():
        print("shared early", k, "before/after", p["first"], p["second"])
    (out / "summary.json").write_text(json.dumps(results, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--events94", type=Path, help="optional pinned table to check each fast flag")
    args = parser.parse_args()
    main(args.inputs, args.output, args.events94)
