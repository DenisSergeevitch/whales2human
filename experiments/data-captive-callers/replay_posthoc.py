"""Post hoc, 26 December 2026: replay screen.py on the saved API responses.

Usage: python3 -I replay_posthoc.py DIR > screen.txt
DIR/raw holds the 28 responses of 25 December 2026. No network is used:
screen.py is loaded unchanged and only its download function is replaced by
one that returns the saved bytes. Stops if a response is missing.
"""
import csv, importlib.util, os, sys, tempfile, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("screen", os.path.join(HERE, "screen.py"))
screen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(screen)

HOSTS = {"zenodo.org": ("zenodo", "q"), "datadryad.org": ("dryad", "q"),
         "api.figshare.com": ("figshare", None), "api.datacite.org": ("datacite", "query")}


def main(d):
    used = []

    def saved(url, data=None):
        u = urllib.parse.urlsplit(url)
        name, key = HOSTS[u.netloc]
        q = data["search_for"] if key is None else urllib.parse.parse_qs(u.query)[key][0]
        p = os.path.join(d, "raw", f"{name}-{screen.QUERIES.index(q)}.json")
        with open(p, "rb") as f:
            b = f.read()
        used.append(p)
        return b

    screen.get = saved
    screen.time.sleep = lambda s: None
    print("Printed by replay_posthoc.py, 26 December 2026: screen.py run on the 28 saved")
    print("responses of 25 December 2026. Correction: the first version of this file gave")
    print("total=0 returned=0 flagged=0 for 'datacite / harbour porpoise captive acoustic'.")
    print("The program had printed total=1 returned=1 flagged=1. See README.md, Corrections.")
    print()
    with tempfile.TemporaryDirectory() as t:
        screen.main(t)
        with open(os.path.join(t, "flagged.tsv"), newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    if len(used) != 4 * len(screen.QUERIES):
        sys.exit(f"only {len(used)} saved responses were read")
    print()
    print("Flagged rows (doi, queries as archive:number from 0, title):")
    for r in rows:
        print(r["doi"], r["queries"], r["title"], sep="\t")


if __name__ == "__main__":
    main(sys.argv[1])
