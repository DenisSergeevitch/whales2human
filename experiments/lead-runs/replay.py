"""Run the exploratory T02 follow-up offline, with hash checks and independent recounts."""

import argparse
import csv
import json
import subprocess
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fetch import jobs


def run(root, out, tables):
    sets = ["tables"] if tables else ["tables", "audio", "sensors", "may", "more"]
    count = 0
    for path, digest, *_ in jobs(root, sets):
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Input mismatch: " + path.name)
        count += 1
    print("Verified original files", count, flush=True)
    out.mkdir(parents=True, exist_ok=False)

    def task(script, *args, jsonout=False):
        stem = Path(script).name
        target = out / (stem + (".json" if jsonout else ".txt"))
        print("Running", script, flush=True)
        with target.open("xb") as logfile:
            subprocess.run(
                [sys.executable, "-I", "-B", HERE / (script + ".py"), *args],
                stdout=logfile,
                check=True,
            )

    for s in (
        "runs",
        "leadership",
        "clocks",
        "phase",
        "before",
        "direction",
        "views",
        "mismatch",
        "paths",
        "prefix",
        "calibration",
        "suffix",
    ):
        task(s, root)
    task("april", root, out / "pairs.json")
    task("context", root, out / "openings.csv")
    full = root / "S19A/sw103a.csv"
    for script in ["checks/recount", "checks/challenge"]:
        task(script, full, jsonout=True)
    task("checks/grid", root)
    if not tables:
        task("may", root)
        for s in ("sensors", "state"):
            task(s, root, root)
        for s in ("audio", "march"):
            task(s, root, root / "S07")
        task("quality", root, root / "S07", root)
        task("checks/stereo", "--source", full, "--audio", root / "S07")
        task("chain", root, out / "groups.json")
        task("catalog", root, out / "groups.json")
    verify(out, tables)
    print("Verified derived counts, locators and challenges")


def verify(out, tables):
    def require(file, needle):
        if needle not in (out / (file + ".txt")).read_text():
            raise ValueError((file, needle))

    with (out / "openings.csv").open(newline="") as f:
        v = list(csv.DictReader(f))
    visited = [w for w in v if w["switch"]]
    changes = [w for w in visited if int(w["switch"])]
    full = [w for w in visited if int(w["followed_3"])]
    changed = [w for w in full if int(w["switch"])]
    assert len(v) == 586 and len(visited) == 320 and len(full) == 117
    assert (
        len(changes) == 78
        and len(changed) == 24
        and len({w["date"] for w in changed}) == 8
    )
    status = Counter(w["status_at_3"] for w in changes)
    assert status == Counter(held=17, reversed=15, unknown=46)
    assert sum(w["status_at_3"] == "held" and w["switch"] == "0" for w in full) == 64
    assert [sum(w["early"] == b for w in full) for b in "10"] == [59, 58]
    assert [
        sum(w["early"] == b and w["status_at_3"] == "held" for w in changed)
        for b in "10"
    ] == [13, 4]
    ref = json.loads((out / "recount.json").read_text())["primary"]["all"]
    assert (ref["changes"], ref["covered_2"], ref["continued_2"], ref["censored"]) == (
        len(changes),
        len(changed),
        status["held"],
        status["unknown"],
    )
    assert ref["immediate_reversion"] + ref["late_reversion"] == status["reversed"]
    require("runs", "RESULT May 58 (15, (0, 3), (0, 0)")
    require("leadership", "start A x 2 all (24, (9, 17), (6, 9)")
    require("prefix", "prefix gain pooled, date -0.002217 -0.000591")
    require("calibration", "Newton and BFGS coefficients agree")
    suffix = (out / "suffix.txt").read_text()
    assert suffix.count("test 16 abstain [] errors []") == 2
    assert suffix.count("errors [0, 0] pairs AB BA BA BA BA BA BA BA") == 4
    require("suffix", "test 23 abstain [2748, 2753] errors [2747, 2750]")
    require("direction", "same centres backward [2, 16, 0, 10]")
    require("phase", "pooled observed 0.75 mean 0.712374 upper 0.529791")
    require("paths", "min all 15 onset margins, ms 39.4")
    require("mismatch", "swap one pair all 117 changed 23 held 16")
    require("april", "lead ABBBBBBB")
    pairs = json.loads((out / "pairs.json").read_text())
    for k in "ab":
        assert len(pairs[k]) == 8 and pairs[k][0] > 60 and max(pairs[k][1:]) < -430
    if not tables:
        require("march", "unique 65 complete PCM 65")
        require("march", "feature full 14 14 mismatched [] tail 2 128")
        require("stereo", "argmax ch1/ch2 +12.083/+12.100 ms")
        require("state", "'change', (4, 4), (13, 20)")
        require("may", "'unlabelled retained': 0")
        require("chain", "total components 1029 longest seconds 9.71527")
        assert len(json.loads((out / "groups.json").read_text())) == 6
        assert (out / "catalog.txt").read_text().count(
            "joint dates n up to two []"
        ) == 6


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--tables-only", action="store_true")
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O so all checks execute")
    run(args.root.resolve(), args.out.resolve(), args.tables_only)
