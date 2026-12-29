"""What does NOAA's archive say of the sound of these recorders? Writes noaa.csv, one line for each change: site, deployment, from when on (universal time), good, compromised or unusable.

  python3 noaa.py

From the metadata of the sound at 200 kHz (doi 10.25921/69ge-bc95). Hawaii 18, 19, 20 and 25 are not there."""

import csv
import json
import urllib.parse
import urllib.request
from hawaii import DEPLOYMENTS

HOST = "https://storage.googleapis.com/"
SAID = {("Hawaii", 16, "2014-03-23T00:00:00"): "2014-03-23T18:00:00"}  # the days are whole ones, the remark says "Good data end 2014-03-23 1800"


def get(url):
    return json.loads(urllib.request.urlopen(url, timeout=60).read())


with open("noaa.csv", "w", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["site", "deployment", "utc_from", "noaa"])
    for d in DEPLOYMENTS.itertuples():
        place = {"Hawaii": "hawaii_k", "Kauai": "kauai_a", "Manawai": "phr_a" if d.number < 7 else "phr_b"}[d.site]
        folder = f"pifsc/audio/pipan_200/{place}/pipan_{place}_{d.number:02d}_200/metadata/"
        for x in get(f"{HOST}storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode({"prefix": folder})).get("items", []):
            if x["name"].endswith(".json"):
                for q in get(HOST + "noaa-passive-bioacoustic/" + urllib.parse.quote(x["name"]))["QUALITY_DETAILS"]["quality_details"]:
                    if q.get("quality"):
                        out.writerow([d.site, d.number, SAID.get((d.site, d.number, q["start"]), q["start"]), q["quality"].lower()])
