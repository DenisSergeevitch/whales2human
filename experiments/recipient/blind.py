"""Frozen subsample for the 21 vs 11 count. Give only the blank form and ID-named audio to raters."""
import argparse
from collections import Counter
import hashlib
import json
from math import comb
from shutil import copyfile
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review import in_mask, ratings, read, write

SEED = 394281694615756675606713
KEY = "72ab8e32ec1b3196f279d3a0b916cfa1290b9e96e955a62bd454d4e3cc343cc8"


def tail(hits, n=17):
    """Lower tail at the least adverse null, 10 missed positives among 70 ascents."""
    return sum(comb(10, i)*comb(60, n-i) for i in range(min(10, hits)+1)) / comb(70, n)


def miss_probability(n, sensitivity):
    """Assume independent detection errors conditional on the selected true misses."""
    return sum(comb(10, k)*comb(60, n-k)*(1-sensitivity)**k for k in range(min(n, 10)+1)) / comb(70, n)


def check_key(path):
    if hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest() != KEY:
        raise ValueError("Check the fixed sample, masks and original outcomes before scoring")


def prepare(rows, out):
    # The order before shuffling is part of the reproducible draw.
    ordered = sorted(rows, key=lambda x: (x["event"], x["side"]))
    ascents = [r for r in ordered if r["side"] == "up"]
    negatives = [r["event"] for r in ascents if not r["positive"]]
    known = {r["event"] for r in ascents if r["positive"]}
    if len(negatives) != 70 or len(known) != 11 or len(rows) != 162:
        raise ValueError("The fixed draw requires the original 81 pairs")
    rng = random.Random(SEED)
    sample = set(rng.sample(negatives, 17))
    clips = [r for r in ordered if r["event"] in sample | known]
    rng.shuffle(clips)
    cuts, key, form = [], [], []
    for i, r in enumerate(clips, 1):
        cid = f"V{i:03d}"
        cuts.append(dict(clip_id=cid, tag=r["tag"], start_s=r["start_s"], end_s_exclusive=r["end_s"]))
        key.append(dict(clip_id=cid, event=r["event"], side=r["side"], original=r["positive"],
                        target=int(r["event"] in sample and r["side"] == "up"), seconds=r["keep"]))
        form.append(dict(clip_id=cid, status="PENDING", fifths_s="", note=""))
    write(out / "operator/key.csv", key, newline="\n")
    check_key(out / "operator/key.csv")
    write(out / "operator/cuts.csv", cuts, newline="\n")
    write(out / "rater/review.csv", form, newline="\n")
    copyfile(Path(__file__).with_name("RATER.md"), out / "rater/README.md")


def score(key_path, form):
    check_key(key_path)
    return assess(read(key_path), form)


def assess(key, form):
    statuses = Counter()
    checked = found = recovered = missed = 0
    for job, status, points in ratings(key, form):
        statuses[status] += 1
        if status != "COMPLETE":
            continue
        positive = in_mask(points, job["seconds"])
        if int(job["target"]):
            checked += 1
            found += positive
        if int(job["original"]):
            recovered += positive
            missed += not positive
    result = dict(statuses=dict(statuses), checked_targets=checked, new_ascents=found,
                  controls_recovered=recovered, missed_controls=missed,
                  status="INCOMPLETE", conditional_tail=None)
    if statuses["COMPLETE"] == 56 and checked == 17:
        if missed:
            result["status"] = "CONTROL_MISSES"
        else:
            result.update(status="CONDITIONAL_ONLY", conditional_tail=tail(found))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", type=Path)
    parser.add_argument("form", type=Path)
    args = parser.parse_args()
    print(json.dumps(score(args.key, read(args.form)), indent=2))
