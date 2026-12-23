"""Independently recount S148M outcomes, direction and Brier from row pointers."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from math import fsum, isclose
from pathlib import Path

import rdata

DIGEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("rows", type=Path)
    args = parser.parse_args()
    if sha256(args.source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected source digest")
    table = rdata.read_rda(args.source)["mtab"]
    table.index = table.index.astype(int)
    relevant = table[table.Tag_ID.isin(["sw05_199a", "sw05_199b", "sw05_199c"])]
    origin = min(relevant.Start_UTC)
    starts = {tag: sorted(data.Start_UTC)
              for tag, data in relevant.groupby("Tag_ID", observed=True)}
    counts = Counter()
    loss = defaultdict(list)
    unique = set()
    with args.rows.open(encoding="utf-8", newline="") as handle:
        for item in csv.DictReader(handle):
            view = item["view"]
            cue, a, b, c, b_target, c_target = [
                table.loc[int(item[key])]
                for key in ("cue_row", "a_depth", "near_depth", "far_depth",
                            "near_target", "far_target")
            ]
            key = (view, item["cue_row"])
            assert key not in unique
            unique.add(key)
            t = float(cue.Start_UTC)
            a_time = t if view == "post" else t - 180
            assert int(item["hour"]) == round(10 * (t - origin)) // 36000
            assert str(cue.Tag_ID) == str(a.Tag_ID)
            assert str(a.Tag_ID).endswith(item["sender"])
            assert str(b.Tag_ID).endswith(item["near"])
            assert len({a.Tag_ID, b.Tag_ID, c.Tag_ID}) == 3
            assert min(a.depth_first, b.depth_first, c.depth_first) >= 50
            assert abs(c.depth_first - a.depth_first) - abs(b.depth_first - a.depth_first) >= 20
            for row in (a, b, c):
                assert -0.0001 <= a_time - row.Start_UTC < 60.0001
            for geom, target in ((b, b_target), (c, c_target)):
                assert geom.Tag_ID == target.Tag_ID
                candidates = starts[geom.Tag_ID]
                # Sub-decisecond tolerance only protects equal endpoints.
                if view == "post":
                    assert target.Start_UTC == next(u for u in candidates if u >= t + 120 - 1e-5)
                else:
                    assert target.Start_UTC == next(u for u in reversed(candidates) if u <= t - 60 + 1e-5)
            outcome = (int(b_target.nBUZZ > 0), int(c_target.nBUZZ > 0))
            flag = int(cue.nBUZZ > 0)
            assert outcome == (int(item["near_buzz"]), int(item["far_buzz"]))
            assert flag == int(item["cue"])
            counts[view, flag, outcome] += 1
            if item["baseline"]:
                assert sum(outcome) == 1
                p, q = float(item["baseline"]), float(item["updated"])
                expected = 1.5 * p / (1 + 0.5 * p) if flag else p
                assert isclose(q, expected, abs_tol=1e-14)
                loss[view].append(((p - outcome[0]) ** 2, (q - outcome[0]) ** 2))
    for key, n in sorted(counts.items()):
        print(*key, n)
    for view in ("post", "lead"):
        pairs = loss[view]
        if not pairs:
            print(view, "0 scored")
            continue
        baseline, updated = [fsum(values) / len(pairs) for values in zip(*pairs)]
        print(view, len(pairs), f"{baseline:.9f} -> {updated:.9f},",
              f"gain {baseline - updated:+.9f}")


if __name__ == "__main__":
    main()
