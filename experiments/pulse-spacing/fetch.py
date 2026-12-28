"""Fetch only public metadata for the Site M audit. Run with an external cache."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from http.client import HTTPSConnection, HTTPException
import json
from pathlib import Path
import sys
from threading import local
import time
from urllib.parse import urlencode
from urllib.request import urlopen

BUCKET = "noaa-passive-bioacoustic"
HOST = "storage.googleapis.com"
LIST = f"https://{HOST}/storage/v1/b/{BUCKET}/o?"
LOCAL = local()


def catalogue(root, deployment):
    name = root / f"{deployment}.json"
    if name.exists():
        return json.loads(name.read_bytes())
    query = {"prefix": f"mbarc_socal/audio/mbarc_lmr_socal{deployment}-m/",
             "fields": "items(name,size,md5Hash,generation),nextPageToken"}
    results = []
    while True:
        with urlopen(LIST+urlencode(query), timeout=45) as response:
            page = json.load(response)
        results.extend(page.get("items", []))
        if "nextPageToken" not in page:
            break
        query["pageToken"] = page["nextPageToken"]
    results.sort(key=lambda item: item["name"])
    name.write_text(json.dumps(results, indent=1), encoding="utf8")
    return results


def safe(name):
    if not name.isascii() or not all(c.isalnum() or c in "_./-" for c in name):
        raise ValueError("unexpected object name")
    if ".." in name or not name.startswith("mbarc_socal/audio/"):
        raise ValueError("unexpected prefix")
    return name


def header(root, item):
    name = safe(item["name"])
    dest = root / (Path(name).name+".head")
    if dest.exists():
        return True
    total = int(item["size"])
    n = min(total, 6144)
    for trial in range(4):
        con = getattr(LOCAL, "client", None)
        if con is None:
            con = LOCAL.client = HTTPSConnection(HOST, timeout=25)
        try:
            target = f"/{BUCKET}/{name}"
            con.request("GET", target, headers={"Range": f"bytes=0-{n-1}"})
            with con.getresponse() as response:
                if response.status in (429, 500, 502, 503, 504):
                    wait = int(response.getheader("Retry-After", "0"))
                    time.sleep(max(2**trial, wait))
                    raise HTTPException("temporarily unavailable")
                if response.status != 206 or response.getheader("Content-Range") != f"bytes 0-{n-1}/{total}":
                    raise HTTPException("wrong range")
                if response.getheader("x-goog-generation", item["generation"]) != item["generation"]:
                    raise HTTPException("different object generation")
                buf = response.read(n+1)
            if len(buf) != n or not buf.startswith(b"fLaC"):
                raise HTTPException("bad prefix")
            dest.write_bytes(buf)
            time.sleep(.12)
            return True
        except (OSError, HTTPException):
            con.close()
            LOCAL.client = None
            time.sleep(1+trial)
    return False


def main(root):
    root.mkdir(exist_ok=True, parents=True)
    for deployment in (31, 32):
        items = catalogue(root, deployment)
        audio = [q for q in items if q["name"].lower().endswith(".flac")]
        print(deployment, "objects and FLAC", len(items), len(audio), flush=True)
        for item in items:
            if item["name"].lower().endswith(f"/mbarc_lmr_socal{deployment}-m.json"):
                dest = root / f"deployment{deployment}.json"
                if not dest.exists():
                    with urlopen(f"https://{HOST}/{BUCKET}/"+safe(item["name"]), timeout=45) as r:
                        dest.write_bytes(r.read())
        if deployment == 31:
            assert len(audio) == 2096
            assert len({Path(row["name"]).name for row in audio}) == len(audio)
            received = 0
            with ThreadPoolExecutor(4) as pool:
                for k, success in enumerate(pool.map(lambda x: header(root, x), audio), 1):
                    received += success
                    if k % 200 == 0 or k == len(audio):
                        print("verified ranges", received, "of", k, flush=True)
    for t in ("A", "B"):
        dest = root / f"SCB_M_Lo{t}.csv"
        if not dest.exists():
            with urlopen(f"https://zenodo.org/records/12627546/files/{dest.name}?download=1", timeout=60) as r:
                dest.write_bytes(r.read())
        print(dest.name, sha256(dest.read_bytes()).hexdigest())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
