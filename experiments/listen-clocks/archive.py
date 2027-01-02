"""Public raw catalogue check, live and subject to change. No order or audio."""

import hashlib
import json
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import urlopen

MAP = (
    "https://services2.arcgis.com/C8EMgrsFcRFL6LrL/arcgis/rest/services/"
    "passive_acoustic_data_230911/FeatureServer/"
)
BUCKET = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
ISO = (
    "https://data.noaa.gov/waf/NOAA/NESDIS/NGDC/MGG/passive_acoustic/"
    "iso/xml/LISTEN_GoMex_Raw_Audio.xml"
)


def fetch(url, **params):
    with urlopen(url + "?" + urlencode(params), timeout=60) as f:
        data = json.load(f)
    if (
        "error" in data
        or data.get("exceededTransferLimit")
        or data.get("nextPageToken")
    ):
        raise ValueError("Check error or new records before interpreting")
    return data


def interval(record, field):
    details = json.loads(record[field])
    if set(details) != {"1"}:
        raise ValueError("Check multiple intervals")
    return tuple(map(datetime.fromisoformat, details["1"]["Date Range"].split(" to ")))


def main():
    with urlopen(ISO, timeout=60) as f:
        raw = f.read()
    print(
        "ISO",
        hashlib.sha256(raw).hexdigest(),
        "unavailable notice",
        b"currently not publicly available" in raw,
    )
    for obj in fetch(BUCKET, prefix="listen/", fields="items(name,size),nextPageToken")[
        "items"
    ]:
        print(obj["name"], obj["size"])
    records = {}
    for layer in ("0", "1"):
        data = fetch(
            MAP + layer + "/query",
            where="PROJECT_NAME='LISTEN' AND NUMBER_CHANNELS=4",
            returnGeometry="false",
            f="json",
            outFields="DATA_COLLECTION_NAME,DATA_COLLECTIONS_ID,METADATA_PATH,"
            "CLOUD_PATH,DATA_QUALITY,SAMPLING_DETAILS",
        )
        for feature in data["features"]:
            r = feature["attributes"]
            key = r["DATA_COLLECTION_NAME"]
            if key in records:
                raise ValueError("Repeated series")
            records[key] = r
    for site in ("GC_14", "MR_03"):
        pair = [records[f"ListenGoMex_{site}_{i}_C4"] for i in ("01", "02")]
        for r in pair:
            sampling = json.loads(r["SAMPLING_DETAILS"])["1"]
            print(
                r["DATA_COLLECTION_NAME"],
                r["DATA_COLLECTIONS_ID"],
                "metadata/audio",
                bool(r["METADATA_PATH"]),
                bool(r["CLOUD_PATH"]),
                json.loads(r["DATA_QUALITY"])["1"]["Quality"],
                sampling.get("Sample Rate (Hz)")
                or 1000 * sampling["Sample Rate (kHz)"],
            )
        for field in ("SAMPLING_DETAILS", "DATA_QUALITY"):
            starts, ends = zip(*(interval(r, field) for r in pair))
            print(site, field, max(starts), min(ends), min(ends) - max(starts))


if __name__ == "__main__":
    main()
