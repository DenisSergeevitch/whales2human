"""T-1196. Inspect Gulf tag detections and two Caribbean tables without joining names."""
from collections import Counter
from csv import DictReader
from hashlib import file_digest
from pathlib import Path
import sys


def check(path, expected):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(path)


def gulf(path):
    check(path, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    with path.open("rb") as f:
        print("S429C fields", next(f).decode().strip())
        counts = Counter(line.split()[2].strip(b'"') for line in f)
    for prefix in (b"sw02_239", b"sw02_254"):
        group = {k.decode():v for k,v in counts.items() if k.startswith(prefix)}
        print(prefix.decode(), sum(group.values()), sorted(group.items()))


def caribbean(root):
    manifest = root/"data/manifest.csv"
    check(manifest, "d261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d")
    with manifest.open(encoding="utf-8") as f:
        files = {r["path"]:r for r in DictReader(f)}
    print("S744C files", len(files), Counter(Path(k).suffix for k in files))
    for name in ("data/dswp/buzz_events.csv", "data/ceti2024/buzz_features.csv"):
        check(root/name, files[name]["sha256"])
        with (root/name).open(encoding="utf-8", newline="") as f:
            table = DictReader(f)
            print(name, sum(1 for _ in table), "rows", *table.fieldnames)


if __name__ == "__main__":
    gulf(Path(sys.argv[1]))
    caribbean(Path(sys.argv[2]))
