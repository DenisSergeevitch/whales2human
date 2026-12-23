"""Locate report passages, not whale intentions. Input two original PDFs from SOURCES.md."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import unicodedata
import xml.etree.ElementTree as ET

import pymupdf

PINS = ("a78fdcf3db41642ca2b46b7f6b3ec13a3817ed228c1549c141c54f9c8be45e43",
        "0d6944a9f1f5093dc7ba14a4e140f5a0b8539822addc61cbe71063c95fc61b12")
# Bounds are points from the printed page's upper left. Walk columns in reading order.
# Deliberately skip intervening words: these are locators, not source quotations.
CASES = (
    (0, 15, ((32,480,291,548),(301,191,560,253)),
     "9h50 lana germine miaule ment miss repous ser lana 10h10"),
    (1, 9, ((32,326,285,401),), "11h00 megane andreas jouent miaulement"),
    (1, 10, ((307,348,565,475),), "9h40 eliot andreas miaule fermant bouche megane danse eliot"),
    (1, 32, ((32,330,286,502),), "issa myriam miaule issa miss laisse place myriam 11h13 lait"),
    (1, 35, ((32,423,285,538),), "9h12 issa miss myriam issa miss dos myriam"),
    (1, 39, ((32,281,284,367),(308,113,558,205)),
     "10h18 clics silence myriam tente germine bascule clics myriam germine longue clics myriam evidence lait"),
)


def normalize(word):
    return "".join(c for c in unicodedata.normalize("NFKD", word.lower()) if c.isalnum())


def poppler(path, page):
    xml = subprocess.check_output(
        ["pdftotext","-bbox-layout","-f",str(page),"-l",str(page),str(path),"-"])
    root = ET.fromstring(xml)
    return [(float(w.attrib["xMin"]),float(w.attrib["yMin"]),w.text or "")
            for w in root.iter() if w.tag.rsplit("}",1)[-1]=="word"]


def passage(words, boxes, anchors):
    out=[]
    for a,b,c,d in boxes:
        hits=[(x,y,normalize(w)) for x,y,w in words if a<=x<c and b<=y<d]
        out.extend(w for x,y,w in sorted(hits,key=lambda v:(round(v[1]),v[0])))
    it=iter(out)
    return all(any(hit==word for hit in it) for word in anchors.split())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report_2019",type=Path)
    parser.add_argument("report_2023",type=Path)
    a=parser.parse_args()
    paths=(a.report_2019.resolve(),a.report_2023.resolve())
    for path,pin in zip(paths,PINS):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=pin:
            raise ValueError(f"source edition mismatch: {path.name}")
    for source,page,boxes,anchors in CASES:
        path=paths[source]
        with pymupdf.open(path) as doc:
            words=[(w[0],w[1],w[4]) for w in doc[page-1].get_text("words")]
        if not (passage(words,boxes,anchors) and passage(poppler(path,page),boxes,anchors)):
            raise ValueError(f"independent page locators disagree: {source}, p.{page}")
        print(f"{2019 if source==0 else 2023} p.{page}: ordered passage located by both parsers")
    print("Source attribution, apparent movement and uncertainty require reading the passages.")


if __name__=="__main__":
    main()
