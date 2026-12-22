"""Build the four reading packets of the second reading from a folder of paper texts.

TEXTS holds one folder per paper, named like 10_1098_rsos_150372, with full.txt or abstract.txt.
"""
import csv
import json
import pathlib
import random
import re
import shutil
import sys

from frame import blocks

HERE = pathlib.Path(__file__).parent
TEXTS, OUT = map(pathlib.Path, sys.argv[1:3])
DATES = ' ["These dates" are 2018-10-19, 2019-03-29, 2019-05-17, 2019-06-07, 2019-06-09 and 2019-06-12.]'


def table(name, key):
    with open(HERE / name) as f:
        return {r[key]: r for r in csv.DictReader(f)}


def plain(text):
    text = re.sub(r"https?://\S*?(?=[)\s]|$)|\]\([^)]*\)", lambda m: "]" if m[0].startswith("](") else "", text)
    return text.replace("[", "").replace("]", "")


def swap(block, true, altered):
    for i, part in enumerate(true.split("…")):
        block = block.replace(plain(part).strip(), "" if i else altered, 1)
    return re.sub(r"  +", " ", block)


def paper_text(work):
    folder = TEXTS / re.sub(r"\W+", "_", work)
    for name, kind in (("full.txt", "full text"), ("abstract.txt", "abstract only")):
        if (folder / name).exists():
            return folder / name, kind
    return None, None


text_of = {(p, n): t for p, n, t in blocks()}
sample, works = table("sample.csv", "rank"), table("works.csv", "work")
statements = [r for r in table("statements.csv", "rank").values() if r["checked"] == "yes"]
altered = {"small": table("plants-small.csv", "rank"), "altered": table("plants.csv", "rank")}

rng = random.Random(20261222)
order = sorted({r["work"] for r in statements})
rng.shuffle(order)
group = {w: i % 4 for i, w in enumerate(order)}

packets = [[] for _ in range(4)]
for r in statements:
    rank, work, true = r["rank"], r["work"], r["statement_or_reason"]
    path, kind = paper_text(work)
    if not path:
        continue
    block = plain(text_of[sample[rank]["page"], int(sample[rank]["line"])])
    base = {"paper": f"{works[work]['first_author']} {works[work]['year']}, {works[work]['title']}",
            "text": path.parent.name + ".txt", "text_kind": kind}
    extra = DATES if rank == "72" else ""
    packets[group[work]].append((rank, "true", path, {**base, "statement": plain(true), "context": block + extra}))
    for version, plants in altered.items():
        if rank in plants:
            new = plants[rank]["altered_statement"]
            new = plain(new) if version == "small" else new
            packets[(group[work] + 1 + int(rank) % 3) % 4].append(
                (rank, version, path, {**base, "statement": new, "context": swap(block, true, new)}))

key = [["id", "rank", "version"]]
for g, items in enumerate(packets):
    rng.shuffle(items)
    (OUT / f"g{g}/texts").mkdir(parents=True)
    listed = []
    for i, (rank, version, path, item) in enumerate(items, 1):
        key.append([f"n{g}{i:02d}", rank, version])
        listed.append({"id": f"n{g}{i:02d}", **item})
        shutil.copy(path, OUT / f"g{g}/texts" / item["text"])
    (OUT / f"g{g}/items.json").write_text(json.dumps(listed, ensure_ascii=False, indent=1))
with open(OUT / "key.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows(key)
print([len(p) for p in packets])
