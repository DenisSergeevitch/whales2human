"""The sound files behind results/trial-blocks.csv and results/limit-blocks.csv: where they are in the archive, and their SHA-256

    python3 sources.py WORK SOUND      folders as for trial.py, after trial.py and limit.py. Writes results/sound-files.csv"""
import base64
import csv
import hashlib
import sys
from pathlib import Path

import blocks
import hear as H
import ships as SH


def main(work, folder):
    use = {path: {k[0] for k in blocks.read(path, ("recording",) + extra)} for path, extra in ((blocks.TRIAL, ("from_s",)), (blocks.LIMIT, ("from_s", "made_up_way")))}
    rows = []
    for stamp in sorted(set.union(*use.values())):
        what = " and ".join(name for name, path in (("trial", blocks.TRIAL), ("limit", blocks.LIMIT)) if stamp in use[path])
        for name, md5, size in SH.recordings(work, H.NAME, SH.asked()[H.NAME][0], stamp[:8])[stamp]:
            b = (folder / name.split("/")[-1]).read_bytes()
            if len(b) != size or base64.b64encode(hashlib.md5(b).digest()).decode() != md5:
                raise ValueError(f"not the file of the archive: {name}")
            rows.append((stamp, what, H.listen.lander.BASE + name, size, hashlib.sha256(b).hexdigest()))
    with open(blocks.RESULTS / "sound-files.csv", "w", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(("recording", "used_for", "url", "bytes", "sha256"))
        w.writerows(rows)
    print(f"{len(rows)} files of {len({r[0] for r in rows})} recordings, {sum(r[3] for r in rows) / 1e9:.2f} GB")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
