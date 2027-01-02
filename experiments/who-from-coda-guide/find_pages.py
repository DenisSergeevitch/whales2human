"""List the pages that may ask who or where from a coda. Read-only, standard library, no network.

    python3 -I experiments/who-from-coda-guide/find_pages.py

A page of theories/current, theories/failed, discoveries or experiments is listed if one of these holds:
  near    its first 1,500 characters name a coda, a call or a repertoire, and a word for whale, unit,
          clan or sea stands within 60 characters of a word of telling (tell, name, assign, accent, ...)
  kin     its first 1,500 characters name a coda, a call or a repertoire, and a clan, a dialect or a
          social unit two times or more
  often   its first 6,000 characters name a coda, a call or a repertoire and hold four or more phrases
          such as "which unit", "recognise the clan" or "caller identity"
  sorted  experiments/failure-map-codes.csv sorted it under the question "identity"
  cites   it links the published study of coda cues to the whale, the unit and the clan (S24G in SOURCES.md)
Left out: indexes, guides, and in experiments/ the plans, prompts, reviews and experiments/README.md.
Prints: rules, page, title.
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODA = re.compile(r"\b(?:codas?|rubato|calls?|repertoires?)\b", re.I)
KIN = re.compile(r"\b(?:clans?|dialects?|social units?|social-unit|units? [A-Z]\b)", re.I)
LEVEL = (r"(?:clans?|units?|famil(?:y|ies)|repertoires?|whales?|callers?|individuals?|identit(?:y|ies)"
         r"|seas?|oceans?|basins?|regions?|regional|islands?|archives?)")
TELL = (r"(?:tells?|told|telling|recogni[sz]\w*|identif\w*|classif\w*|distinguish\w*|assign\w*|names?|named"
        r"|naming|signature|marker|fingerprint\w*|accuracy|belongs?|accents?|dialects?)")
NEAR = re.compile(rf"\b{LEVEL}\b[^.|]{{0,60}}\b{TELL}\b|\b{TELL}\b[^.|]{{0,60}}\b{LEVEL}\b", re.I)
CITES = re.compile(r"s24g-identity-cues|10\.1098/rsos\.150372", re.I)
ASIDE = re.compile(r"plan|prompt|review", re.I)  # experiments/ only
WHO = r"(?:whales?|callers?|individuals?|units?|clans?|famil(?:y|ies)|seas?|oceans?|regions?|basins?|dialects?|areas?|islands?)"
OFTEN = [re.compile(p, re.I) for p in (
    rf"\b(?:which|whose|what|right|correct|wrong|same|unseen|unknown|unfamiliar|new|held[- ]out) (?:social )?{WHO}\b",
    rf"\b(?:identif|recogni[sz]|classif|distinguish|tell|assign|predict|guess|separat|recover|name)\w*(?: \w+){{0,4}} (?:social )?{WHO}\b",
    rf"\b{WHO}(?: \w+)? (?:identity|labels?|signatures?|classifier|recognition|assignment|membership)\b")]


def listed():
    with open(ROOT / "experiments/failure-map-codes.csv", newline="") as f:
        identity = {row["page"] for row in csv.DictReader(f) if row["question"] == "identity"}
    for folder in ("theories/current", "theories/failed", "discoveries", "experiments"):
        inside = folder == "experiments"
        for page in sorted((ROOT / folder).glob("**/*.md" if inside else "*.md")):
            if page.name.endswith(("-summary.md", "-guide.md")):
                continue
            if page.name == "README.md" and (not inside or page.parent == ROOT / folder):
                continue
            if inside and ASIDE.search(page.name):
                continue
            text = page.read_text(encoding="utf-8", errors="replace")
            flat = re.sub(r"\s+", " ", text[:9000])
            opening, more = flat[:1500], flat[:6000]
            why = []
            if CODA.search(opening) and NEAR.search(opening):
                why.append("near")
            if CODA.search(opening) and len(KIN.findall(opening)) >= 2:
                why.append("kin")
            if CODA.search(more) and sum(len(p.findall(more)) for p in OFTEN) >= 4:
                why.append("often")
            if folder == "theories/failed" and page.name in identity:
                why.append("sorted")
            if CITES.search(text):
                why.append("cites")
            if why:
                yield "+".join(why), page.relative_to(ROOT).as_posix(), text.lstrip().split("\n")[0].lstrip("# ")


if __name__ == "__main__":
    for row in listed():
        print("\t".join(row))
