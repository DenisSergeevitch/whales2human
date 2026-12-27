"""Additional #3198 exclusion check. Read 42 bytes of FLAC metadata, no audio samples."""
import csv
import hashlib
import sys
import time
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources
from recordings import ROOT


def metadata(key):
    unit, stamp = key
    serial = unit[-3:]
    name = f"AMAR{serial}.{stamp}.flac"
    url = ROOT + f"adeon_ble_amar{serial}.1-2-3-4.16/audio/{name}"
    req = urllib.request.Request(url, headers={"Range":"bytes=0-41"})
    for i in range(4):
        try:
            with urllib.request.urlopen(req,timeout=60) as f:
                h = f.read(42)
                if f.status != 206 or len(h) != 42 or not h.startswith(b"fLaC"):
                    raise ValueError(f"Check header: {name}")
                break
        except OSError:
            if i == 3:
                raise
            time.sleep(2**i)
    # First FLAC metadata block is STREAMINFO. Rate in high 20 bits, samples in low 36.
    n = int.from_bytes(h[18:26], "big")
    count = n % (1<<36)
    if h[4]&127 or int.from_bytes(h[5:8],"big")!=34 or n>>44 != 16000 or not count:
        raise ValueError(f"Check STREAMINFO: {name}")
    return count/16000, h


def main(folder):
    sources.verify(folder)
    status, _, _ = sources.inventory(folder)
    with (folder/"keys.csv").open() as f:
        keys = set(map(tuple,list(csv.reader(f))[1:]))
    here = {(v.unit, v.stamp):v for v in status if v.unit.startswith("BLE")}
    kept = [v for v in here.values() if status[v] in ("train","audit","test")]
    earlier = [(u,s) for u,s in keys if u not in sources.UNITS[:2]]
    first = min(v.stamp for v in kept)
    if any(s >= first for u,s in earlier):
        raise ValueError("Check another Blake deployment")
    print("earlier deployments", len(earlier), "last", max(s for u,s in earlier), "first kept", first)
    missing = sorted(keys - set(earlier) - here.keys())
    print("listed candidates",len(keys & here.keys()),"missing",Counter(u for u,s in missing))
    with ThreadPoolExecutor(max_workers=4) as pool:
        durations, headers = zip(*pool.map(metadata, missing))
    print("SHA256 of headers in recorder, stamp order",hashlib.sha256(b"".join(headers)).hexdigest())
    print("longest unlisted",max(durations),"s, longest listed",max(v.seconds for v in here.values()),"s")
    distances = []
    for (unit,s), length in zip(missing,durations):
        t = datetime.strptime(s,"%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).timestamp()
        if unit.endswith("384") and "20191028" <= s < "20191117":
            t -= 51
        for v in kept:
            distances.append(max(t-v.end, v.start-(t+length))-3)
    print("minimum clearance after 3 s buffer",round(min(distances),4),"s")
    if min(distances)<=0:
        raise ValueError("Check for extra overlap")


if __name__ == "__main__":
    main(sources.external(sys.argv[1]))
