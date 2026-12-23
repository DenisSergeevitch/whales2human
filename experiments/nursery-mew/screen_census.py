"""Count observer terms across pinned publications, not across actual calls."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import unicodedata

import fitz

HERE = Path(__file__).resolve().parent
TERM = re.compile(r"\b(?:miau\w*|miaou\w*|mjaou\w*|meow\w*|mew\w*)\b")


def terms(text):
    text = re.sub(r"([\w])[-\u00ad‐‑][ \t]*\r?\n[ \t]*(\w)", r"\1\2", text)
    text = unicodedata.normalize("NFKD", text.replace("\xad", "").lower())
    plain = "".join(c for c in text if not unicodedata.combining(c))
    return len(TERM.findall(plain))


def main(folder):
    with (HERE / "report-manifest.tsv").open(encoding="utf-8") as fh:
        inputs = list(csv.DictReader(fh, delimiter="\t"))
    if len(inputs) != 36 or len({item["id"] for item in inputs}) != 36:
        raise ValueError("expected 36 distinct report IDs")
    counts = Counter()
    for item in inputs:
        ident = item["id"]
        path = folder / f"source-{ident}.pdf"
        contents = path.read_bytes()
        if sha256(contents).hexdigest() != item["sha256"]:
            raise ValueError(f"wrong PDF for report {ident}")
        rendered = subprocess.check_output(["pdftotext", "-raw", str(path), "-"], text=True)
        pages = rendered.split("\f")
        if pages[-1].strip() == "":
            pages.pop()
        with fitz.open(stream=contents, filetype="pdf") as doc:
            a = [terms(p.get_text()) for p in doc]
            b = [terms(p) for p in pages]
        if a != b:
            raise ValueError(f"text-extraction counts differ in report {ident}")
        if sum(a):
            counts[ident] = sum(a)
    print("PDFs checked:", len(inputs))
    print("Word matches by report:", dict(sorted(counts.items())))
    print("Raw matches:", sum(counts.values()))
    print("Matches excluding repeat edition 01:", sum(counts.values()) - counts["01"])
    if counts != Counter({"00": 4, "01": 10, "05": 10, "21": 1}):
        raise ValueError("unexpected pinned archive result")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    main(parser.parse_args().folder)
