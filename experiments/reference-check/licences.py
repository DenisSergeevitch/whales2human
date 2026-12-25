"""What our source list says about the licence of each archive record, beside what the register says.

  licences.py LEDGER CACHE          LEDGER is SOURCES.md of b0a770703, CACHE the saved answers of the registers

Written after the review of T-2832. licences.csv was read by the AI agent, entry by entry, because the scored
program took the first licence word of an entry, which often belonged to another work. This program only checks
that reading: the same records, the same register, every quotation really in the named entry. Then it counts.

  open     the entry names a public licence for this record (CC BY, CC0, MIT and the like) or calls it free of copyright
  none     the entry says that no licence is stated, that the terms are unclear or unchecked, or names only the
           archive's general terms of citation and liability
  nothing  the entry has no word on the licence of this record. Words on the licence of its paper do not count
"""
import collections, csv, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit

ledger, cache = sys.argv[1:3]
sys.argv = sys.argv[:1]
ps, whole = audit.load(ledger); recs = audit.records(ps, cache)
flat = lambda s: re.sub(r"\(https?://[^)]*\)", "()", " ".join(s.split()))
entry = collections.defaultdict(str)
for sec, body in whole.items():
    if sec.split():
        entry[sec.split()[0]] += " " + flat(body)

mine = {p["doi"] for p in ps if p["set"] == "DOI" and recs[p["doi"]]["found"] and recs[p["doi"]]["agency"] == "DataCite"
        and recs[p["doi"]]["type"] not in ("Preprint", "JournalArticle")}
rows = list(csv.DictReader(open(Path(__file__).with_name("licences.csv"), encoding="utf-8")))
assert {r["doi"] for r in rows} == mine and len(rows) == len(mine), "other records"
for r in rows:
    assert r["we_write"] in ("open", "none", "nothing") and bool(r["words"]) == (r["we_write"] != "nothing"), r
    assert r["words"] in entry[r["entry"]], ("not in the entry", r)
    assert any(p["doi"] == r["doi"] and (p["entry"] == r["entry"]) for p in ps), ("DOI not in the entry", r)
    have = [x for x in recs[r["doi"]]["licences"] if not re.match("publisher|Copyright", x)]
    assert ", ".join(have) == r["register"], ("register", r, have)

n = collections.Counter((r["we_write"], bool(r["register"])) for r in rows)
print("archive records", len(rows))
print("%-10s %14s %8s" % ("we write", "register open", "silent"))
for k in ("open", "none", "nothing"):
    print("%-10s %14d %8d" % (k, n[k, True], n[k, False]))
a, b = n["none", True] + n["nothing", True], sum(v for (k, _), v in n.items() if k != "open")
print("no licence here: %d, an open one in the register for %d = %.0f%%" % (b, a, 100 * a / b))
for title, k, reg in (("we name an open licence, the register is silent", "open", False), ("we say none, the register gives one", "none", True), ("we say nothing, the register gives one", "nothing", True)):
    print("\n" + title)
    for r in rows:
        if r["we_write"] == k and bool(r["register"]) == reg:
            print("  %-46s %-10s %-10s %s" % (r["doi"], r["entry"], r["register"], r["words"]))
print("\nour licence and the register's differ")
for r in rows:
    ours = audit.c.said_licences(r["words"])
    if r["we_write"] == "open" and r["register"] and ours and ours[0] != r["register"].split(", ")[0]:
        print("  %-46s %-10s %-10s %s" % (r["doi"], r["entry"], r["register"], r["words"]))
