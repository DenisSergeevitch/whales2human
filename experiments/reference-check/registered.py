"""The registered title, first author and year of every DOI, for reading our source list against the registers.

  registered.py LEDGER CACHE          LEDGER is SOURCES.md of b0a770703, CACHE the saved answers of the registers

Written after the score, when @DenisSergeevitch asked for it in the review of T-2832. It checks that the columns
registered_title, registered_first_author and registered_year of verdicts.csv are what the registers answered, and
prints every place whose link text is not the registered title, with the words we write. The column
read_after_score is the reading by the AI agent of the 254 DOIs and 10 archive links that had been matched by the
program only. The class of the scored program and the first reading stay in their own columns.

At the end it prints the whole record of each address behind a correction of SOURCES.md on this branch.
"""
import collections, csv, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
c = audit.c


MENDED = [("S1373P, new address", "10.7289/v5m32t0d"), ("S2749M, authors", "10.1007/s00265-026-03770-0"), ("S1575H, authors", "10.1002/rse2.70077"),
          ("S2682J, licence", "10.1016/j.cub.2022.04.032"), ("S20, correction", "10.1038/s41598-019-53408-7"), ("S2498E, correction", "10.1073/pnas.2634303123"),
          ("S2531W, correction", "10.1371/annotation/4529d94e-af8d-4ac5-b381-41323f8ece6c"), ("S2531W, correction", "10.1371/annotation/f7affdee-30fb-49c4-aeef-2710172d557e"),
          ("S2675A, correction", "10.1038/s41559-025-02823-3")]


def name(d):                       # the names used in verdicts.csv
    return re.sub(r"^10\.0000/zenodo-record-", "zenodo.org/records/", d).replace("<", "%3c").replace(">", "%3e")


def fields(raw):
    """Title, first author and year as the register holds them. Mark-up is taken out."""
    r = raw.get("record")
    if not r:
        return "", "", ""
    one = lambda s: " ".join(re.sub(r"</?[a-zA-Z][^>]*>", "", re.sub(r"(?<=\w)<i>", " ", re.sub(r"<sup>\d+</sup>", "", c.html.unescape(s or "")))).split())
    if raw["agency"] == "Crossref":
        r = raw.get("parent") or r     # a table or supplement has no title of its own: its paper
        p = (r.get("author") or r.get("editor") or [{}])[0]
        who = ", ".join(x for x in (p.get("family") or p.get("name"), p.get("given")) if x)
        return one((r.get("title") or [""])[0]), one(who), str(((r.get("issued") or {}).get("date-parts") or [[""]])[0][0] or "")
    p = (r.get("creators") or [{}])[0]
    return one((r.get("titles") or [{}])[0].get("title")), one(p.get("name")), str(r.get("publicationYear") or "")


def answers(ps, cache):
    out = {}
    for d in {p["doi"] for p in ps}:
        out[name(d)] = fields(c.json.loads(audit.file_of(cache, d).read_text(encoding="utf-8")))
    return out


if __name__ == "__main__":
    ledger, cache = sys.argv[1:3]
    ps, _ = audit.load(ledger); reg = answers(ps, cache); recs = audit.records(ps, cache)
    rows = {r["doi"]: r for r in csv.DictReader(open(Path(__file__).with_name("verdicts.csv"), encoding="utf-8"))}
    assert set(rows) == set(reg), "other records"
    bad = [d for d, r in rows.items() if (r["registered_title"], r["registered_first_author"], r["registered_year"]) != reg[d]]
    print("records %d, columns that differ from the register: %d %s" % (len(rows), len(bad), bad))
    for s in ("DOI", "archive link"):
        q = [r for r in rows.values() if r["set"] == s]
        print("%s: %d, with a registered title %d, first author %d, year %d" % (s, len(q), *(sum(bool(r[k]) for r in q) for k in ("registered_title", "registered_first_author", "registered_year"))))
        print("  first reading:", dict(collections.Counter(r["after_reading"] for r in q)), "| read after the score:", dict(collections.Counter(r["read_after_score"] for r in q if r["read_after_score"])))
        assert all((r["after_reading"] == "right, by program only") == bool(r["read_after_score"]) for r in q)
    print("\nread after the score, link text and registered title differ in more than capitals, accents and small words:")
    seen = set(); n = collections.Counter()
    for p in ps:
        r = rows[name(p["doi"])]
        if not r["read_after_score"]:
            continue
        a, b = c.words(p["label"]), [c.words(t) for t in recs[p["doi"]]["titles"]]
        n["same" if a in b else "differ"] += 1
        if a not in b and (p["doi"], p["label"]) not in seen:
            seen.add((p["doi"], p["label"])); print("  %-10s %-34s [%s] | %s, %s, %s" % (p["entry"], r["doi"], p["label"], r["registered_first_author"], r["registered_year"], r["registered_title"]))
    print("places", dict(n))
    print("\nthe records behind the corrections of SOURCES.md")
    for what, d in MENDED:
        f = audit.file_of(cache, d)
        if not f.exists():
            f.write_text(c.json.dumps(c.ask(d)), encoding="utf-8")
        raw = c.json.loads(f.read_text(encoding="utf-8")); r = c.record(raw); t, _, y = fields(raw)
        print("  %s: %s\n    %s (%s). %s. %s %s. Licence in the register: %s" % (what, d, ", ".join(r["authors"]) or "no authors", y, t, c.html.unescape(r["journal"]), r["volume"], ", ".join(r["licences"]) or "none"))
