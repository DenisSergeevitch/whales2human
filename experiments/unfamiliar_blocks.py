"""Post hoc support and clock checks on the original T-785 forecasts."""
import argparse
import csv
import runpy
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

COART = "focal-coarticulation-metadata.csv"
DIGEST = "2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22"


def seconds(hms):
    h, m, s = hms.split(":")
    return 3600 * int(h) + 60 * int(m) + Decimal(s)


def timestamps(path, raw):
    """Check both positions in S58B pairs. Count a shared coda key once."""
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError(f"Unexpected edition of {COART}")
    indices = {r["codaNUM2018"]: i for i, r in raw.items()}
    if len(indices) != len(raw):
        raise ValueError("Duplicate S19A coda key")
    residuals = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            for prefix in ("prev", ""):
                day, start = r[prefix + "tagondt"].split()
                if day != "2015-03-31":
                    continue
                i = indices[r[prefix + "codanum"]]
                date, onset = r[prefix + "codadt"].split()
                if (date != day or raw[i]["Tag"] not in ("sw090a", "sw090b")
                        or start != raw[i]["TagOnTime"]):
                    raise ValueError(f"Check date, tag and tag-on time at S19A row {i}")
                diff = seconds(onset) - seconds(start) - Decimal(raw[i]["TsTo"])
                if i in residuals and residuals[i] != diff:
                    raise ValueError(f"Conflicting S58B onsets for S19A row {i}")
                residuals[i] = diff
    print("March keys with same tag-on time", len(residuals))
    print("onset residual (ns)", Counter(v.scaleb(9) for v in residuals.values()))
    return residuals


def audit(root):
    # Use the original selection, fit and votes. Only inspect clock metadata afterwards.
    scorer = runpy.run_path(str(Path(__file__).with_name("unfamiliar_turns.py")))
    turns, _, _ = scorer["forecasts"](root)
    remote = scorer["R"]
    raw = dict(remote["read"](root, remote["CALLS"]))
    blocks = defaultdict(list)
    for t in turns:
        blocks[t.block].append(t)
    changes = Counter()
    for (tag, name, rec), group in sorted(blocks.items()):
        votes = len({t.vote for t in group}) > 1
        outcomes = len({t.y for t in group}) > 1
        changes.update({"votes": votes, "outcomes": outcomes, "both": votes and outcomes})
        counts = []
        for status in ("correct", "wrong", "none"):
            ys = [t.y for t in group if t.match == status]
            counts.append(f"{sum(ys)}/{len(ys)}" if ys else "-")
        print("block", tag, name, rec, len(group), *counts)
    print("blocks", len(blocks), "varying", dict(changes))
    print("vote changes after deletion", [t.row for t in turns if t.vote != t.removed])

    stamps = timestamps(root / COART, raw)
    for t in turns:
        if t.tag != "090a":
            continue
        a, b = raw[t.row], raw[t.twin]
        if b["Tag"] != "sw090b":
            raise ValueError(f"Unexpected paired tag at S19A row {t.twin}")
        offset = Decimal(a["TsTo"]) - Decimal(b["TsTo"])
        wall = offset + seconds(a["TagOnTime"]) - seconds(b["TagOnTime"])
        print("pair", t.row, t.twin, t.outcome, t.match, t.y, offset, wall, t.twin in stamps)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    audit(parser.parse_args().root)
