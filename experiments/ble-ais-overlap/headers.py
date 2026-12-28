"""Fetch the public BLE catalogue and just the FLAC STREAMINFO blocks."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
from subprocess import check_output
import sys
from urllib.parse import urlencode

DAYS = ("20191111", "20191112")
BUCKET = "noaa-passive-bioacoustic"
URL = "https://storage.googleapis.com/"
HZ = 16000


def cached(path, url, fetch, header=False):
    if path.exists():
        return path.read_bytes()
    if not fetch:
        raise FileNotFoundError(path)
    opts = ["--range", "0-41", "--max-filesize", "42", "-w", "%{http_code}"] if header else []
    data = check_output(["curl", "-q", "-fsS", "--retry", "3", "--max-time", "60", *opts, url])
    if header:
        if len(data) != 45 or not data.endswith(b"206"):
            raise ValueError("expected 42-byte partial response")
        data = data[:42]
    path.write_bytes(data)
    return data


def inventory(cache, recorder, date, fetch=False):
    root = f"adeon/audio/ble/adeon_ble_amar{recorder}.1-2-3-4.16/audio/AMAR{recorder}."
    prefix = root + date
    query = urlencode(dict(prefix=prefix, maxResults=1000,
                           fields="items(name,size,md5Hash),nextPageToken"))
    obj = json.loads(cached(cache / f"{recorder}-{date}.json",
                            URL + f"storage/v1/b/{BUCKET}/o?" + query, fetch))
    if obj.get("nextPageToken"):
        raise ValueError("incomplete catalogue")
    keys = sorted(v["name"] for v in obj["items"])
    assert len(keys) == len(set(keys))
    assert all(re.fullmatch(re.escape(prefix) + r"T\d{6}Z\.flac", k) for k in keys)

    def header(key):
        return cached(cache / (Path(key).stem + ".bin"), URL + BUCKET + "/" + key, fetch, True)

    digest = hashlib.sha256()
    durations = {}
    with ThreadPoolExecutor(4) as pool:
        for key, raw in zip(keys, pool.map(header, keys)):
            assert len(raw) == 42 and raw[:4] == b"fLaC" and raw[4] & 127 == 0
            assert int.from_bytes(raw[5:8], "big") == 34
            word = int.from_bytes(raw[18:26], "big")
            count = word & ((1 << 36) - 1)
            assert word >> 44 == HZ and ((word >> 41) & 7) == 3 and count > 0
            durations[key[len(root):-5]] = count
            digest.update(key.encode() + b"\0" + raw)
    return durations, digest.hexdigest()


if __name__ == "__main__":
    cache = Path(sys.argv[1])
    cache.mkdir(parents=True, exist_ok=True)
    for day in DAYS:
        for rec in ("384", "705"):
            durations, digest = inventory(cache, rec, day, True)
            print(day, rec, len(durations), digest, flush=True)
