"""Reads the archive of Ocean Networks Canada through its interface for programs. The free personal key is read from ONC_TOKEN and never printed.

    python3 archive.py about                 where the box arrays stood, with which devices, from when to when, and with which heading
    python3 archive.py files PLACE DAY       what was kept for the four hydrophones of a place on one day (UTC)"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://data.oceannetworks.ca/api/"
PLACES = dict(BACNH=641, CQSH=1314, CBCH=2657, KEMFH=2195)                   # Barkley node, Clayoquot Slope, Cascadia Basin, Endeavour. Depth, m


def get(service, tries=4, **q):
    """Bytes of one answer. No message holds the address, because the key is part of it."""
    q = {k: v for k, v in q.items() if v is not None}
    url = API + service + "?" + urllib.parse.urlencode(dict(q, token=os.environ["ONC_TOKEN"]))
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Python"}), timeout=180) as f:
                return f.read().replace(os.environ["ONC_TOKEN"].encode(), b"***")          # some answers repeat the address
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404) or k == tries - 1:
                raise RuntimeError(f"{service} {q}: {e.code} {e.read()[:300].decode(errors='replace').replace(os.environ['ONC_TOKEN'], '***')}") from None
        except OSError as e:
            if k == tries - 1:
                raise RuntimeError(f"{service} {q}: {type(e).__name__}") from None
        time.sleep(2 ** k)


def ask(service, **q):
    return json.loads(get(service, **q))


def files(place, start, end, device="HYDROPHONE", ext=None):
    """[name, bytes] of everything kept for a place between two times like 2022-05-01T00:00:00.000Z"""
    out, q = [], dict(locationCode=place, deviceCategoryCode=device, dateFrom=start, dateTo=end, fileExtension=ext, returnOptions="all", rowLimit=100000)
    while True:
        r = ask("archivefile/location", **q)
        out += r["files"]
        if not r.get("next"):
            return out
        q = {k: v[0] if isinstance(v, list) else v for k, v in r["next"]["parameters"].items() if k != "token"}


def main():
    if sys.argv[1] == "about":
        for p in PLACES:
            for h in ("", ".H1", ".H2", ".H3", ".H4"):
                try:
                    for d in ask("deployments", locationCode=p + h):
                        print(p + h, {k: v for k, v in d.items() if k not in ("citation", "locationCode")})
                except RuntimeError as e:
                    print(p + h, e)
    else:
        for h in (".H1", ".H2", ".H3", ".H4"):
            r = files(sys.argv[2] + h, sys.argv[3] + "T00:00:00.000Z", sys.argv[3] + "T23:59:59.999Z")
            print(sys.argv[2] + h, len(r), r[:3])


if __name__ == "__main__":
    main()
