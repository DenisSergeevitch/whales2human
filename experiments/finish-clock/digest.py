"""Private comparison of displaced-feature digests."""
import argparse
import csv
import hashlib
from pathlib import Path
from runpy import run_path

api = run_path(str(Path(__file__).with_name("check.py")))


def hash_rows(data):
    columns = ("tick","y",*api["FEATURES"])
    arrays = [data[k].tolist() for k in columns]
    h = hashlib.sha256()
    for t,y,*row in zip(*arrays,strict=True):
        line = "\t".join(map(str,(t,int(y),*row)))+"\n"
        h.update(line.encode("utf-8"))
    return h.hexdigest()


def run(directory, source):
    tracks = api["read_calls"](source)
    digests = {}
    with (directory/"shift-hashes.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            q, rem = divmod(api["exact"](r["delta"]),api["TICK"])
            key = int(r["pair"]), r["setting"], int(r["target"]), q
            if rem or key in digests:
                raise ValueError("incorrect or repeated shift key")
            digests[key] = r["digest"]
    n, rows, hits = 0, 0, 0
    for (pair,setting,target), B in sorted(tracks.items()):
        A = tracks[pair,setting,3-target]
        base, displaced = api["build"](A,B)
        for delta in api["SHIFTS"]:
            frame = api["frame"](base, displaced, delta)
            key = pair,setting,target,delta
            digest = hash_rows(frame)
            if digests.pop(key) != digest:
                raise ValueError(f"key or feature discrepancy at {key}")
            n += 1
            rows += len(frame["tick"])
            hits += int(frame["y"].sum())
    if digests:
        raise ValueError(f"extra digests {len(digests)}")
    print("matching stream digests including zero",n,"landmarks",rows,"positive labels",hits)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("private",type=Path)
    p.add_argument("--input",type=Path,default=api["INPUT"])
    args = p.parse_args()
    run(args.private,args.input)
