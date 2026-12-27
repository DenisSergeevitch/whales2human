"""Write inputs.sha256 (paths relative to the data folder D).
python3 -I experiments/caller-pause-resume/checksums.py "$D" experiments/caller-pause-resume/inputs.sha256"""
import glob, hashlib, os, sys

D, OUT = sys.argv[1:3]
files = ["S19A/dswp-2014-2016-retagged-maor-2025.csv", "S429C/clall.txt"]
files += sorted(os.path.relpath(f, D) for f in glob.glob(os.path.join(D, "S06", "sw*prh*.mat")))
lines = []
for f in files:
    h = hashlib.sha256()
    with open(os.path.join(D, f), "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    lines.append(f"{h.hexdigest()}  {f}")
open(OUT, "w").write("\n".join(lines) + "\n")
print(len(lines), "files")
