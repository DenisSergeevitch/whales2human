"""What the lander itself recorded around 26 June 2018: its sound, and the tilt and the range to the surface of its sonar. lander.py FOLDER

Fetches four sound files (30 MB) and the first 20 pings of 144 sonar files (40 MB). Prints result.txt."""
import csv
import datetime as dt
import hashlib
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile

FOLDER, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent
SOUND = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/vac/adeon_vac_amar506.1/audio/AMAR506.1."
SONAR = "https://noaa-wcsd-pds.s3.amazonaws.com/data/raw/Stationary_Recorder/ADEON/en626-vac-55144/AZFP/"
FILES = {"20180626T210044Z": "a73aa70535a50e0a620b0cac1d0d895dcc0ead5bdfa356534eec72134ec2af77",
         "20180626T212044Z": "88ea45757a902aca899490a03b3f4a71ccef397e4bc0eefefdfa6ea394e2312a",
         "20180626T214044Z": "dc3ad800ee1ff440ddcf1d472fa6696a10813575ecadea4bda963d39fc10e867",
         "20180626T220044Z": "4cb1f3229f6e010fe749e3dcc4f7790768d7938d5f1c24fc43ef5a620f1f895d"}
PING, PINGS, HEAD, BINS = 13464, 20, 124, 667
HOURS = [dt.datetime(2018, 6, 24) + dt.timedelta(hours=h) for h in range(144)]


def fetch(wanted, *options):
    missing = [(url, path) for url, path in wanted if not path.exists()]
    if missing:
        config = "".join(f'url = "{url}"\noutput = "{path}"\n' for url, path in missing)
        subprocess.run(["curl", "-qfsS", "--retry", "2", "--parallel", "--parallel-max", "12", *options, "-K", "-"], input=config, text=True, check=True)


def minutes():
    fetch([(f"{SOUND}{name}.flac", FOLDER / f"{name}.flac") for name in FILES])
    for name, sha in FILES.items():
        path = FOLDER / f"{name}.flac"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, path
        x, rate = soundfile.read(path)
        for i in range(0, len(x), 60 * rate):
            piece = x[i:i + 60 * rate]
            yield dt.datetime.strptime(name, "%Y%m%dT%H%M%SZ") + dt.timedelta(seconds=i / rate), 10 * np.log10(np.mean(piece ** 2))


def sonar():
    """hour, tilt as the instrument counts it, range to the surface in bins: medians of the first 20 pings"""
    wanted = [(f"{SONAR}{t:%y%m%d%H}.01A", FOLDER / f"{t:%y%m%d%H}.pings") for t in HOURS]
    fetch(wanted, "-r", f"0-{PING * PINGS - 1}")
    digest = hashlib.sha256()
    for t, (_, path) in zip(HOURS, wanted):
        raw = path.read_bytes()
        digest.update(raw)
        pings = [raw[i * PING:(i + 1) * PING] for i in range(PINGS)]
        tilt = [struct.unpack_from(">H", ping, 110)[0] for ping in pings]
        echo = [np.frombuffer(ping, ">u4", BINS, HEAD) + np.frombuffer(ping, np.uint8, BINS, HEAD + 4 * BINS) * 2. ** 32 for ping in pings]
        yield t, np.median(tilt), np.median([300 + e[300:420].argmax() for e in echo])
    print("SHA-256 of the 144 pieces of sonar, one after the other:", digest.hexdigest())


ship = [row for row in csv.DictReader((HERE / "track.csv").open()) if row["utc"].startswith("2018-06-26")]
at = lambda when: np.interp(when.timestamp(), [dt.datetime.fromisoformat(r["utc"]).timestamp() for r in ship], [float(r["distance_m"]) for r in ship], right=np.nan)
print("Sound of channel 1, by the minute, and how far the ship had gone by then")
for when, level in minutes():
    print(f"  {when:%H:%M:%S}  {level:6.1f} dB re full scale  ship {at(when):5.0f} m")
rows = list(sonar())
print("\nSonar, 47 minutes past each hour")
for when, tilt, surface in rows:
    if dt.datetime(2018, 6, 26, 18) <= when <= dt.datetime(2018, 6, 27, 1):
        print(f"  {when:%d June %H}:47  tilt {tilt:6.0f}  surface at bin {surface:.0f}")
before = [tilt for when, tilt, _ in rows if when < dt.datetime(2018, 6, 26, 21)]
print(f"  the {len(before)} hours before: tilt {min(before):.0f} to {max(before):.0f}")
