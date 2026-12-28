"""Check that the scripted-download host for S06 v2 serves the pinned files.

data.mendeley.com answers scripted file downloads with a browser check.
Elsevier's Digital Commons Data host serves the same deposit (msvscjgtfp,
version 2) without one. This script:

1. reads that host's catalogue for version 2 and compares every file's
   `sha256_hash` with each SHA-256 pinned for the same file name in this
   repository's text files;
2. optionally downloads named files from the host, hashes the bytes and
   writes a file to --out (a folder outside the repository) only when its
   SHA-256 equals both the catalogue hash and the pin here.

Exits with an error if any pin differs from the catalogue or any download
differs. Use a full checkout for a repository-wide result. A partial scan
can miss conflicting pins even when all catalogue names appear.
Standard library only.

    python3 experiments/s06_host_check.py
    python3 experiments/s06_host_check.py --out ../s06 --download sw15_061cprh10.mat sw16_115aprh10.mat
"""

import argparse
import json
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
HOST = "https://elsevier.digitalcommonsdata.com"
CATALOG = HOST + "/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2"
FILE = HOST + "/public-files/datasets/msvscjgtfp/files/{}/file_downloaded"
HEX = re.compile(r"\b[0-9a-f]{64}\b")
SOURCE_LINK = re.compile(r"\[S[A-Z0-9]+\]\((?:(?:\.\./)*SOURCES\.md)?#s[a-z0-9-]+\)")
# Capture the basename even for paths outside the catalogue. Their hashes
# must not fall through to the nearest sensor on the same line.
FILE_LABEL = re.compile(
    r"""([\w.-]+\.[\w-]+)['"`]?(?:\s*[:=]\s*|[, (]+SHA-?256(?: is)?[: ]+)['"`]?$""",
    re.I,
)
MANIFEST_LABEL = re.compile(
    r"(?:\b(?:digest|hash|SHA-?256) of (?:the )?manifest|"
    r"(?:\bmanifest|\.sha256[`)\]]*),? (?:whose )?(?:digest|hash|SHA-?256))"
    r"(?: is)?[: ]+`?$", re.I,
)
LIST_SEPARATOR = re.compile(r"`?\s*(?:,\s*(?:and\s+)?|and\s+)`?")


def item_lists(line, items):
    """Group consecutive names or digests connected by commas or 'and'."""
    group = []
    for item in items:
        if group and not LIST_SEPARATOR.fullmatch(line[group[-1].end():item.start()]):
            if len(group) > 1:
                yield group
            group = []
        group.append(item)
    if len(group) > 1:
        yield group


def associations(line, name_re):
    """Use explicit labels first. Keep separate mentions, even for repeated keys."""
    hashes = list(HEX.finditer(line))
    if not hashes:
        return
    hits = list(name_re.finditer(line))
    if not hits:
        return
    # "A and B, SHA-256 H1 and H2" pairs by position. Never zip away
    # an extra digest, which could represent a conflicting pin.
    ordered = {}
    for names in item_lists(line, hits):
        for digests in item_lists(line, hashes):
            label = line[names[-1].end():digests[0].start()]
            if len(names) == len(digests) and re.fullmatch(r"`?[, ]+SHA-?256[: ]+`?", label, re.I):
                ordered.update(zip(digests, names, strict=True))
    for h in hashes:
        if h in ordered:
            yield ordered[h].group(), h.group()
            continue
        pos = h.start()
        prefix = line[max(0, pos - 200):pos]
        if MANIFEST_LABEL.search(prefix):
            continue
        label = FILE_LABEL.search(prefix)
        if label:
            yield label[1], h.group()
            continue

        def distance(hit):
            return min(abs(pos - hit.start()), abs(pos - hit.end()))

        near = min(hits, key=distance)
        if distance(near) <= 200:
            yield near.group(), h.group()


def get(url):
    with urlopen(Request(url, headers={"User-Agent": "s06-host-check"}), timeout=300) as r:
        return r.status, r.read()


def pins(names):
    """Map file name -> set of SHA-256 values pinned for it in tracked text files.

    A Markdown source citation starts a new search region. For unlabelled
    hashes use the nearest catalogue name within 200 characters on that line.
    """
    found = {n: set() for n in names}
    name_re = re.compile("|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)))
    files = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, encoding="utf8", check=True
    ).stdout.split("\0")
    skipped = 0
    for f in files:
        p = ROOT / f
        if p.suffix not in {".md", ".sha256", ".py", ".txt", ".csv", ".tsv", ".json"}:
            continue
        try:
            text = p.read_text(encoding="utf8", errors="ignore")
        except OSError:
            skipped += 1
            continue
        if p.suffix == ".md":
            # A single ledger row can cite several datasets with separate hashes.
            text = SOURCE_LINK.sub("\n", text)
        for line in text.splitlines():
            for name, digest in associations(line, name_re):
                if name in found:
                    found[name].add(digest)
    if skipped:
        print(f"Partial scan: could not read {skipped} tracked text files.", file=sys.stderr)
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", nargs="*", default=[], metavar="NAME")
    ap.add_argument("--out", type=Path, help="folder for downloaded files, outside the repository")
    a = ap.parse_args()
    if a.download:
        if a.out is None:
            ap.error("--download needs --out DIR")
        out = a.out.resolve()
        if out.is_relative_to(ROOT):
            ap.error("Choose an output folder outside the repository.")
        out.mkdir(parents=True, exist_ok=True)

    status, body = get(CATALOG)
    cat = {x["filename"]: x for x in json.loads(body)}
    print(f"catalogue: HTTP {status}, {len(cat)} files")
    repo = pins(list(cat))
    pinned = [n for n in cat if repo[n]]
    agree = [n for n in pinned if repo[n] == {cat[n]["content_details"]["sha256_hash"]}]
    print(f"pinned in this repository: {len(pinned)}; every pin equals the catalogue hash: {len(agree)}")
    bad = False
    for n in sorted(set(pinned) - set(agree)):
        print("  differs:", n, sorted(repo[n]), cat[n]["content_details"]["sha256_hash"])
        bad = True
    for n in sorted(set(cat) - set(pinned)):
        print("  not pinned here:", n)

    for n in a.download:
        x = cat[n]
        status, data = get(FILE.format(x["id"]))
        h = sha256(data).hexdigest()
        want = x["content_details"]["sha256_hash"]
        ok = h == want and repo[n] == {h}
        print(f"{n}: HTTP {status}, {len(data):,} bytes, sha256 {h}, "
              f"catalogue {'match' if h == want else 'MISMATCH'}, pin {'match' if repo[n] == {h} else 'MISMATCH'}")
        if ok:
            (out / n).write_bytes(data)
        else:
            print(f"  not written: {n}")
            bad = True
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
