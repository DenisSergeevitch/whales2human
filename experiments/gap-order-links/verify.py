"""Rebuild both rosters and audit each prediction using a separate implementation."""
import hashlib
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "recheck-pulse-after-arrival-order"))
import check as sweep_check
import score as prior

prior.BASE = "HEAD"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def independent_times(values, panel, line, rep, arm):
    if arm == "original" or len(values) < 3:
        return values
    jumps = [b-a for a, b in pairwise(values)]
    ordered = sorted(jumps)
    half = len(jumps) // 2
    twice_median = ordered[half] + ordered[(len(jumps)-1)//2]
    block = 0
    keyed = []
    for index, length in enumerate(jumps):
        fixed = arm == "within" and 4 * length > 3 * twice_median
        block += int(fixed)
        name = "/".join(map(str, (panel, line, rep, index)))
        keyed.append((block, hashlib.sha256(name.encode()).hexdigest(), index))
        block += int(fixed)
    reconstructed = [values[0]]
    for _, _, index in sorted(keyed):
        reconstructed.append(reconstructed[-1] + jumps[index])
    if arm == "within":
        for i, gap in enumerate(jumps):
            if 4 * gap > 3 * twice_median:
                require(reconstructed[i:i+2] == values[i:i+2], "A boundary moved")
    require(reconstructed[-1] == values[-1] and len(reconstructed) == len(values), "Endpoints")
    require(sorted(b-a for a, b in pairwise(reconstructed)) == ordered, "Gap multiset")
    return reconstructed


def verify():
    packed = subprocess.check_output([sys.executable, "-I", str(HERE / "score.py"), "--cases"])
    observed = json.loads(packed)
    for panel, trains in prior.load().items():
        rows = observed[panel][0]
        expected = sweep_check.choices_for_panel(trains)
        require([(r["query"], tuple(r["refs"]), r["linked"]) for r in rows] == expected, "Roster")
        counts = Counter()
        for row in rows:
            line = row["query"]
            source = trains[line]
            time = datetime.fromtimestamp(source.minute, timezone.utc)
            day = (time.date() - timedelta(days=int(time.hour < 12))).isoformat()
            require(day == row["evening"] and row["minute"] == source.minute, "Night")
            require(row["site"] == trains[row["linked"]].site, "Direction")
            refs = [trains[i].local for i in row["refs"]]
            require(row["sizes"] == list(map(len, [source.local, *refs])), "Lengths")
            for arm in ("original", "within", "whole"):
                require(len(row[arm]) == (1 if arm == "original" else 99), "Run count")
                for rep, output in enumerate(row[arm], 1):
                    q = independent_times(source.local, panel, line, rep, arm)
                    supports = [sweep_check.sweep(q, ref, 400) for ref in refs]
                    a, b = [Fraction(n, size) for n, size, _ in supports]
                    vote = None if a == b else int(b > a)
                    far = sum(min(abs(t-u) for u in source.local) > 400 for t in q)
                    check = [supports[0][0], supports[1][0], vote, far, q != source.local]
                    require(check == output, f"Mismatch {panel} {line} {arm} {rep}")
                    won = vote is not None and row["refs"][vote] == row["linked"]
                    counts[day, arm, "hit" if won else "tie" if vote is None else "miss"] += 1
        for day in sorted({k[0] for k in counts}):
            print(panel, day, "hits/ties/misses", *(
                tuple(counts[day, arm, result] for result in ("hit", "tie", "miss"))
                for arm in ("original", "within", "whole")))
        print(panel, len(rows), "choices,", sum(counts.values()), "comparisons verified")


if __name__ == "__main__":
    verify()
