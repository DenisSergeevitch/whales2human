"""List license, version and files of Dryad deposits (metadata only).

Usage: python3 -I dryad_files.py OUTDIR DOI [DOI ...]
Saves raw JSON to OUTDIR/dryad-<suffix>-*.json and prints file names/sizes.
"""
import hashlib, json, os, sys, urllib.parse, urllib.request

UA = {"User-Agent": "open-data-screen/0.1 (metadata only)"}
BASE = "https://datadryad.org"


def get(path):
    req = urllib.request.Request(BASE + path, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(out, name, b):
    p = os.path.join(out, name)
    with open(p + ".part", "wb") as f:
        f.write(b)
    os.replace(p + ".part", p)
    return hashlib.sha256(b).hexdigest()


def main(out, dois):
    os.makedirs(out, exist_ok=True)
    for doi in dois:
        suf = doi.split("dryad.")[-1]
        b = get("/api/v2/datasets/" + urllib.parse.quote("doi:" + doi, safe=""))
        h1 = save(out, f"dryad-{suf}-meta.json", b)
        d = json.loads(b)
        print(f"== {doi}  {d.get('title')}")
        print(f"   license={d.get('license')} published={d.get('publicationDate')} size={d.get('storageSize')} meta_sha256={h1}")
        print(f"   related={[w.get('identifier') for w in d.get('relatedWorks', [])]}")
        print(f"   methods_start={(d.get('methods') or '')[:600]!r}")
        print(f"   usage_start={(d.get('usageNotes') or '')[:600]!r}")
        vhref = d["_links"]["stash:version"]["href"]
        fb = get(vhref + "/files")
        h2 = save(out, f"dryad-{suf}-files.json", fb)
        files = json.loads(fb).get("_embedded", {}).get("stash:files", [])
        print(f"   files={len(files)} files_sha256={h2}")
        for f in files:
            # Post hoc after review (2026-12-25): also print Dryad's digest,
            # the source of the expected SHA-256 values used by fetch_zenodo.py.
            print(f"     {f.get('path')}\t{f.get('size')}\t{f.get('mimeType')}\t{f.get('digestType')}:{f.get('digest')}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
