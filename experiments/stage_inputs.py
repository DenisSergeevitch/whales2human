"""Fetch or check only the pinned files for T-337, outside the repository."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lead-runs"))
import fetch  # T02 / #162, checked HTTPS downloads with ZIP range fallback

# Two further S06 v2 members. File IDs, uncompressed sizes and inclusive byte ranges.
EXTRA = {
    "sw14_119bprh10.mat": ("aee25f53-1201-420d-abaf-8125b012f5c8", 52236160, 626995915, 676034664),
    "sw15_078cprh10.mat": ("ada762ea-9210-4f48-af5c-1316204ad967", 56072576, 302494977, 355225601),
}


def inputs(root):
    for key, digest, _, url in fetch.manifest("inputs.tsv"):
        if key in ("S01", "S19A"):
            yield root / (key + ".csv"), digest, url, None
    for job in fetch.jobs(root, {"sensors"}):
        if job[0].name[5:9] in {"114b", "061b", "085a", "090a", "133b"}:
            yield job
    hashes = {Path(name).name: h for h, name in
              (line.split() for line in (HERE / "inputs.sha256").read_text().splitlines())}
    for name, (uid, *bounds) in EXTRA.items():
        url = f"https://data.mendeley.com/public-files/datasets/msvscjgtfp/files/{uid}/file_downloaded"
        yield root / "S06" / name, hashes[name], url, bounds


def checked(root, tags):
    files = {}
    for path, digest, _, _ in inputs(root):
        key = path.stem if path.suffix == ".csv" else path.name[5:9]
        if key in ("S01", "S19A") or key in tags:
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError("Unexpected input " + path.name)
            files[key] = path
    if set(files) != set(tags) | {"S01", "S19A"}:
        raise ValueError("Check tag manifest")
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    root = parser.parse_args().directory.resolve()
    if root.is_relative_to(HERE.parent):
        parser.error("choose a directory outside this checkout")
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(fetch.obtain, inputs(root)))
