"""Recount a local snapshot. Public catalogues change, even between pages."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys


def parse(name, data):
    if name.startswith("dc"):
        for item in data["data"]:
            r = item["attributes"]
            yield r["doi"], r["titles"][0]["title"], " ".join(
                str(x.get("description")) for x in r.get("descriptions", []))
    if name.startswith("zen"):
        for r in data["hits"]["hits"]:
            yield r["doi"], r["title"], r["metadata"].get("description", "")
    if name.startswith("dry"):
        for r in data["_embedded"]["stash:datasets"]:
            yield r["identifier"], r["title"], " ".join(
                str(r.get(k)) for k in ("abstract", "methods", "usageNotes"))
    if name.startswith("oa"):
        for r in data["results"]:
            yield r["doi"] or r["id"], r["title"], " ".join(r.get("abstract_inverted_index") or {})


def main(root):
    records, changed = {}, []
    n = blank = 0
    with Path(__file__).with_suffix(".tsv").open(encoding="utf-8") as f:
        for page in csv.DictReader(f, delimiter="\t"):
            raw = (root/page["name"]).read_bytes()
            rows = list(parse(page["name"], json.loads(raw.decode("utf-8-sig"))))
            if hashlib.sha256(raw).hexdigest() != page["sha256"] or len(rows) != int(page["rows"]):
                changed.append(page["name"])
            for doi, title, body in rows:
                n += 1
                key = re.sub(r"^https?://(?:dx\.)?doi.org/|^doi:", "", doi, flags=re.I).lower()
                if not key or not title:
                    blank += 1
                    continue
                text = " ".join(re.sub("<[^>]+>", " ", title+" "+(body or "")).split())
                if len(text) > len(records.get(key, "")):
                    records[key] = text
    print("changed pages", changed)
    print("rows blank identifiers", n, blank, len(records))
    target = r"sperm.whale|physeter|cachalot|potwal|spermwhale"
    device = (r"animal.borne|tagg|dtag|tag\.|tags\b|track|acceleromet|accelerat|pose|movement|"
              r"IMU\b|gyroscop|tow(ed|ing)|orientation|depth|hydrophone array|trajectory|"
              r"azimuth|whale.borne|sensor|biologg|motion|simultaneous|video|visual")
    sound = r"audio|sound|acoust|DTAG|echolocat|hydrophone|biosonar|click|sonar|waveform|vocal|coda\b|phonat"
    for word in ("recor.ding", "recording"):
        print(word, sum(all(re.search(pat, text, re.I) for pat in (target, device, sound+"|"+word))
                        for text in records.values()))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
