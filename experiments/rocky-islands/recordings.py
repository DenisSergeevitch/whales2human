#!/usr/bin/env python3
"""The list of the recordings that were read, with size and SHA-256, what was heard in each and how many of its whales count: python3 recordings.py recordings.csv hours.csv,second_hours.csv counted.csv SETS

Several lists are joined by commas. The column `list` says from which one a recording comes, 1 for the first."""
import collections, csv, json, pathlib, sys
import islands
import whale as w

KEEP = ("seconds", "rests", "clicks", "loudest", "full", "minutes", "whales", "followed")

if __name__ == "__main__":
    out, hours, counted, sets = sys.argv[1:5]; W = list(csv.DictReader(open(counted))); seen, counts, n = collections.Counter(r["recording"] for r in W), collections.Counter(r["recording"] for r in W if not r["no"]), collections.Counter()
    with open(out, "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n"); o.writerow(["list", "recording", "place", "hydrophone", "file", "bytes", "sha256", "seconds", "rests", "clicks", "loudest", "clicks_cut_off", "minutes_of_whales", "whales", "followed", "steep_enough", "counted", "error"])
        for no, r in [(k, r) for k, h in enumerate(hours.split(","), 1) for r in csv.DictReader(open(h))]:
            stem = f"p_{r['deployment']}_{w.stamp(r['file'])}"; p = pathlib.Path(sets) / (stem + ".json"); q = json.loads(p.read_text()) if p.exists() else dict(error="not read"); assert q.get("bytes", int(r["bytes"])) == int(r["bytes"]) and q.get("md5", r["md5"]) == r["md5"], stem
            u = islands.RECORDERS[r["deployment"]]; o.writerow([no, stem, u["place"], u["hydrophone"], r["file"], r["bytes"], q.get("sha256", "")] + [q.get(k, "") for k in KEEP] + [seen[stem], counts[stem], q.get("error", "")]); n["files"] += 1; n["read"] += "error" not in q; n["bytes"] += int(r["bytes"]); n["seconds"] += q.get("seconds", 0); n["followed"] += q.get("followed", 0); n["heard"] += q.get("followed", 0) > 0; n["steep"] += seen[stem]; n["counted"] += counts[stem]; n["with"] += counts[stem] > 0
    print(f"{n['read']} of {n['files']} files read, {n['bytes'] / 1e9:.0f} GB, {n['seconds'] / 3600:.0f} hours, every checksum as the archive gives it; {n['followed']} lines of clicks followed in {n['heard']} recordings, {n['steep']} of them steep enough for three minutes, {n['counted']} count, in {n['with']} recordings")
