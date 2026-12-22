"""Metadata only. Read STREAMINFO, never decode audio on old deployments."""

import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlencode

from inventory import API, BUCKET, IDS, digest, get, put


def older(site):
    prefix = "adeon/audio/" + site.lower() + "/"
    prefixes = json.loads(get(API + urlencode({"prefix": prefix, "delimiter": "/"})))["prefixes"]
    return [p for p in prefixes if re.search(r"amar\d+\.1/$", p)]


def probe(p):
    q = {"prefix": p + "audio/", "maxResults": 1, "fields": "items(name)"}
    name = json.loads(get(API + urlencode(q)))["items"][0]["name"]
    raw = subprocess.check_output(
        ["curl", "--retry", "3", "--range", "0-41", "-fsSL", BUCKET + quote(name)]
    )
    assert raw[:4] == b"fLaC" and len(raw) == 42
    flags = int.from_bytes(raw[18:26], "big")
    return {
        "first_object": name,
        "channels": 1 + ((flags >> 41) & 7),
        "rate": flags >> 44,
        "header_sha256": digest(raw),
    }


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as pool:
        roots = [p for group in pool.map(older, IDS) for p in group]
        put(Path(sys.argv[1]) / "legacy.csv", list(pool.map(probe, roots)))
