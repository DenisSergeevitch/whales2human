"""Rebuild T-5012 offline. Only aggregate rows are compared with the published tables."""

import argparse
import csv
import json
import os
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
REFERENCE = HERE / "evidence"


def normalized(x):
    if isinstance(x, dict):
        return {k: normalized(v) for k, v in x.items()}
    if isinstance(x, list):
        return [normalized(v) for v in x]
    return round(x, 11) + 0.0 if isinstance(x, float) else x


def report(work):
    def load(name):
        return json.loads((work / (name + ".json")).read_text())

    measures = load("departure")
    grid = load("grid/grid")
    checks = load("all_ends")
    costs = load("windows")
    history = load("history")
    cases = {"local": load("protection"), "terminal": load("exit")}
    counts = load("inventory")
    info = dict(
        tags=len(counts), **{k: sum(s[k] for s in counts) for k in ("valid", "original", "kept")}
    )
    summary = dict(
        input_counts=info,
        warnings=load("warnings"),
        endpoint_counts=measures["starts"],
        pressure=measures["total"],
        overlap=load("overlap"),
        panels=checks,
        history={k: p["total"] for k, p in history.items()},
        increment_bound=load("monotone_limit"),
        chain=load("chain"),
        quiet={k: p["stats"] for k, p in costs.items()},
    )
    summary["warnings"]["days"] = {
        day: {s: entry[s] for s in ("wait30_alerts", "wait30_hits_0")}
        for day, entry in summary["warnings"]["days"].items()
    }
    summary["grid"] = {
        key: {
            k: v[k]
            for k in ("all", "n", "missing", "unique_times", "eventrows", "events", "bouts", "loss")
        }
        for key, v in grid.items()
    }
    base = grid["base"]
    summary["grid"]["base"].update(
        groups=base["groups"],
        thresholds=base["thresholds"],
        exact=base["exact"],
        unrounded=base["continuous_loss"],
        by_date=base["hits_by_day"],
    )
    summary["exclusions"] = {
        k: cases["terminal"]["exact"]["leave"][k] for k in cases["terminal"]["exact"]["leave"]
    }
    summary["local_leave_one_out"] = costs["free_30"]["remove_pair"]
    # Conditional interval costs only. No detection times, row IDs or per-alert feature vectors.
    tables = {}
    for key, study in cases.items():
        rows = {}
        selected = load("failure")[key]
        for a, b in zip(study["exact"]["triangles"], study["cautious"]["triangles"], strict=True):
            assert a["tag"] == b["tag"] and a["targets"] == b["targets"]
            tag = a["tag"]
            rows[tag] = dict(
                n=a["targets"],
                erase=a["silence"],
                trust=a["cover"],
                margin=b["cover"],
                challenge=selected[tag],
            )
        summary[key + "_audit"] = {
            k: {
                j: {m: z for m, z in v.items() if m != "selected_by_tag"}
                for j, v in y["cases"].items()
            }
            for k, y in study.items()
        }
        tables[key] = rows
    out = work / "aggregates"
    out.mkdir()
    (out / "counts.json").write_text(
        json.dumps(normalized(summary), indent=1, sort_keys=True, allow_nan=False) + "\n",
        newline="\n",
    )
    (out / "interruptions.json").write_text((work / "interruptions.json").read_text(), newline="\n")
    # One line per source stream.
    lines = []
    for name, groups in tables.items():
        for tag, row in sorted(groups.items()):
            lines.append(json.dumps(dict(panel=name, tag=tag, **row), separators=(",", ":")))
    (out / "intervals.jsonl").write_text("\n".join(lines) + "\n", newline="\n")
    for raw, name in [("twelve", "bands"), ("witness", "attained")]:
        (out / (name + ".csv")).write_text(
            (work / ("events/" + raw + ".csv")).read_text(), newline="\n"
        )
    with (out / "budgets.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        names = ["terminal", "local"]
        w.writerow(["k"] + [q + "_" + v for q in names for v in ("erase", "trust", "trust_1s")])
        for i in range(230):
            line = [i]
            for k in names:
                s = cases[k]
                for vec in (
                    s["exact"]["budgets"] if k == "terminal" else costs["free_30"]["budgets"],
                    s["exact"]["prices"],
                    s["cautious"]["prices"],
                ):
                    line.append(vec[i] if i < len(vec) else "")
            w.writerow(line)
    rows = load("date-loss")
    with (out / "date-loss.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return out


def execute(repo, data, work):
    if any(work.is_relative_to(p) for p in (HERE, repo, data)) or any(
        (parent / ".git").exists() for parent in work.parents
    ):
        raise ValueError("choose a new output folder outside the checkout, study and data")
    os.umask(0o077)
    work.mkdir(parents=True, mode=0o700, exist_ok=False)
    for k in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
    ):
        os.environ[k] = "1"
    sys.path.insert(0, str(HERE))
    import tags
    import grid
    import history
    import upper
    import departure
    import interruptions
    import windows
    import protect
    import exits
    import all_ends
    import reserve
    import blind
    import chain
    import audit_raw
    import bands
    import audit_windows
    import audit_protect
    import audit_departure
    import audit_ends

    now = monotonic()
    tags.prepare(repo, data, work)
    grid.run(work, work / "grid")
    for fn in (
        history.record,
        upper.bound,
        departure.run,
        interruptions.run,
        windows.run,
        protect.trial,
        exits.run,
        all_ends.run,
        reserve.summarize,
        chain.validate,
    ):
        print(fn.__module__, flush=True)
        fn(work)
    for label in blind.LABELS:
        blind.exercise(work, label)
    # The second source parser uses rational timestamps, explicit median order statistics
    # and an augmented least-squares fit. Reuse its read-only arrays across checks.
    audit_raw.run(repo, data, work)
    bands.main(repo, data, work / "events")
    for fn in (audit_departure.check, audit_ends.audit, audit_windows.audit, audit_protect.run):
        print(fn.__module__, flush=True)
        fn(repo, data, work)
    out = report(work)
    assert {p.name for p in out.iterdir()} == {p.name for p in REFERENCE.iterdir()}
    for p in out.iterdir():
        assert (REFERENCE / p.name).read_bytes() == p.read_bytes(), p.name
    print("PASS · seven public tables reproduced, elapsed seconds", round(monotonic() - now, 2))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--repo", type=Path, default=HERE.parents[1])
    q = cli.parse_args()
    execute(q.repo.resolve(strict=True), q.data.resolve(strict=True), q.output.resolve())
