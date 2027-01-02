#!/usr/bin/env python3
"""Chooses the recordings of the second season by lot, before any of them is opened.

    python3 choose_four.py hours.csv

From the tables of @lemonleks (../whale-minutes/minutes, T-2986): every recording in which four microphones followed whales in LEAST minutes or more, at most TWO of one day, in an order drawn by lot from the name of the recorder.
Blake up to 80, Savannah and Wilmington all there are, Virginia Canyons, Hatteras and Jacksonville 40 each, Charleston Bump all there are. The two seasons at Wilmington are two recorders.
Asks the archive only for the names and sizes of its files. ALL: at every third recording the cuts are made at all four microphones.
"""
import collections, csv, gzip, json, pathlib, random, sys, urllib.parse, urllib.request

HERE = pathlib.Path(__file__).resolve().parent; LEAST, TWO, ALL = 4, 2, 3
FROM = {"BLE2019-705": ("ble", 80), "SAV2019-679": ("sav", 99), "WIL2019-532": ("wil", 99), "WIL2020-371": ("wil", 99), "VAC2019-510": ("vac", 40), "HAT2019-378": ("hat", 40), "JAX2020-495": ("jax", 40), "CHB2019-706": ("chb", 99)}


def files(net, place, box, rate):
    """{stamp: (name, bytes, MD5)} of the recordings with four channels at 16,000 samples a second"""
    o, page = {}, ""
    while True:
        q = json.load(urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(dict(prefix=f"{net}/audio/{place}/{net}_{place}_amar{box}.1-2-3-4.{rate}/audio/", fields="items(name,size,md5Hash),nextPageToken", maxResults=1000, **({"pageToken": page} if page else {}))), timeout=90))
        for f in q.get("items", []):
            if f["name"].endswith(".flac"): o[f["name"].split(".")[-2]] = f["name"], int(f["size"]), f["md5Hash"]
        page = q.get("nextPageToken")
        if not page: return o


def main(out):
    O = []
    for rec, (p, most) in FROM.items():
        M = collections.defaultdict(set); D = collections.defaultdict(set); new = rec == "WIL2020-371"; F = files("aeon" if new else "adeon", p, rec.split("-")[1], "16000" if new else "16")
        for m in csv.DictReader(gzip.open(HERE.parent / "whale-minutes" / "minutes" / f"{rec}.csv.gz", "rt")): M[m["recording"]].add(m["minute"]); m["range"] and D[m["recording"]].add(m["minute"])
        K = sorted(k for k in M if len(M[k]) >= LEAST); lost = [k for k in K if k not in F]; random.Random(rec).shuffle(K); day = collections.Counter(); n = 0
        for k in K:
            if n == most: break
            if k in F and day[k[:8]] < TWO: day[k[:8]] += 1; O.append(dict(recorder=rec, stamp=k, whale_minutes=len(M[k]), with_distance=len(D[k]), all_four=int(n % ALL == 0), bytes=F[k][1], md5=F[k][2], file=F[k][0])); n += 1
        print(f"{rec}: {len(K)} recordings with whales in {LEAST} minutes or more, {len(lost)} of them not in the archive, {n} drawn from {len(day)} days")
    with open(out, "w", newline="") as f: c = csv.DictWriter(f, O[0], lineterminator="\n"); c.writeheader(); c.writerows(O)
    print(len(O), "recordings,", round(sum(o["bytes"] for o in O) / 1e9, 1), "GB,", sum(o["all_four"] for o in O), "with all four microphones cleaned")


if __name__ == "__main__": main(sys.argv[1])
