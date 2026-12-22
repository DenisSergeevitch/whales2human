"""Fetch only the 15 pinned files for marked cadence, outside Git."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DEV = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "097a 100b 103a 115b 133a 134a".split()
BLOCK = dict(zip(DEV + LATER, "A J S A UNF UNF UNF S J unknown A J J".split(), strict=True))
YEAR = dict(zip(DEV + LATER, [14]*3 + [15]*6 + [16]*4, strict=True))
S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/sperm-whale-dialogues.csv"
CATALOG = "https://data.mendeley.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2"
S06 = "https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/"


def sensor(tag):
    return f"S06/sw{YEAR[tag]}_{tag}prh{'13' if tag == '134a' else '10'}.mat"


def hashes():
    wanted = {S19A, S01, *map(sensor, DEV + LATER)}
    result = {}
    for manifest in ("inputs.sha256", "recipient-pace.sha256"):
        for line in (HERE / manifest).read_text().splitlines():
            sha, key = line.split()
            if key in wanted and result.setdefault(key, sha) != sha:
                raise ValueError(f"Conflicting hashes for {key}")
    if result.keys() != wanted:
        raise ValueError("Missing version pin")
    return result


def checked(root, key):
    path = root / key
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes()[key]:
            raise ValueError("Unexpected SHA-256 for " + key)
    return path


def download(url, limit):
    cmd = ["curl", "-fsSL", "--proto", "=https", "--max-time", "240", "--retry", "2",
           "--max-filesize", str(limit), "--", url]
    return subprocess.check_output(cmd)


def fetch(root):
    if root.resolve().is_relative_to(HERE.parent):
        raise ValueError("Use an external data directory")
    urls = {source + "/" + url.rsplit("/", 1)[-1]: url for source, _, _, url in
            (line.split("\t") for line in (HERE / "lead-runs/inputs.tsv").read_text().splitlines())
            if source in ("S01", "S19A") and url.startswith("https://raw.githubusercontent.com/")}
    catalog = {}
    for key, digest in sorted(hashes().items()):
        path = root / key
        if not path.exists():
            if key.startswith("S06/"):
                if not catalog:
                    catalog = {r["filename"]: r for r in json.loads(download(CATALOG, 2_000_000))}
                entry = catalog[path.name]
                if (entry["content_details"]["sha256_hash"] != digest or
                        not re.fullmatch("[0-9a-f-]{36}", entry["id"])):
                    raise ValueError("Check catalogue for " + key)
                urls[key] = S06 + entry["id"] + "/file_downloaded"
            data = download(urls[key], 65_000_000)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Unexpected download for " + key)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(data)
        checked(root, key)
        print("verified", key, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    fetch(parser.parse_args().root)
