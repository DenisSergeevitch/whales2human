"""Read the crew's three drop sheets in the archive and compare them with drops.csv and the table of positions. Standard library only.

    python3 -I experiments/gulf-recorder/sheets.py            # fetches 150 kB from the public bucket of NOAA
    python3 -I experiments/gulf-recorder/sheets.py --write    # writes drops.csv anew"""
import csv
import datetime as dt
import hashlib
import io
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep01_s1/docs/2017_HDR_GoMex_80670%20(Rockhopper)%20"
SHA256 = {"DEP2.xlsx": "2dd1101ef13f9f78a2b751bf60acd4c71ba52a485a5f02df7bfaad5cfa0a4684",
          "DEP3.xlsx": "dec4d681bf2019d3b1ad13107f61c80ae4a1797fe03a74dc70b7144950e89c5d",
          "DEP4.xlsx": "6b37e15b459c445ba56cdfecbe6d1c14fabcf9509b0163dba796a66b9e306a36"}
FIELDS = ["sheet", "row", "site", "unit", "latitude", "longitude", "drop_utc", "on_deck_utc"]
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def cells(book, name):
    """{row: {column: text}} of one sheet of a workbook"""
    words = ["".join(t.text or "" for t in s.iter(NS + "t")) for s in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    names = [s.get("name") for s in ET.fromstring(book.read("xl/workbook.xml")).iter(NS + "sheet")]
    out = {}
    for c in ET.fromstring(book.read(f"xl/worksheets/sheet{names.index(name) + 1}.xml")).iter(NS + "c"):
        v = c.find(NS + "v")
        if v is not None:
            column, row = re.fullmatch(r"([A-Z]+)(\d+)", c.get("r")).groups()
            out.setdefault(int(row), {})[column] = words[int(v.text)] if c.get("t") == "s" else v.text
    return out


def moment(day, time):
    return (dt.datetime(1899, 12, 30) + dt.timedelta(days=int(day), seconds=round(float(time) * 86400))).isoformat()


def drops(name):
    """Rows 10 to 14 of META-DATA. Columns C unit, G site, O and P place, Y and Z drop, AB and AC back on deck, AA and AD hours from UTC"""
    data = urllib.request.urlopen(URL + name, timeout=60).read()
    assert hashlib.sha256(data).hexdigest() == SHA256[name], name + " is not the file we read"
    sheet = cells(zipfile.ZipFile(io.BytesIO(data)), "META-DATA")
    for row in range(10, 15):
        r = sheet[row]
        back = "AB" in r                                          # the fourth S1 never came back
        assert r["AA"] == "0" and (not back or r["AD"] == "0")
        yield dict(zip(FIELDS, (name, str(row), r["G"], "RH" + r["C"], f"{float(r['O']):.6f}", f"{float(r['P']):.6f}",
                                moment(r["Y"], r["Z"]), moment(r["AB"], r["AC"]) if back else "")))


if __name__ == "__main__":
    read = [r for name in SHA256 for r in drops(name)]
    if "--write" in sys.argv:
        with open(HERE / "drops.csv", "w", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(read)
    assert read == list(csv.DictReader(open(HERE / "drops.csv"))), "drops.csv differs from the sheets"
    print(f"{len(read)} rows of three sheets, checksums as pinned, the same as drops.csv")
