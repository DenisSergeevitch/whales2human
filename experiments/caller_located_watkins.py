"""Screen Watkins database notes of Physeter cuts for a located, seen or lone caller of codas.

Rule: experiments/caller-located-papers-plan.md (dated note of 23 December 2026).
Reads the Hugging Face mirror ivangtorre/watkins-marine-mammal-full-cuts through
the dataset-viewer search endpoint (query "Physeter"), caches the JSON pages in
OUTDIR and prints counts. No audio is downloaded. Notes are printed only with
--show-notes, for local hand review; the WHOI terms forbid reposting them.

    python3 -I experiments/caller_located_watkins.py OUTDIR [--all-rows] [--show-notes]
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

DATASET = "ivangtorre/watkins-marine-mammal-full-cuts"
URL = ("https://datasets-server.huggingface.co/search?dataset=" + DATASET +
       "&config=default&split=train&query=Physeter&offset={off}&length=100")
EXCLUDED_TAPES = ("91003", "91012")
TERMS = ("locat", "array", "alone", "lone", "single whale", "one whale",
         "one animal", "only whale", "only animal", "tag", "transponder",
         "seen", "visual", "photo", "identif", "which whale", "which animal")


ROWS_URL = ("https://datasets-server.huggingface.co/rows?dataset=" + DATASET +
            "&config=default&split=train&offset={off}&length={n}")
UNREADABLE = []  # (offset, length) pages the server refused even at length 1


def get_page(outdir, prefix, url, off, n):
    """Return the JSON page (cached), or None if the server answers 422
    (scan size limit: a row group too large to read)."""
    name = "%s-%05d.json" % (prefix, off) if n == 100 else "%s-%05d-n%d.json" % (prefix, off, n)
    path = os.path.join(outdir, name)
    if not os.path.exists(path):
        data = None
        for attempt in range(10):
            try:
                with urllib.request.urlopen(url.format(off=off, n=n), timeout=120) as r:
                    data = r.read()
                break
            except urllib.error.HTTPError as e:
                if e.code == 422:
                    return None
                if e.code not in (429, 500, 502, 503, 504) or attempt == 9:
                    raise
                time.sleep(30 * (attempt + 1))
        tmp = path + ".part-%d" % os.getpid()
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
        time.sleep(3)
    with open(path) as f:
        return json.load(f)


def fetch_rows_range(outdir, off, n, end):
    """Rows endpoint with fallback 100 -> 10 -> 1 when a page is refused."""
    d = get_page(outdir, "hf-rows", ROWS_URL, off, n)
    if d is not None:
        return [x["row"] for x in d["rows"]], d["num_rows_total"]
    if n == 1:
        UNREADABLE.append(off)
        return [], None
    small = 10 if n == 100 else 1
    rows, total = [], None
    for o in range(off, min(off + n, end), small):
        r, t = fetch_rows_range(outdir, o, small, end)
        rows += r
        total = t or total
    return rows, total


def fetch(outdir, all_rows=False):
    """Default: search endpoint (partial index). --all-rows: page every row
    with the rows endpoint (added after the first run showed partial=True)."""
    rows, off, total = [], 0, None
    if all_rows:
        end = 15248  # num_rows from the dataset-viewer /size endpoint, 23 Dec 2026
        while off < end:
            r, t = fetch_rows_range(outdir, off, 100, end)
            rows += r
            total = t or total
            off += 100
        return rows, total
    while total is None or off < total:
        d = get_page(outdir, "hf-search", URL, off, 100)
        total = d["num_rows_total"]
        if d.get("partial"):
            print("warning: page at offset %d is partial" % off)
        rows += [x["row"] for x in d["rows"]]
        if not d["rows"]:
            break
        off += 100
    return rows, total


def is_coda_cut(note):
    n = note.lower()
    stripped = re.sub(r"\bno codas?\b", "", n)
    return "coda" in stripped


def terms_in(note):
    n = note.lower()
    return [t for t in TERMS if t in n]


def main():
    outdir = sys.argv[1]
    show = "--show-notes" in sys.argv
    rows, total = fetch(outdir, all_rows="--all-rows" in sys.argv)
    print("rows reported %s, read %d" % (total, len(rows)))
    if UNREADABLE:
        print("rows the server refused (422) even one at a time: %d (offsets %s)"
              % (len(UNREADABLE), " ".join(map(str, UNREADABLE))))
    seen, phys = set(), []
    for r in rows:
        rec = r["record_number"]
        if rec in seen:
            continue
        seen.add(rec)
        codes = [g.get("species_code") for g in (r.get("animal") or {}).get("genus") or []]
        if "BA2A" in codes:
            phys.append(r)
    print("unique records %d; with BA2A in genus list %d" % (len(seen), len(phys)))
    kept = [r for r in phys if r["record_number"][:5] not in EXCLUDED_TAPES]
    print("after dropping tapes 91003, 91012: %d" % len(kept))
    coda = [r for r in kept if is_coda_cut(r.get("note") or "")]
    print("coda cuts: %d" % len(coda))
    flagged = [r for r in coda if terms_in(r.get("note") or "")]
    print("coda cuts with an attribution term: %d" % len(flagged))
    years = sorted({(r.get("observation_date") or "")[:4] for r in coda})
    print("coda cut years: %s" % " ".join(years))
    if "--post-hoc" in sys.argv:  # added after the independent review, 23 Dec 2026
        tapes = {r["record_number"][:5] for r in flagged}
        groups = {(r["record_number"][:5], r["note"]) for r in flagged}
        print("post hoc: flagged cuts on %d tapes, %d distinct (tape, note) groups"
              % (len(tapes), len(groups)))
        no_locat = [r for r in flagged if [t for t in terms_in(r["note"]) if t != "locat"]]
        print("post hoc: flagged by a term other than 'locat': %d cuts on %d tapes"
              % (len(no_locat), len({r["record_number"][:5] for r in no_locat})))
        extra = ("sight", "video", "observ", "surface", "spy", "foregr", "backgr",
                 "nearest", "closest", "ship noise")
        unflagged = [r for r in coda if not terms_in(r.get("note") or "")]
        hits = [r for r in unflagged if any(t in r["note"].lower() for t in extra)]
        print("post hoc: unflagged coda cuts %d; matching a reviewer-suggested term %d"
              % (len(unflagged), len(hits)))
        for r in hits:
            print("  %s %s" % (r["record_number"], r["note"] if show else ""))
        return
    if "--by-tape" in sys.argv:  # hand-review helper: each distinct note once per tape
        groups = {}
        for r in flagged:
            key = (r["record_number"][:5], r["note"])
            groups.setdefault(key, []).append(r["record_number"])
        print("distinct (tape, note) groups: %d" % len(groups))
        for (tape, note), recs in sorted(groups.items()):
            print("== %s n=%d %s..%s | %s" % (tape, len(recs), recs[0], recs[-1], note if show else ""))
        return
    for r in flagged:
        line = "%s %s terms=%s" % (r["record_number"], (r.get("observation_date") or "")[:10],
                                   ",".join(terms_in(r["note"])))
        if show:
            line += " | " + r["note"]
        print(line)


if __name__ == "__main__":
    main()
