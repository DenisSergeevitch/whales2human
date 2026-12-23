"""Order every (block, paper) pair by hash and keep at most two per paper and six per page."""
import collections
import csv
import hashlib
import pathlib
import sys

from frame import COMMIT, blocks, work_ids

PAPER = {"journal-article", "posted-content", "proceedings-article", "book-chapter", "book",
         "monograph", "dissertation", "report", "Preprint", "Text", "JournalArticle", "Dissertation",
         "Report", "ConferencePaper"}
PER_PAPER, PER_PAGE = 2, 6

with open(pathlib.Path(__file__).with_name("works.csv")) as f:
    papers = {r["work"] for r in csv.DictReader(f) if r["type"] in PAPER}

pairs = {}
for page, line, text in blocks():
    for work in work_ids(text) & papers:
        key = hashlib.sha256(f"{COMMIT}|{page}|{text}|{work}".encode()).hexdigest()
        pairs[key] = (page, line, work)

seen_paper, seen_page = collections.Counter(), collections.Counter()
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["rank", "key", "page", "line", "work"])
rank = 0
for key, (page, line, work) in sorted(pairs.items()):
    if seen_paper[work] == PER_PAPER or seen_page[page] == PER_PAGE:
        continue
    seen_paper[work] += 1
    seen_page[page] += 1
    rank += 1
    out.writerow([rank, key[:12], page, line, work])
print(f"{len(papers)} papers, {len(pairs)} pairs, {rank} after the caps", file=sys.stderr)
