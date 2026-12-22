"""Read the public device XML. These records alone do not fix the spatial map."""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree as ET

from inventory import BUCKET, HERE, IDS, digest, get, put, read_rows, root


def xml(row):
    path = row["path"]
    data = get(BUCKET + path)
    assert digest(data) == row["sha256"]
    element = ET.fromstring(data)
    return path, element


if __name__ == "__main__":
    meta = [r for r in read_rows(HERE / "metadata.csv") if r["path"].endswith("xml")]
    with ThreadPoolExecutor(6) as pool:
        records = dict(pool.map(xml, meta))
    rows = []
    for s in IDS:
        for d in (3, 4):
            base = root(s, d) + "docs/"
            conf = records[base + "config.xml"]
            sensors = records[base + "sensors.xml"]
            rows.append(
                {
                    "site": s,
                    "dep": d,
                    "unit": IDS[s][d - 3],
                    "channels": conf.findtext(".//nChannel"),
                    "rates": "/".join(x.text for x in conf.findall(".//rate")),
                    "channel_id": "/".join(x.text for x in conf.findall(".//channel/id")),
                    "sources": "/".join(x.text for x in conf.findall(".//channel/source")),
                    "sensor_records": len(sensors),
                }
            )
    put(Path(sys.argv[1]) / "hardware.csv", rows)
