"""Optional audit of recording IDs and time support only. No sensor outcomes."""
import argparse
import csv
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path

FILES = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "tags.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
    "956fs.csv": "1ffaca4bbd94d88796414657ec0657bd4296fe02b27715fd2d9aab2a0a0b27f3",
    "m2s4z.csv": "b2742cf305aa49796b034ee647483aca43044b53ebe3648ae8e6d8bc0d75eebb",
}


def checked(folder, name):
    path = folder / name
    with path.open("rb") as src:
        if file_digest(src, "sha256").hexdigest() != FILES[name]:
            raise ValueError(f"Review input version for {name}")
    return path


def survey(folder):
    nz = {"pm13_061a": [], "pm13_061b": []}
    with checked(folder, "tags.txt").open() as f:
        rows = csv.reader(f, delimiter=" ")
        next(rows)  # The body has an extra leading row number.
        inventory = {r[1]: (r[2], int(r[3]), int(r[6]), int(r[5])) for r in rows}
    seen = set()
    with checked(folder, "clall.txt").open("rb") as f:
        if next(f).split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("Unexpected schema")
        for line in f:
            _, elapsed, tag, _ = line.split()
            name = tag.strip(b'"').decode()
            seen.add(name)
            if name in nz:
                nz[name].append(float(elapsed))
    for tag, stamps in nz.items():
        if inventory[tag][:2] != ("Kaikoura", 2013):
            raise ValueError("Unexpected region or year")
        stamps.sort()
        gaps = [b-a for a, b in zip(stamps, stamps[1:])]
        print(tag, "inventory clicks", inventory[tag][2], "rows", len(stamps),
              "unique times", len(set(stamps)), "gaps >5s", sum(g > 5 for g in gaps),
              "max gap (s)", round(max(gaps), 1))
        print(tag, "inventory duration, first and last mark (s)", inventory[tag][3],
              round(stamps[0], 3), round(stamps[-1], 3))
    a, b = nz.values()
    # Stress the hypothetical origin, without matching any clicks or using z.
    for offset in (2640, 2699, 2700, 2701, 2760):
        span = min(a[-1], b[-1]+offset) - max(a[0], b[0]+offset)
        print("hypothetical start difference (s)", offset,
              "intersection of outer spans (min)", round(max(0, span)/60, 3))

    with checked(folder, "956fs.csv").open() as f:
        glides = {r["ID"] for r in csv.DictReader(f)}
    photos = defaultdict(set)
    with checked(folder, "m2s4z.csv").open() as f:
        for row in csv.DictReader(f):
            if row["Image"] != "NA":
                photos[row["ind"]].add(row["chunk"])
    for stem in ["sw21_230", "sw21_232", "sw22_201", "sw22_234"]:
        for suffix in "ab":
            tag = stem + suffix
            print(tag, "in glide table", tag in glides, "in click table", tag in seen,
                  "image groups", len(photos[tag]))
    for stem in ["pm10_227", "sw03_249", "sw03_253", "sw16_134", "sw21_215"]:
        print(stem, "click IDs", sorted(k for k in seen if k.startswith(stem)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    survey(p.parse_args().folder)
