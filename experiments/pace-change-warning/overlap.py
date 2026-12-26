"""Recording inventory only. Usage: python -I overlap.py DATA [issues.csv]

Read the five inventory-*.csv.gz files in DATA. Fetch only missing earlier
inventories by commit, in memory. Cached versions may be put in DATA as
e.g. 2331-whales-adeon-2018-2020.csv.gz. Print no source observations.
"""

import csv
import datetime as dt
import gzip
import hashlib
from pathlib import Path
import sys
import urllib.request


# The same leaders tables have the same file hashes in #2325 and #2331.
REVISIONS = {
    2325: "abarsegov/whales2human/14184f8b821faacae022ebeb0f4bbcb24d8943f4/experiments/leaders",
    2331: "abarsegov/whales2human/a40f6b9353ce222defb74b3eb478292870999a8c/experiments/leaders",
    2634: "QuiltyVal/whales2human/453430bb40b3216cd09fb3c01c0dff7b36b6c627/experiments/shru-pace",
    2986: "lemonleks/whales2human/ec3e8f423492d92fe9789ec87dec7933ad46bde9/experiments/whale-minutes",
}
LEADERS = {
    "whales-adeon-2018-2020.csv.gz": "bb66137c418097bfe7746f036a7702339a9cf9a59767d6662f577d3934af607d",
    "whales-northeast-2022.csv.gz": "ab6518ac05b857015d7418b6b6276118d882f724a54d834cecc7486307349442",
    "whales-northeast-2023.csv.gz": "7acec729459bbc4ea3363ddd773d1c9e2b21ca8c59318fab1a7d01cd3e2eeb82",
    "whales-northeast-2024.csv.gz": "2e6ffe0718d2f5ea8a58512a5a7bb29157460a23d178db76803f2b7ea48fc817",
}
FILES = {
    "atlantic_files.csv": "c67719a614bf4b0fda3ff5ad63a0aefcd09d40d0f0365c5817adf501523bdd65",
    "atlantic_dense_files.csv": "533c5d4df977f35043eb5a1c148f84d4ea05f894f5bd4e6cb717d5ce16d85901",
}
INVENTORY = {
    "2022": "2babd9ff9420d8ef5a14a3d12b902ef641f4056e6a796b81c2409477056c14bf",
    "2023": "fa271377246c60fa783e0fdff4b2eb4ec8f455230626383ccce8c1311fa7c201",
    "2024": "6d7df56c72851186bca5cb494dd69f4b5d56803f8bf1ebefbb9841840e2dbbd8",
    "BLE2018-384": "ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a",
    "BLE2019-705": "3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627",
}
RECORDERS = "637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1"


def read(folder, pr, name, digest):
    local = folder / (f"{pr}-{name}" if "/" not in name else "inventory-" + name.split("/")[-1])
    if local.is_file():
        data = local.read_bytes()
    else:
        url = f"https://raw.githubusercontent.com/{REVISIONS[pr]}/{name}"
        with urllib.request.urlopen(url, timeout=90) as stream:
            data = stream.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"changed file in #{pr}: {name}")
    if name.endswith(".gz"):
        data = gzip.decompress(data)
    return csv.DictReader(data.decode("utf-8").splitlines())


def main(folder, issues=None):
    device = {x["recorder"]: x["amar"] for x in read(folder, 2986, "recorders.csv", RECORDERS)}
    leaders = [{x["recording"] for name, digest in LEADERS.items()
                for x in read(folder, pr, name, digest)} for pr in [2325, 2331]]
    assert leaders[0] == leaders[1]
    earlier = leaders[0]
    dense = {x["file"].removesuffix(".flac") for name, digest in FILES.items()
             for x in read(folder, 2634, name, digest)}

    def show(label, files):
        dates = lambda s: len({x.split(".")[1][:8] for x in s})
        print(label, len(files), dates(files), len(files & earlier), dates(files & earlier),
              len(files & dense), len(files & earlier & dense))

    print("recorder files dates #2331/#2325 files dates #2634 files both")
    all_files, crossing = set(), set()
    for rec, digest in INVENTORY.items():
        selected = set()
        for row in read(folder, 2986, "recordings/" + rec + ".csv.gz", digest):
            t = row["recording"]
            if ((rec == "BLE2018-384" and t[:8] >= "20191028") or
                    (rec == "BLE2019-705" and t[:8] < "20191028")):
                continue
            stamp = dt.datetime.strptime(t, "%Y%m%dT%H%M%SZ")
            key = device[rec] + "." + t
            selected.add(key)
            if (stamp + dt.timedelta(seconds=int(row["seconds"]), microseconds=-1)).date() != stamp.date():
                crossing.add(key)
        all_files.update(selected)
        show(rec, selected)
    show("Candidate", all_files)
    show("Crosses_midnight", crossing)
    show("Within_day", all_files - crossing)
    if issues is not None:
        with open(issues, encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        for name, keep in [("Issued", rows), ("Scored", [r for r in rows if r["b2"]])]:
            keys = {device[x["recorder"]] + "." + x["recording"] for x in keep}
            if not keys <= (all_files - crossing):
                raise ValueError("Unmatched issue locator")
            show(name, keys)


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
