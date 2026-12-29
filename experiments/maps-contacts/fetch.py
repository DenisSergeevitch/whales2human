import urllib.request, json, hashlib, sys
from pathlib import Path
KEYS = {"wv": "d6e89771-825a-41ab-801e-3170c6d33f91", "sv":"dbc1e610-6cbc-493c-9aa9-e703acdda569",
        "wa":"3f737eb2-4d36-4614-9dc9-6b0ef3483cec", "sa":"a17d512d-da2b-4649-a2fa-f083627a84cc"}
def download(root):
    root.mkdir(exist_ok=True,parents=True)
    for key, uuid in KEYS.items():
        url = "https://api.gbif.org/v1/occurrence/search?dataset_key="+uuid+"&limit=300"
        with urllib.request.urlopen(url,timeout=90) as resp:
            page = json.load(resp)
        assert len(page["results"]) == page["count"] and page["endOfRecords"]
        data = sorted([[str(r.get(k,"")) for k in ("key","species","eventDate","eventTime",
                                                  "decimalLatitude","decimalLongitude","occurrenceStatus")]
                       for r in page["results"]])
        output = json.dumps(data,separators=(",",":")).encode("utf8")
        (root/(key+".json")).write_bytes(output)
        print(key,len(data),hashlib.sha256(output).hexdigest(),flush=True)
if __name__ == "__main__":
    home = Path(sys.argv[1])
    download(home)
    for file, url in (
        ("hours.zip", "https://ndownloader.figshare.com/files/30718901"),
        ("cohen.xml", "https://journals.plos.org/plosone/article/file?type=manuscript&id=10.1371/journal.pone.0264988"),
        ("SpermWhale_5minBin.csv", "https://zenodo.org/records/10017459/files/SpermWhale_5minBin.csv?download=1"),
    ):
        if not (home/file).exists():
            with urllib.request.urlopen(url, timeout=180) as r:
                (home/file).write_bytes(r.read())
