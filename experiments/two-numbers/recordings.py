#!/usr/bin/env python3
"""The list of the recordings that were read, with size and SHA-256, what was heard in each, how many of its whales count, and whether T-2975 had opened it before: python3 recordings.py recordings.csv hours.csv whales.csv SETS"""
import collections, csv, json, pathlib, sys
import gulf, whale as w
from rules import load

if __name__ == "__main__":
    out, hours, whales, sets = sys.argv[1:5]; seen = collections.Counter(r["recording"] for r in csv.DictReader(open(whales))); counts = collections.Counter(r["recording"] for r in load(whales)); K = ("seconds", "clicks", "loudest", "full", "minutes", "whales", "followed"); had = {(r["deployment"], r["start"]) for r in csv.DictReader(open(gulf.HERE.parent / "distil-echoes" / "hours.csv"))}
    with open(out, "w", newline="") as f:
        o = csv.writer(f); o.writerow(["recording", "place", "deployment", "file", "bytes", "sha256", "seconds", "clicks", "loudest", "clicks_cut_off", "minutes_of_whales", "whales", "followed", "steep_enough", "counted", "opened_by_T-2975", "error"]); n = collections.Counter()
        for r in csv.DictReader(open(hours)):
            stem = f"g_{r['deployment']}_{w.stamp(r['file'])}"; p = pathlib.Path(sets) / (stem + ".json"); q = json.loads(p.read_text()) if p.exists() else dict(error="not read"); assert q.get("bytes", int(r["bytes"])) == int(r["bytes"]) and q.get("md5", r["md5"]) == r["md5"], stem
            o.writerow([stem, gulf.RECORDERS[r["deployment"]]["place"], r["deployment"], r["file"], r["bytes"], q.get("sha256", "")] + [q.get(k, "") for k in K] + [seen[stem], counts[stem], int((r["deployment"], w.stamp(r["file"])) in had), q.get("error", "")]); n["files"] += 1; n["had"] += (r["deployment"], w.stamp(r["file"])) in had; n["read"] += "error" not in q; n["bytes"] += int(r["bytes"]); n["followed"] += q.get("followed", 0); n["steep"] += seen[stem]; n["counted"] += counts[stem]; n["with"] += counts[stem] > 0
    print(f"{n['read']} of {n['files']} files read, {n['bytes'] / 1e9:.0f} GB, every checksum as the archive gives it; {n['followed']} whales followed, {n['steep']} of them steep enough for three minutes, {n['counted']} count, in {n['with']} recordings; {n['had']} of the files had been opened by T-2975")
