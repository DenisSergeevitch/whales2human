"""Recount public catalogue projections. No coordinates, raw audio or IDs printed."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
OBIS = {
    "904": ("d7", "3fd5ba07-8a11-44af-abfa-475c6f4990e9"),
    "910": ("d17", "90a3a911-2ac5-46f8-87a4-eaa6ae571421"),
    "912": ("d15", "b24e217a-6774-4aee-9118-b19b362f7ec5"),
    "1116": ("d120", "6c7069ec-4541-4b66-8211-528b60a7dd3d"),
    "1078": ("d215", "ef41a91a-b2fa-4319-81dc-6c0285583761"),
    "NEFSC": ("d22", "34516d38-6369-4157-86f1-ed3da316cf73"),
    "Webber": ("d45", "257e07eb-3ac1-4dcf-a47b-afe285020064"),
    "GoMex": ("d110", "3232d039-4ee1-4bc1-a490-9abd0c319b89"),
}
URLS = {
    name: ("https://api.obis.org/v3/occurrence?datasetid=" + uuid
           + "&scientificname=Physeter%20macrocephalus&fields=eventDate,eventTime,"
           "basisOfRecord,occurrenceRemarks,identificationRemarks,individualCount,"
           "license,organismID,eventID,behavior,recordedBy,catalogNumber&size=3000")
    for name, uuid in OBIS.values()
}
URLS.update({
    "r2r": "https://service.rvdata.us/api/file_manifest/?cruise_id=EN523",
    "j04.pdf": "https://www.jstage.jst.go.jp/article/seisankenkyu/56/6/56_6_471/_pdf",
    "jasj.pdf": "https://www.jstage.jst.go.jp/article/jasj/67/11/67_KJ00007629157/_pdf",
    "tran.pdf": "https://ece.northeastern.edu/fac-ece/purnima/Publications/Tran2014_JASA_Sperm_Whales.pdf",
})


def read(name, folder):
    if folder:
        return (folder / name).read_bytes()
    return subprocess.check_output([
        "curl", "-q", "--proto", "=https", "-fsSL", "--max-time", "50",
        "--max-filesize", "4500000", URLS[name]
    ])


def digest(items):
    return hashlib.sha256("\n".join(sorted(items)).encode()).hexdigest()


def summarize(rows):
    stamps = {r["eventDate"] for r in rows}
    return {
        "rows": len(rows),
        "dates": len({t[:10] for t in stamps}),
        "bounds": [min(stamps)[:10], max(stamps)[:10]],
        "distinct_stamps": len(stamps),
        "catalog_numbers": len({r["catalogNumber"] for r in rows}),
        "organism_labels": len({r["organismID"] for r in rows if r.get("organismID")}),
        "z_times": sum(r["eventTime"].endswith("Z") for r in rows),
        "basis": sorted({r["basisOfRecord"] for r in rows}),
        "terms": sorted({r["license"] for r in rows}),
        "projection_sha256": digest(json.dumps(r, sort_keys=True) for r in rows),
    }


def match(a, b):
    x, y = ({r["eventDate"] for r in rows} for rows in (a, b))
    # Count pairs separately because a stamp can occur on multiple rows.
    left, right = (Counter(r["eventDate"] for r in rows) for rows in (a, b))
    return {"equal_row_pairs": sum(left[k] * right[k] for k in x & y),
            "shared_dates": len({s[:10] for s in x} & {s[:10] for s in y}),
            "equal_stamps": len(x & y), "dates_with_equal_stamps": sorted({s[:10] for s in x & y})}


def audit(folder, papers):
    obs = {}
    for key, (name, _) in OBIS.items():
        doc = json.loads(read(name, folder))
        if not 0 < len(doc["results"]) == doc["total"] < 3000:
            raise ValueError(f"{key} empty or incomplete. Check paging and release.")
        obs[key] = doc["results"]
    out = {"obis": {k: summarize(v) for k, v in obs.items()}}
    for a, b in [("904", "910"), ("912", "910"), ("1116", "1078")]:
        out[a + "/" + b] = match(obs[a], obs[b])
    for date in ("2002-09-11", "2003-06-14", "2003-07-16", "2003-07-25",
                 "2004-06-16", "2004-06-17"):
        rows = {k: [r for r in obs[k] if r["eventDate"][:10] == date]
                for k in ("904", "910", "912")}
        out[date] = {k: len(v) for k, v in rows.items()}
        out[date]["photo_labels"] = len({r["organismID"] for r in rows["910"] if r.get("organismID")})
        out[date]["equal_stamps"] = match(rows["904"], rows["910"])["equal_stamps"]
    # Difference between two fields on the SAME record, never a clock correction.
    offsets = Counter()
    for r in obs["1116"]:
        t = datetime.fromisoformat(r["eventDate"])
        z = datetime.strptime(r["eventTime"], "%H:%MZ")
        offsets[str(((t.hour - z.hour) * 60 + t.minute - z.minute) % 1440)] += 1
    out["1116_field_delta_minutes_mod_day"] = dict(offsets)
    manifest = json.loads(read("r2r", folder))
    paths = [r["path"] for r in manifest["data"]]
    if manifest["status"] != 200 or any(r["cruise_id"] != "EN523" for r in manifest["data"]):
        raise ValueError("Check cruise and manifest version")
    audio = re.compile(r"hydrophone|acoustic|poawrs|oawrs|\.(wav|flac|aiff?|x3)$", re.I)
    out["EN523"] = {"paths": len(paths), "sorted_paths_sha256": digest(paths),
                    "named_audio": sum(bool(audio.search(p)) for p in paths),
                    "echo_directory": sorted(p for p in paths if "/echo/" in p.lower())}
    pacific = HERE.parent / "galapagos-ocean/extensions/pacific/coverage.csv"
    with pacific.open(encoding="utf-8") as f:
        out["JPN_Og"] = sorted({int(r["year"]) for r in csv.DictReader(f) if r["region"] == "JPN_Og"})
    if papers:
        out["paper_sha256"] = {k: hashlib.sha256(read(k, folder)).hexdigest()
                               for k in URLS if k.endswith(".pdf")}
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", type=Path, help="directory containing local inputs by short name")
    parser.add_argument("--papers", action="store_true", help="also check three publication PDFs")
    parser.add_argument("--urls", action="store_true", help="list input names and URLs then exit")
    args = parser.parse_args()
    if args.urls:
        print(json.dumps(URLS, indent=2))
    else:
        results = audit(args.offline, args.papers)
        print(json.dumps(results, indent=2, sort_keys=True))
        target = HERE / "counts.json"
        if target.exists() and target.stat().st_size:
            expected = json.loads(target.read_text(encoding="utf-8"))
            if not args.papers:
                del expected["paper_sha256"]
            if results != expected:
                raise SystemExit("Input or counts changed. Compare with counts.json before reuse.")
