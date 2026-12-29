"""The detector against selection tables that two other groups made with Raven Pro and published

    python3 check.py            clicks of sperm whales, the first 20 minutes of 16 days, and calls of blue whales, 1 GB of sound
    python3 check.py 1          one day of each set of settings, 0.3 GB, about two minutes
    python3 check.py hop        the five days of 2015 and 2017 to 2022 once more with a noise hop of 0.5 s, as the paper prints it, in place of 0.496 s

Sound: MBARI, Pacific Ocean Sound Recordings, CC BY 4.0, each piece checked against inputs.sha256. Tables: Oestreich and others 2024 (github.com/woestreich/cachalot_seasonal,
MIT, Raven Pro 1.6.3) and MBARI's notebook on blue whale A calls (github.com/mbari-org/pacific-sound-notebooks). The notebook names no settings, those of Perillo 2021, Figure 3, are tried.
"""

import collections
import hashlib
import json
import pathlib
import re
import sys
import urllib.request

import numpy as np

import raven_detector as r

SOUND = "https://pacific-sound-{3}khz.s3.us-west-2.amazonaws.com/{0}/{1}/MARS-{0}{1}{2}T000000Z-{3}kHz.wav"
TABLES = "https://raw.githubusercontent.com/woestreich/cachalot_seasonal/3b83f194c4cbd3851865e5a922436273975a0b54/data/{0}/MARS-{1}T000000Z-16kHz.wav.Table01.txt"
NOTEBOOK = "https://raw.githubusercontent.com/mbari-org/pacific-sound-notebooks/b03c50aea9bfca7594c1af58961ae927e9ee7acc/docs/notebooks/bluewhales/classify/blueA/PacificSoundClassifyBlueA.ipynb"
CLICKS = {
    "2015 and 2017 to 2022": (r.settings(16000, 1400, 4000, 0.008125, 0.0325, 0.0325, 512, 26, 2, 0.496), "BLED/{0}", "2015-12-01 2017-11-06 2019-02-24 2021-11-03 2022-02-27"),
    "2016": (r.settings(16000, 1400, 4000, 0.008, 0.032, 0.032, 256, 128, 2, 0.496), "BLED/{0}", "2016-09-26 2016-11-18 2016-12-11 2016-12-31"),
    "check days of 2016": (r.settings(16000, 1400, 5000, 0.008, 0.064, 0.064, 256, 128, 2, 0.496), "manual_validation/2016_test/detections", "2016-01-30 2016-02-16 2016-05-19 2016-06-13 2016-08-25 2016-10-04 2016-11-11"),
}  # fmt: skip
BLUE = [r.settings(2000, 70, 95, 9.984, 40.064, 1.024, 512, 26, *rest) for rest in ((60.032, 19.968, 50, 20, 4), (29.952, 1.024, 60, 30, 1))]
MINUTES = 20
SUMS = {x[2]: x[:2] for x in (y.split() for y in (pathlib.Path(__file__).resolve().parent / "inputs.sha256").read_text().splitlines()) if x[0] != "#"}


def get(url, last=None):
    q = urllib.request.Request(url, headers={"Range": f"bytes=0-{last}"} if last else {})
    return urllib.request.urlopen(q, timeout=300).read()


def sound(day, khz, seconds):
    """The first seconds of a day. The samples begin after the word data and their number, 332 bytes in"""
    url, last = SOUND.format(*day.split("-"), khz), 332 + 3 * 1000 * khz * seconds - 1
    raw = get(url, last)
    if [hashlib.sha256(raw).hexdigest(), f"0-{len(raw) - 1}"] != SUMS[url]:
        raise SystemExit(f"{url} is not the piece of sound that we had, see inputs.sha256")
    assert raw[324:328] == b"data", day
    b = np.zeros(((len(raw) - 332) // 3, 4), np.uint8)
    b[:, 1:] = np.frombuffer(raw, np.uint8, offset=332).reshape(-1, 3)
    return b.view("<i4")[:, 0] >> 8


def selections(day, folder):
    lines = get(TABLES.format(folder.format(day[:4]), day.replace("-", ""))).decode().splitlines()
    return np.array([[float(x) for x in np.array(line.split("\t"))[[3, 4, 7]]] for line in lines if "\tSpectrogram 1\t" in line])


def rows(table, digits=9):
    """Begin and end with all digits of the tables, nine for the clicks and six for the blue whales, occupancy with its four. A row that stands twice counts twice"""
    return collections.Counter((round(a, digits), round(z, digits), *(round(o, 4) for o in filled)) for a, z, *filled in table.tolist())


def same(a, b):
    return sum((a & b).values())


def clicks(days_each):
    good = True
    for name, (k, folder, days) in CLICKS.items():
        count = np.zeros(3, int)
        for day in days.split()[:days_each]:
            theirs, ours = (rows(t[t[:, 0] < 60 * MINUTES]) for t in (selections(day, folder), r.detect(sound(day, 16, 60 * MINUTES + 5), k)))
            count += theirs.total(), ours.total(), same(theirs, ours)
        good &= count[0] == count[1] == count[2]
        print(f"Clicks, settings of {name}: {count[0]:,} selections of Raven, {count[1]:,} here, {count[2]:,} with the same begin, end and occupancy", flush=True)
    return good


def blue():
    """The table is a cut of 21 rows, numbered 453 to 473. It joins two detectors: all of the first, and of the second those that touch none of the first"""
    text = "\n".join("".join(c["source"]) for c in json.loads(get(NOTEBOOK))["cells"])
    table = np.array([[float(x) for x in row] for row in re.findall(r"^\s*(\d+)\s+Spectrogram 1\s+1\s+70\.0\s+90\.0\s+([\d.]+)\s+([\d.]+)", text, re.M)])
    x = sound("2017-11-01", 2, 20000)
    first, second = (r.detect(x, k)[:, :2] for k in BLUE)
    alone = np.array([not ((first[:, 0] < z) & (first[:, 1] > a)).any() for a, z in second])
    ours = np.concatenate([first, second[alone]])
    ours = ours[np.argsort(ours[:, 0])][int(table[0, 0]) - 1 : int(table[-1, 0])]
    n = same(rows(table[:, 1:], 6), rows(ours, 6))
    print(f"Calls of blue whales, settings and joining assumed: {len(table)} selections of Raven, numbers {table[0, 0]:.0f} to {table[-1, 0]:.0f} of the day, {n} of ours with these numbers have the same begin and end")
    return n == len(table)


def hop():
    """0.5 s are 308 steps of 26 samples, 0.496 s are 305"""
    k, folder, days = CLICKS["2015 and 2017 to 2022"]
    count = np.zeros(3, int)
    for day in days.split():
        theirs, ours = (rows(t[t[:, 0] < 60 * MINUTES]) for t in (selections(day, folder), r.detect(sound(day, 16, 60 * MINUTES + 5), k | {"hop": round(0.5 * 16000 / 26)})))
        count += theirs.total(), ours.total(), same(theirs, ours)
    print(f"With a hop of 0.5 s: {count[0]:,} selections of Raven, {count[1]:,} here, {count[2]:,} the same. {count[0] - count[2]:,} of Raven's are missing or different, {count[1] - count[2]:,} others appear")


if __name__ == "__main__":
    if sys.argv[1:] == ["hop"]:
        sys.exit(hop())
    good = [clicks(int(sys.argv[1]) if len(sys.argv) > 1 else None), blue()]
    sys.exit(0 if all(good) else 1)
