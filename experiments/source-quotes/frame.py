"""Split the reader-facing pages at the frozen commit into blocks and find the works each one cites."""
import io
import re
import subprocess
import tarfile

COMMIT = "0cd0c328e"
SKIP = re.compile(r"^(\.agents/|\.github/|LOG\.md|DISCOVERY_REVIEWS\.md|AGENTS\.md|REVIEW\.md)|plan[^/]*\.md$|-plan/")
DOI = re.compile(r"10\.\d{4,9}/[^\s\]\}<>\"'`,;|]+", re.I)
ARXIV = re.compile(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", re.I)
NATURE = re.compile(r"nature\.com/articles/([a-z]+\d+[\w-]*)", re.I)
ITEM = re.compile(r"\s*([-*]|\d+\.)\s")


def pages():
    raw = subprocess.run(["git", "archive", COMMIT], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar:
            if m.isfile() and m.name.endswith(".md") and not SKIP.search(m.name):
                yield m.name, tar.extractfile(m).read().decode()


def clean(doi):
    doi = doi.lower().split("#")[0].split("?")[0]
    if "(" not in doi:
        doi = doi.split(")")[0]
    while doi.endswith(")") and doi.count(")") > doi.count("("):
        doi = doi[:-1]
    if doi.count(")") > doi.count("("):
        doi = doi.split(")")[0]
    doi = doi.rstrip(".*_:")
    doi = re.sub(r"(/(full|pdf|abstract|meta|html|epdf))+$", "", doi)
    doi = re.sub(r"\.pdf$", "", doi)
    if doi.startswith(("10.1101/", "10.64898/")):
        doi = re.sub(r"v\d+(\.\w+)*$", "", doi)
    doi = re.sub(r"^10\.48550/arxiv\.", "arxiv:", doi)
    return re.sub(r"^(arxiv:\d{4}\.\d{4,5})v\d+$", r"\1", doi)


def work_ids(text):
    ids = {clean(d) for d in DOI.findall(text)}
    ids |= {"arxiv:" + a for a in ARXIV.findall(text)}
    ids |= {"10.1038/" + n.lower() for n in NATURE.findall(text)}
    return ids


def blocks():
    """Yield (page, first line number, text). A table row or list item is a block of its own."""
    for page, body in sorted(pages()):
        start, held, fenced = 0, [], False
        for n, line in enumerate(body.splitlines() + [""], 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            alone = line.startswith("|") or line.startswith("#")
            if held and (fenced or not line.strip() or alone or ITEM.match(line)):
                yield page, start, " ".join(held)
                held = []
            if fenced or not line.strip() or line.startswith("```"):
                continue
            if alone:
                yield page, n, line
                continue
            if not held:
                start = n
            held.append(line.strip())
