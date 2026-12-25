"""Rebuild the sampling frame without inspecting audio. Use a fresh external directory."""

import csv
import datetime as dt
import hashlib
import io
import json
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlencode

HERE = Path(__file__).resolve().parent
BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
FIG = "https://ndownloader.figshare.com/files/30718901"
# ADEON3 and ADEON4. VAC reused a recorder number with a different object prefix.
IDS = {
    "BLE": (384, 705),
    "SAV": (509, 679),
    "CHB": (507, 706),
    "WIL": (504, 532),
    "JAX": (511, 495),
    "VAC": (510, 510),
    "HAT": (501, 378),
}


def root(site, dep):
    unit = IDS[site][dep - 3]
    label = "" if (site, dep) == ("VAC", 3) else f"adeon_{site.lower()}_"
    return f"adeon/audio/{site.lower()}/{label}amar{unit}.1-2-3-4.16/"


def get(url):
    return subprocess.check_output(["curl", "-fsSL", "--max-time", "150", "--retry", "4", url])


def digest(body):
    return hashlib.sha256(body).hexdigest()


def read_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def put(dest, rows):
    with open(dest, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def objects(row):
    site, dep = row["site"], row["dep"]
    hour = dt.datetime.fromisoformat(row["utc"])
    lower = hour - dt.timedelta(minutes=1)
    upper = hour + dt.timedelta(hours=1)
    start = root(site, dep) + "audio/AMAR" + str(IDS[site][dep - 3]) + "."
    q = {
        "startOffset": start + lower.strftime("%Y%m%dT%H%M%S"),
        "endOffset": start + upper.strftime("%Y%m%dT%H%M%S"),
        "fields": "items(name,size,md5Hash),nextPageToken",
    }
    page = json.loads(get(API + urlencode(q)))
    assert "nextPageToken" not in page
    return [
        x
        for x in page.get("items", [])
        if x["name"].startswith(start) and x["name"].endswith(".flac")
    ]


def hardware(k):
    site, dep, name = k
    path = root(site, dep) + "docs/" + name + ".xml"
    data = get(BUCKET + quote(path))
    return {"path": path, "sha256": digest(data)}


def main(dest):
    dest.mkdir(exist_ok=True, parents=True)
    blob = get(FIG)
    z = zipfile.ZipFile(io.BytesIO(blob))
    hashes = [{"path": FIG, "sha256": digest(blob)}]
    rows = []
    for name in sorted(z.namelist()):
        if not name.endswith(".csv") or Path(name).name[5] not in "34":
            continue
        dep = int(Path(name).name[5])
        site = Path(name).stem.split("_")[-1]
        data = z.read(name)
        hashes.append({"path": name, "sha256": digest(data)})
        for line, r in enumerate(csv.DictReader(io.StringIO(data.decode("latin1"))), 2):
            if r.get("ValidatedSpermWhale") != "1":
                continue

            def field(k, r=r):
                return next((v for h, v in r.items() if h.startswith(k)), "?")

            utc = dt.datetime.strptime(r["Time(UTC)"], "%Y-%m-%d %H:%M")
            rows.append(
                {
                    "utc": utc.isoformat(timespec="minutes"),
                    "site": site,
                    "dep": dep,
                    "line": line,
                    "seismic": field("ValidatedSeismic"),
                    "minke": field("ValidatedMinkeWhale"),
                    "autoMinke": field("AutomatedMinkeWhale"),
                    "dolphin": field("ValidatedDolphinClick"),
                }
            )
    rows.sort(key=lambda r: (r["utc"], r["site"], -r["dep"]))
    spent = {r["date"] for r in read_rows(HERE / "spent.csv")}
    deep_spent = {r["date"] for r in read_rows(HERE / "spent.csv") if r["site"] in ("BLE", "SAV")}
    seen = set()
    files = []
    with ThreadPoolExecutor(7) as pool:
        hashes.extend(
            pool.map(
                hardware, [(s, d, x) for s in IDS for d in (3, 4) for x in ("config", "sensors")]
            )
        )
        for r, items in zip(rows, pool.map(objects, [r for r in rows if r["dep"] >= 3])):
            if r["dep"] < 3:
                raise ValueError("expected only late deployments")
            day = r["utc"][:10]
            key = day, r["site"]
            tag = "candidate"
            if day in spent:
                tag = "spent"
            elif key in seen:
                tag = "later_hour"
            elif not items:
                tag = "no_object"
            elif "1" in (r["minke"], r["autoMinke"], r["seismic"]):
                tag = "flag"
            elif (r["site"], r["dep"]) == ("VAC", 4) and day < "2020-01-01":
                tag = "instrument"
            elif (
                r["site"] in ("BLE", "SAV")
                and min(
                    abs((dt.date.fromisoformat(day) - dt.date.fromisoformat(t)).days)
                    for t in spent
                    if t in deep_spent
                )
                <= 1
            ):
                tag = "border"
            if tag == "candidate":
                seen.add(key)
            r.update(
                status=tag, objects=len(items), first=Path(items[0]["name"]).name if items else ""
            )
            if tag != "candidate":
                continue
            take = 6 if r["site"] in ("BLE", "SAV") else 1
            for a in items[:take]:
                actual = dt.datetime.strptime(Path(a["name"]).name.split(".")[1], "%Y%m%dT%H%M%SZ")
                if (
                    actual.date().isoformat() != day
                    or (actual + dt.timedelta(minutes=9)).date() != actual.date()
                ):
                    continue
                files.append(
                    {
                        "date": day,
                        "site": r["site"],
                        "dep": r["dep"],
                        "line": r["line"],
                        "path": a["name"],
                        "size": a["size"],
                        "md5": a["md5Hash"],
                    }
                )
    put(dest / "metadata.csv", hashes)
    put(dest / "hours.csv", rows)
    previous = None
    for f in files:
        d = dt.date.fromisoformat(f["date"])
        if previous is None or (d - previous).days > 1:
            group = str(d)
        f["group"] = group
        previous = d
    train = set()
    units = {}
    for f in files:
        u = f["site"], f["dep"]
        units.setdefault(u, [])
        if f["group"] not in units[u]:
            units[u].append(f["group"])
    for groups in units.values():
        train.update(groups[::3])
    for f in files:
        f["split"] = "train" if f["group"] in train else "test"
    put(dest / "files.csv", files)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
