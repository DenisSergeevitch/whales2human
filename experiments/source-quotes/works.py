"""List every DOI and arXiv ID in the reader-facing pages and fetch its registry record."""
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from frame import blocks, work_ids

AGENT = {"User-Agent": "citation-check/1.0"}


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=40) as r:
                return r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError):
            time.sleep(3 * (attempt + 1))
    raise SystemExit(f"no answer from {url}")


def crossref(doi):
    raw = get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
    if raw is None:
        return None
    m = json.loads(raw)["message"]
    who = (m.get("author") or m.get("editor") or [{}])[0]
    return ["crossref", m["type"], who.get("family") or who.get("name", ""),
            m["issued"]["date-parts"][0][0] or "", (m.get("title") or [""])[0],
            (m.get("container-title") or [""])[0]]


def datacite(doi):
    raw = get("https://api.datacite.org/dois/" + urllib.parse.quote(doi, safe="/"))
    if raw is None:
        return None
    a = json.loads(raw)["data"]["attributes"]
    who = (a.get("creators") or [{}])[0]
    kind = a["types"].get("resourceTypeGeneral") or a["types"].get("resourceType") or ""
    return ["datacite", kind, who.get("familyName") or who.get("name", ""),
            a.get("publicationYear") or "", a["titles"][0]["title"], str(a.get("publisher") or "")]


def record(work):
    if work.startswith("arxiv:"):
        return datacite("10.48550/arxiv." + work[6:])
    return crossref(work) or datacite(work)


if __name__ == "__main__":
    works = sorted({w for _, _, text in blocks() for w in work_ids(text)})
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["work", "registry", "type", "first_author", "year", "title", "venue"])
    for w in works:
        row = record(w) or ["not found", "", "", "", "", ""]
        out.writerow([w] + [" ".join(str(x).split()) for x in row])
        time.sleep(0.15)
