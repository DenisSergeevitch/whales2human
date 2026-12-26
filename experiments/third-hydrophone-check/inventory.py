"""python3 inventory.py CACHE INPUT. Requires curl only for a cold/incomplete cache.

INPUT contains the T-3249 shortlist.csv and decisions.csv. Download BLE catalogue
pages, metadata and bytes 0-41 of preceding 512 kHz FLACs, never full recordings.
Re-use a complete CACHE offline. Use a new directory for a fresh archive check.
Write ble-manifest.csv and coverage512.csv there. Times use the T-3249 clock model.
"""

import csv, hashlib, json, re, subprocess, sys
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

cache, inputs = map(Path, sys.argv[1:])
bucket = "noaa-passive-bioacoustic"
api = f"https://storage.googleapis.com/storage/v1/b/{bucket}/o?"
base = f"https://storage.googleapis.com/{bucket}/"
site = "adeon/audio/ble/"
pins = {
    "shortlist.csv": "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4",
    "decisions.csv": "42b62ce693707a4fa57bc169dad157447312f6acb6849683758b0c4390d4bd43",
    "ble-keys.json": "facf3fa586bbb444095f90f70e8a13beb22e7348a9e64ec14815177a16b350fb",
    "names512_384.json": "1bc67877215f8517407dcbad32b10c024758f6333611a52e9fbeb2b31537cee5",
    "names512_705.json": "7878a51b9f27bbfdd51b33df9a145a8b0a23699c5a64d439314040e3fff76f77",
    "meta": "81baea8d5f60a9af22bb3dc8cc24a65fc7ae8681af5551b07807729ee93b4626",
    "head512": "390de42f949a90b795858d75633820d3748cbe292c2822a59598b03fa5cb0df3",
}


def check(name, raw):
    if hashlib.sha256(raw).hexdigest() != pins[name]:
        raise ValueError(
            f"SHA-256 mismatch for {name}. Check cache or upstream changes."
        )


def fetch(url, *args):
    return subprocess.check_output(
        ["curl", "-fsSL", "--retry", "3", "--max-time", "45", *args, url]
    )


def listing(prefix, fields, **params):
    params = dict(
        prefix=prefix, maxResults=1000, fields=fields + ",nextPageToken", **params
    )
    while True:
        page = json.loads(fetch(api + urlencode(params)))
        yield from page.get("prefixes" if fields == "prefixes" else "items", [])
        if not page.get("nextPageToken"):
            break
        params["pageToken"] = page["nextPageToken"]


def catalogue(name, produce):
    path = cache / name
    values = json.loads(path.read_bytes()) if path.exists() else list(produce())
    raw = json.dumps(values, sort_keys=True, separators=(",", ":")).encode()
    check(name, raw)
    if not path.exists():
        path.write_bytes(raw)
    return values


