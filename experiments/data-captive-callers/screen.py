"""Fixed archive queries of plan.md (data-captive-callers).

Usage: python3 -I screen.py OUTDIR
Writes each raw API response to OUTDIR/raw/, prints query, hit count and
SHA-256, and writes OUTDIR/flagged.tsv: every hit whose title+description
mentions a managed-care word AND a toothed-whale word AND a sound word.
Metadata only; no data files are downloaded.
"""
import hashlib, html, json, os, re, sys, time, urllib.parse, urllib.request

QUERIES = ["dolphin whistle tag", "captive dolphin vocalization",
           "bottlenose dolphin hydrophone array", "beluga aquarium vocalization",
           "killer whale captive calls", "harbour porpoise captive acoustic",
           "dolphin video vocalization"]
CARE = r"aquarium|zoo\b|dolphinarium|captiv|managed|lagoon|sea pen|facilit|pool|enclosure|navy marine mammal|marineland|oceanarium|human care"
TOOTHED = r"dolphin|tursiops|beluga|delphinapterus|orca|killer whale|orcinus|porpoise|phocoena|odontocet|toothed|pilot whale|globicephala|sperm whale|physeter|false killer|pseudorca|narwhal|lagenorhynchus|sotalia|inia|cephalorhynchus|neophocaena"
SOUND = r"whistle|vocal|call|acoustic|sound|click|burst|pulse|hydrophone|audio|echoloc"
UA = {"User-Agent": "open-data-screen/0.1 (metadata only)"}


def get(url, data=None):
    hdr = dict(UA)
    if data is not None:
        hdr["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    req = urllib.request.Request(url, data=data, headers=hdr)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def zenodo(q):
    # Dated note 2026-12-25, before scoring any deposit: Zenodo refuses
    # size=100 for anonymous calls (HTTP 400); 25 is its maximum page.
    u = "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": q, "type": "dataset", "size": 25})
    b = get(u); d = json.loads(b)
    hits = [(h.get("doi") or h["links"].get("self_html", ""), h["metadata"].get("title", ""),
             h["metadata"].get("description", "") or "") for h in d["hits"]["hits"]]
    return b, d["hits"]["total"], hits


def dryad(q):
    u = "https://datadryad.org/api/v2/search?" + urllib.parse.urlencode({"q": q, "per_page": 100})
    b = get(u); d = json.loads(b)
    hits = [(h.get("identifier", ""), h.get("title", ""), h.get("abstract", "") or "")
            for h in d.get("_embedded", {}).get("stash:datasets", [])]
    return b, d.get("total"), hits


def figshare(q):
    b = get("https://api.figshare.com/v2/articles/search",
            {"search_for": q, "item_type": 3, "page_size": 100})
    d = json.loads(b)
    hits = [(h.get("doi", ""), h.get("title", ""), "") for h in d]
    return b, len(d), hits


def datacite(q):
    u = "https://api.datacite.org/dois?" + urllib.parse.urlencode(
        {"query": q, "resource-type-id": "dataset", "page[size]": 100})
    b = get(u); d = json.loads(b)
    hits = []
    for h in d["data"]:
        a = h["attributes"]
        t = (a.get("titles") or [{}])[0].get("title", "")
        desc = " ".join(x.get("description", "") or "" for x in (a.get("descriptions") or []))
        hits.append((a.get("doi", ""), t, desc))
    return b, d["meta"].get("total"), hits


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def main(out):
    os.makedirs(os.path.join(out, "raw"), exist_ok=True)
    flagged = {}
    for name, fn in [("zenodo", zenodo), ("dryad", dryad), ("figshare", figshare), ("datacite", datacite)]:
        for i, q in enumerate(QUERIES):
            try:
                b, total, hits = fn(q)
            except Exception as e:  # recorded, not hidden
                print(f"{name}\t{q}\tERROR {e}")
                continue
            p = os.path.join(out, "raw", f"{name}-{i}.json")
            with open(p + ".part", "wb") as f:
                f.write(b)
            os.replace(p + ".part", p)
            n = 0
            for doi, t, desc in hits:
                text = clean(t + " " + desc).lower()
                if re.search(CARE, text) and re.search(TOOTHED, text) and re.search(SOUND, text):
                    n += 1
                    key = (doi or t).lower()
                    flagged.setdefault(key, [doi, clean(t), clean(desc)[:400], set()])[3].add(f"{name}:{i}")
            print(f"{name}\t{q}\ttotal={total}\treturned={len(hits)}\tflagged={n}\tsha256={hashlib.sha256(b).hexdigest()}")
            time.sleep(1)
    with open(os.path.join(out, "flagged.tsv"), "w") as f:
        f.write("doi\ttitle\tqueries\tdescription_start\n")
        for doi, t, desc, qs in sorted(flagged.values(), key=lambda r: r[1].lower()):
            f.write(f"{doi}\t{t}\t{','.join(sorted(qs))}\t{desc}\n")
    print("unique flagged:", len(flagged))


if __name__ == "__main__":
    main(sys.argv[1])
