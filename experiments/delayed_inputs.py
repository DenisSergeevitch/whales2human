"""Optional T-391 input retrieval. Keep originals outside the checkout."""
import argparse
import json
import re
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
FETCH = run_path(str(HERE / "lead-runs/fetch.py"))
CATALOG = "https://data.mendeley.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2"
SOURCE = "https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/"


def obtain(root):
    for job in FETCH["jobs"](root, ["tables"]):
        if job[0].parent.name in ("S01", "S19A"):
            FETCH["obtain"](job)
    hashes = {p: h for file in ("inputs.sha256", "recipient/inputs.sha256")
              for h, p in map(str.split, (HERE/file).read_text().splitlines())
              if p.startswith("S06/") and (file == "inputs.sha256" or "103a" in p)}
    files = {}
    for key, digest in hashes.items():
        dest = root / key
        if not re.fullmatch(r"S06/sw1[456]_[0-9]{3}[abc]prh10\.mat", key):
            raise ValueError(key)
        if dest.is_file():
            if sha256(dest.read_bytes()).hexdigest() != digest:
                raise ValueError("Check existing file " + key)
            continue
        if not files:
            files = {f["filename"]: f for f in json.loads(FETCH["download"](CATALOG, 2_000_000))}
        f = files[dest.name]
        if (f["content_details"]["sha256_hash"] != digest or
                not re.fullmatch("[0-9a-f-]{36}", f["id"])):
            raise ValueError("Check catalog entry " + key)
        data = FETCH["download"](SOURCE + f["id"] + "/file_downloaded", 80_000_000)
        if sha256(data).hexdigest() != digest:
            raise ValueError("Wrong download for " + key)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as stream:
            stream.write(data)
        print("verified", dest.name, flush=True)
    print("Verified", len(hashes), "motion files and two tables")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    folder = parser.parse_args().root.resolve()
    if folder.is_relative_to(HERE.parent):
        parser.error("Choose an input directory outside the repository.")
    obtain(folder)