def objects(folder, keys, *args):
    def read(key):
        path = cache / folder / Path(key).name
        if not path.exists():
            path.write_bytes(fetch(base + key, *args))
        return path.read_bytes()

    (cache / folder).mkdir(exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        blobs = list(pool.map(read, sorted(keys)))
    check(folder, b"".join(blobs))
    return dict(zip(sorted(keys), blobs))


def metadata_keys():
    def metadata_key(stream):
        names = [o["name"] for o in listing(stream + "metadata/", "items(name)")]
        (key,) = [s for s in names if s.endswith(".json")]
        return key

    streams = sorted(listing(site, "prefixes", delimiter="/"))
    with ThreadPoolExecutor(6) as pool:
        yield from pool.map(metadata_key, streams)


def inventory():
    keys = catalogue("ble-keys.json", metadata_keys)
    devices = {}
    with (cache / "ble-manifest.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "object sha256 device start end intersects_window sensor_ids_if_in_window".split()
        )
        for key, raw in objects("meta", keys).items():
            d = json.loads(raw)
            if "START_DATE" in d:
                start, end = [
                    datetime.strptime(d[k], "%d-%b-%Y").date().isoformat()
                    for k in ("START_DATE", "END_DATE")
                ]
                device = re.search("amar[0-9]+", d["PACKAGE"], re.I).group().upper()
            else:
                start = d["deployment"]["audio_start"][:10]
                end = d["recovery"]["audio_end"][:10]
                device = d["instrument_id"]
            active = start <= "2019-11-16" and end >= "2019-10-28"
            sensors = d["RECORDER_ID"].replace(" ", "") if active else ""
            if active:
                devices.setdefault(device, []).append(set(sensors.split(",")))
            w.writerow(
                [
                    key,
                    hashlib.sha256(raw).hexdigest(),
                    device,
                    start,
                    end,
                    int(active),
                    sensors,
                ]
            )
    print(
        "BLE streams",
        len(keys),
        "intersecting",
        sum(map(len, devices.values())),
        "devices",
        len(devices),
    )
    for dev, groups in sorted(devices.items()):
        print(
            dev,
            "streams",
            len(groups),
            "sensors",
            len(set.union(*groups)),
            "shared ID",
            ",".join(sorted(set.intersection(*groups))),
        )


def neighbours(device, correction, windows):
    prefix = f"{site}adeon_ble_amar{device}.1.512/audio/AMAR{device}."
    files = catalogue(
        f"names512_{device}.json",
        lambda: listing(
            prefix,
            "items(name,size,md5Hash)",
            startOffset=prefix + "20191027",
            endOffset=prefix + "20191118",
        ),
    )
    times = []
    for item in files:
        stamp = datetime.strptime(item["name"].split(".")[-2], "%Y%m%dT%H%M%SZ")
        times.append(int(stamp.replace(tzinfo=timezone.utc).timestamp()) + correction)
    for group in windows:
        for utc in group:
            t = int(datetime.fromisoformat(utc.replace("Z", "+00:00")).timestamp())
            i = bisect_right(times, t)
            if not 0 < i < len(times):
                raise ValueError("Missing bracketing files at " + utc)
            yield [
                device,
                len(group),
                utc,
                t - times[i - 1],
                times[i] - t,
                files[i - 1]["name"],
                files[i]["name"],
            ]


def duration(raw):
    # FLAC STREAMINFO packs the rate and total sample count into a 64-bit word.
    word = int.from_bytes(raw[18:26], "big")
    rate, samples = word >> 44, word & ((1 << 36) - 1)
    if (
        len(raw) != 42
        or raw[:4] != b"fLaC"
        or raw[4] & 127
        or int.from_bytes(raw[5:8], "big") != 34
        or rate != 512000
        or samples == 0
    ):
        raise ValueError("Invalid 512 kHz STREAMINFO")
    return samples / rate


cache.mkdir(parents=True, exist_ok=True)
windows = []
for name in ("shortlist.csv", "decisions.csv"):
    data = (inputs / name).read_bytes()
    check(name, data)
    windows.append([r["utc"] for r in csv.DictReader(data.decode().splitlines())])
inventory()
# Consecutive files on a single recorder stream are assumed non-overlapping.
rows = list(neighbours(384, -51, windows)) + list(neighbours(705, 0, windows))
headers = objects(
    "head512", {r[5] for r in rows}, "--range", "0-41", "--max-filesize", "1024"
)
print("512 kHz preceding FLAC headers", len(headers))
stats = {}
with (cache / "coverage512.csv").open("w", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(
        "instrument n utc since_prev until_next prev next duration gap_before gap_after overlap".split()
    )
    for row in rows:
        seconds = duration(headers[row[5]])
        before, after = round(row[3] - seconds, 6), row[4] - 60.0
        overlap = int(min(before, after) < 0)  # half-open minute
        writer.writerow([*row, seconds, before, after, overlap])
        stats.setdefault(tuple(row[:2]), []).append((overlap, before, after))
for (device, n), values in stats.items():
    hits, left, right = zip(*values)
    print(
        f"AMAR{device} overlaps {sum(hits)}/{n} min gaps before/after (s) {min(left):.3f}/{min(right):.3f}"
    )
