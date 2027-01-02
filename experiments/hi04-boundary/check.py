"""Replay HI04 joins with Python 3.10+ and public 42-byte ranges."""
from datetime import datetime
from hashlib import sha256
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = "https://storage.googleapis.com/"
BUCKET = "noaa-passive-bioacoustic"
BASE = "sanctsound/audio/hi04/sanctsound_hi04_01/"
URL = ROOT + BUCKET + "/"
FLAG = datetime(2019, 1, 14, 15, 52, 33)


def inventory():
    with urlopen(URL + BASE + "metadata/SanctSound_HI04_01.json", timeout=30) as f:
        assert sha256(f.read()).hexdigest() == (
            "7411944a762d6ea41ea348dd397f03a02abf833a3d13cae50549411fbc1eda90")
    query = dict(prefix=BASE + "audio/", fields="items(name,generation),nextPageToken")
    rows = {}
    while True:
        with urlopen(ROOT + "storage/v1/b/" + BUCKET + "/o?" + urlencode(query),
                     timeout=30) as f:
            page = json.load(f)
        for item in page["items"]:
            name = item["name"]
            if name.endswith(".flac"):
                start = datetime.strptime(name.split("_")[-1], "%Y%m%dT%H%M%SZ.flac")
                assert start not in rows
                rows[start] = name + "?generation=" + item["generation"]
        if "nextPageToken" not in page:
            return rows
        query["pageToken"] = page["nextPageToken"]


def seconds(key, digest):
    request = Request(URL + key, headers={"Range": "bytes=0-41"})
    with urlopen(request, timeout=30) as f:
        assert f.status == 206
        h = f.read(43)
    assert len(h) == 42 and h[:5] == b"fLaC\x00" and h[5:8] == bytes([0, 0, 34])
    word = int.from_bytes(h[18:26], "big")
    count = word % (1 << 36)
    assert word >> 44 == 48000 and (word >> 41) % 8 == 0 and count
    digest.update(key.encode() + b"\n" + h)
    return count / 48000


rows = inventory()
times = sorted(rows)
starts = [t for t in times if datetime(2019, 1, 7) <= t < datetime(2019, 1, 22)]
assert FLAG in starts and {t.day for t in starts} == set(range(7, 22))
end = times[times.index(starts[-1]) + 1]
assert end.date().isoformat() == "2019-01-22"
digest = sha256(rows[end].encode())
lengths = [seconds(rows[t], digest) for t in starts]
assert digest.hexdigest() == "c30f1eecccec373d834fa672739bccb324e0ad3e07141af3de80ee10b8eb49de"
print("SHA256", digest.hexdigest())
print("UTC step duration residual six-hour rotated")
scores = []
for i, (t, u) in enumerate(zip(starts, starts[1:] + [end])):
    step = int((u - t).total_seconds())
    errors = [step - d for d in (lengths[i], 21600, lengths[i-1])]
    print(t.isoformat(), step, f"{lengths[i]:.6f}", *(f"{e:.6f}" for e in errors))
    scores.append([int(abs(e) <= 1) for e in errors])
for day in range(7, 22):
    group = [s for t, s in zip(starts, scores) if t.day == day]
    print(day, len(group), *map(sum, zip(*group)))
for column in zip(*scores):
    rates = []
    for day in range(7, 22):
        kept = [v for t, v in zip(starts, column) if t.day != day]
        rates.append(sum(kept) / len(kept))
    print(sum(column), len(column), min(rates), max(rates))
