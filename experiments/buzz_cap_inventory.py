"""T-742. Optional identifier audit on the S101B, S148M and S160W releases."""
import csv
from hashlib import sha256
from io import TextIOWrapper
from pathlib import Path
import sys
from zipfile import ZipFile

import rdata


def checked(file, pin):
    path = Path(file)
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError("Unexpected input version")
    return path


def main(archive, historical, newer):
    path = checked(archive, "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5")
    with ZipFile(path) as z, z.open("IsojunnoMiller_2018_btab.csv") as source:
        tags = {r["ind"] for r in csv.DictReader(TextIOWrapper(source))} - {"NA", ""}
    earlier = checked(historical, "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")
    old = rdata.read_rda(earlier)["mtab"]
    later = checked(newer, "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    current = rdata.read_rda(later)["mtab"]
    print("S101B tags, shared with S148M and S160W",
          len(tags), len(tags & set(old.Tag_ID)), len(tags & set(current.ind)))
    for pair in ("248", "250", "253", "255"):
        print(pair, {k: int((current.ind == ("sw19_"+pair+k)).sum()) for k in "abcd"})


if __name__ == "__main__":
    main(*sys.argv[1:])
