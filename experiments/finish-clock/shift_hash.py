"""Private deterministic row digests, including shifts. No scores or fitting."""
import csv
import hashlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import CATS, DEFAULT, OFFSETS, RULES, Stream, coverage, load


def digest(rows):
    columns = ("tick", "y", "a", "d", *CATS, *RULES[1:])
    fmt = "\t".join(["%s"]*len(columns)) + "\n"
    h = hashlib.sha256()
    assert all(x<y for x,y in zip(rows["tick"][:-1], rows["tick"][1:]))
    for entry in zip(*(rows[k].tolist() for k in columns)):
        h.update((fmt % entry).encode("utf-8"))
    return h.hexdigest()


def main():
    source = load(Path(sys.argv[2]) if len(sys.argv)>2 else DEFAULT)
    with (Path(sys.argv[1])/"shift-hashes.csv").open("x",encoding="utf-8",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["pair","setting","target","delta","digest"])
        for (pair, setting, target), b in sorted(source.items()):
            a = source[pair,setting,3-target]
            stream = Stream((pair,setting,target),a,b,coverage(a,b))
            for offset in [0,*OFFSETS]:
                writer.writerow([pair,setting,target,offset/10,digest(stream.select(offset))])


if __name__=="__main__":
    main()
