"""Fetch the public tables and deployment metadata. No PmBoat or Gulf audio download."""
import csv
import json
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

GCS = "https://storage.googleapis.com/"
BUCKET = "noaa-passive-bioacoustic"
PLOS = "https://journals.plos.org/plosone/article/file?type="
TABLES = {
    "s1.pdf": PLOS+"supplementary&id=10.1371/journal.pone.0304744.s001",
    "cohen.xml": PLOS+"manuscript&id=10.1371/journal.pone.0264988",
    "gofmx_dates4.m": "https://raw.githubusercontent.com/MarineBioAcousticsRC/"
                      "2010-2021_timeseries_analysis/26a0571303a9dd200a26f085c4fc8efdf6efe0c5/gofmx_dates4.m",
    "version4.json": "https://datadryad.org/api/v2/versions/298990/files",
    "SpermWhale_5minBin.csv": "https://zenodo.org/records/10017459/files/SpermWhale_5minBin.csv?download=1",
}


def download(url, path):
    if not path.exists():
        with urlopen(url, timeout=90) as res:
            body = res.read(20000001)
        if len(body) > 20000000:
            raise ValueError("unexpected response size")
        path.write_bytes(body)


def main(folder):
    (folder/"noaa").mkdir(parents=True, exist_ok=True)
    for key, url in TABLES.items():
        download(url, folder/key)
    with open("experiments/peak-spacing/files.csv", encoding="utf8") as fp:
        prefixes = {r["object"].rsplit("/audio/", 1)[0] for r in csv.DictReader(fp)}
    for prefix in sorted(prefixes | {"mbarc_onslowbay/audio/swal_uswtr06-e"}):
        path = folder/"noaa"/(prefix.split("/")[-1]+".json")
        if path.exists():
            continue
        params = urlencode({"prefix": prefix+"/metadata/", "fields": "items(name),nextPageToken"})
        with urlopen(f"{GCS}storage/v1/b/{BUCKET}/o?{params}", timeout=45) as r:
            page = json.load(r)
        assert "nextPageToken" not in page
        item, = [x["name"] for x in page["items"] if x["name"].lower().endswith(".json")]
        download(GCS+BUCKET+"/"+item, path)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
