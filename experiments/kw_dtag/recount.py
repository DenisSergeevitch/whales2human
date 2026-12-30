"""Independent recount for the killer-whale DTag audit (written separately from check.py).

Usage:
    python3 -I experiments/kw_dtag/recount.py DATA_DIR

Recomputes from DATA_DIR/13308835/foraging_data.csv and every DATA_DIR/heads/*.head:
the published counts (25 tags; 6 deep noisy dives on 4 whales, 5 without capture),
and the pair verdict. Pairs are formed from ALL deployments in the table that share a
calendar day (not from a hand list). For each deployment the header files are grouped
by name prefix; the tag byte must equal tagID for every header file found.
"""
import glob
import os
import struct
import sys
from datetime import datetime, timedelta
from itertools import combinations

import pandas as pd


def parse(path):
    raw = open(path, "rb").read(16)
    magic, tag, year, month, day, s_hi, s_lo = struct.unpack(">8sBHBBBH", raw)
    assert magic == b"DTAG 2.0"
    return tag, datetime(year, month, day) + timedelta(seconds=(s_hi << 16) | s_lo)


def main(data):
    df = pd.read_csv(os.path.join(data, "13308835", "foraging_data.csv"))
    deps = df.groupby("deployment").agg(tag=("tagID", "first"), pop=("population", "first"),
                                        ntag=("tagID", "nunique"))
    assert (deps.ntag == 1).all()
    q = df[(df.maxdep >= 75) & (df.NLmax >= 110)]
    print("deployments", len(deps), dict(deps["pop"].value_counts()))
    print("deep noisy dives", len(q), "whales", q.deployment.nunique(),
          "no capture", int((q.kindet == 0).sum()))

    heads = {}
    for p in sorted(glob.glob(os.path.join(data, "heads", "*.head"))):
        name = os.path.basename(p)
        heads.setdefault(name[:9], []).append(parse(p))

    usable = 0
    deps["day"] = deps.index.str[:8]
    for day, grp in deps.groupby("day"):
        for a, b in combinations(sorted(grp.index), 2):
            ta, tb = deps.loc[a, "tag"], deps.loc[b, "tag"]
            for d in (a, b):
                assert d in heads, f"no header for {d}"
                assert all(h[0] == deps.loc[d, "tag"] for h in heads[d]), d
            a_last = max(h[1] for h in heads[a])
            b_first = min(h[1] for h in heads[b])
            if ta == tb:
                kind = "sequential (one tag)"
                ok = False
            elif deps.loc[a, "pop"] != deps.loc[b, "pop"]:
                kind = "two tags, two populations"
                ok = False
            else:
                kind = "two tags, one population"
                ok = True
            usable += ok
            print(day, a, b, ta, tb, kind, "b_first - a_last_file_start (min):",
                  round((b_first - a_last).total_seconds() / 60))
    print("usable pairs", usable)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
