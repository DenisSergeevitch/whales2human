"""Flag cited identifiers that do not exist or whose registry author or year is not near any link."""
import csv
import difflib
import pathlib
import re
import sys
import unicodedata

from frame import blocks, work_ids


def plain(s):
    s = s.translate(str.maketrans("øØıłđæÆ", "oOildaA"))
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


with open(pathlib.Path(__file__).with_name("works.csv")) as f:
    works = {r["work"]: r for r in csv.DictReader(f)}

near = {}
for page, line, text in blocks():
    for w in work_ids(text):
        near.setdefault(w, []).append((page, line, plain(text)))

flags = 0
for w, r in works.items():
    if r["registry"] == "not found":
        why = "does not exist"
    else:
        name = plain(r["first_author"]).split(",")[0].split()
        title = " ".join(plain(r["title"]).split()[:4])
        named = [b for b in near[w] if (name and name[-1] in b[2]) or title in b[2]]
        years = {int(y) for b in named for y in re.findall(r"\b(?:19|20)\d\d\b", b[2])}
        if not named:
            why = "no block names its first author or title"
        elif years and r["year"] and not any(abs(y - int(r["year"])) <= 1 for y in years):
            why = f"registry year {r['year']}, blocks say {sorted(years)}"
        else:
            continue
    flags += 1
    print(f"{w} | {r['first_author']} {r['year']} {r['title'][:70]} | {why} | " +
          ", ".join(f"{p}:{n}" for p, n, _ in near[w][:3]))
print(f"{len(works)} identifiers, {flags} flagged")

for page, line, text in blocks() if "--labels" in sys.argv else ():
    for label, url in re.findall(r"\[([^\]]{25,})\]\((\S+?)\)+", text):
        for w in work_ids(url + ")"):
            title = plain(re.sub(r"<[^>]+>", "", works[w]["title"]))
            if title and difflib.SequenceMatcher(None, plain(label), title).ratio() < 0.6:
                print(f"label | {page}:{line} | {label[:110]} | {w} | {works[w]['title'][:110]}")
