"""Audit of the DOIs in SOURCES.md. Uses tools/check_references.py.

  audit.py count  LEDGER                 what there is, without asking anybody
  audit.py ask    LEDGER CACHE           ask the registers, one JSON answer per record
  audit.py draw   LEDGER CACHE OUT       60 records for reading by hand, WITHOUT the program's class
  audit.py gate   LEDGER CACHE HAND      the hand classes against the program's
  audit.py plant  LEDGER CACHE           60 planted wrong DOIs and 60 planted harmless differences
  audit.py score  LEDGER CACHE TABLE     every place not plainly right, licences, versions, notices
"""
import collections, copy, csv, json, random, re, sys, unicodedata
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import check_references as c

SEED = 2712
GROUP = {"right": "right", "detail": "right", "by-name": "right", "by-entry": "cannot tell", "other": "other",
         "title-elsewhere": "other", "nowhere": "nowhere", "nothing-named": "cannot tell", "no-answer": "cannot tell"}
RANK = {"none": 0, "publisher": 0, "": 0, "CC BY-NC-ND": 1, "CC BY-NC-SA": 2, "CC BY-ND": 2, "CC BY-NC": 3, "CC BY-SA": 4, "CC BY": 5, "public domain": 6, "CC0": 6}


def load(path):
    text = Path(path).read_text(encoding="utf-8")
    # archive links without a DOI: arXiv papers have one in DataCite, Zenodo is asked itself
    text2 = re.sub(r"https?://arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?(?:#[\w=.]+)?(?=\))", r"https://doi.org/10.48550/arxiv.\1", text)
    text2 = re.sub(r"https?://zenodo\.org/records?/(\d+)(?:/files/[^\s)]*)?(?=\))", r"https://doi.org/10.0000/zenodo-record-\1", text2)
    ps = [p for p in c.places(text2) if not p["doi"].endswith(".n.vv")]
    for p in ps:
        p["set"] = "archive link" if re.match(r"10\.(48550/arxiv|0000/)", p["doi"]) else "DOI"
    whole = collections.defaultdict(str)     # the use log is no entry: a title found somewhere in it proves nothing
    for _, sec, b in c.blocks(text2):
        if sec != "Use log":
            whole[sec] += "\n" + b
    for i, p in enumerate(ps):
        p["id"] = i
    return ps, whole


def file_of(cache, doi):
    return Path(cache) / (re.sub(r"[^a-z0-9.]+", "_", doi) + ".json")


def ask(ps, cache):
    Path(cache).mkdir(parents=True, exist_ok=True)
    for k, d in enumerate(sorted({p["doi"] for p in ps})):
        f = file_of(cache, d)
        if f.exists():
            continue
        m = re.match(r"10\.0000/zenodo-record-(\d+)", d)
        if m:
            st, a = c.get("https://zenodo.org/api/records/" + m.group(1)); rec = None
            if a:
                md = a["metadata"]
                rec = dict(titles=[{"title": md.get("title")}], creators=md.get("creators"), publicationYear=int(md["publication_date"][:4]),
                           types={"resourceTypeGeneral": (md.get("resource_type") or {}).get("title")}, rightsList=[{"rights": (md.get("license") or {}).get("id")}] if md.get("license") else [],
                           descriptions=[{"description": md.get("description")}], version=md.get("version"))
            raw = dict(doi=d, agency="DataCite" if a else "no answer %s" % st, record=rec, archive=a, status=st)
        else:
            raw = c.ask(d)
        if raw["agency"].startswith("no answer") or raw.get("status") == 0:
            print("not saved", d, raw["agency"]); continue
        f.write_text(json.dumps(raw), encoding="utf-8")
        if k % 50 == 0:
            print(k, d, raw["agency"], flush=True)


def records(ps, cache):
    out = {}
    for d in {p["doi"] for p in ps}:
        f = file_of(cache, d)
        out[d] = c.record(json.loads(f.read_text(encoding="utf-8"))) if f.exists() else c.record(dict(agency="no answer", record=None))
    return out


def classes(ps, recs, whole):
    return [c.compare(p, recs[p["doi"]], whole[p["section"]]) for p in ps]


def best(ps, cl):
    """Class of a DOI: a flagged place wins, otherwise its best place."""
    order = ["nowhere", "other", "title-elsewhere", "detail", "right", "by-name", "by-entry", "nothing-named", "no-answer"]
    by = {}
    for p, (k, _) in zip(ps, cl):
        by[p["doi"]] = min(by.get(p["doi"], k), k, key=order.index)
    return by


def text_of(p, n=420):
    return "…%s ⟦%s⟧ %s…" % (p["before"][-n:], p["label"], p["after"][:n // 2])


def rec_line(r):
    if not r["found"]:
        return "NOT IN THE REGISTER (%s)" % r["agency"]
    return "%s (%s). %s. %s %s %s [%s, %s]" % (", ".join(r["authors"][:6]), "/".join(map(str, r["years"])), " | ".join(r["titles"][:2]), r["journal"], r["volume"], r["page"], r["agency"], r["type"])


def draw(ps, recs, out):
    rng = random.Random(SEED); dois = sorted({p["doi"] for p in ps if p["set"] == "DOI"}); lines = []
    for k, d in enumerate(rng.sample(dois, 60)):
        p = rng.choice([p for p in ps if p["doi"] == d])
        lines.append("## %d id=%d line %d entry %s\nDOI %s\nWE: %s\nREG: %s\n" % (k, p["id"], p["line"], p["entry"], d, text_of(p), rec_line(recs[d])))
    Path(out).write_text("\n".join(lines), encoding="utf-8")


def gate(ps, cl, hand):
    ok = n = 0
    for row in csv.DictReader(open(hand, encoding="utf-8")):
        k = cl[int(row["id"])][0]; n += 1; same = GROUP[k] == row["hand"]; ok += same
        if not same:
            print("differs", row["id"], ps[int(row["id"])]["doi"], "program", k, "hand", row["hand"])
    print("agree %d of %d" % (ok, n), "PASS" if n == 60 and ok >= 54 else "FAIL")


def harmless(p, rng):
    q = copy.deepcopy(p); how = rng.choice(["capitals", "no accents", "data from", "markup", "cut"])
    s = q["label"]
    if how == "capitals": s = s.upper()
    if how == "no accents": s = "".join(x for x in unicodedata.normalize("NFKD", s) if not unicodedata.combining(x))
    if how == "data from": s = "Data from: " + s
    if how == "markup": s = "*" + s + "*"
    if how == "cut": s = re.split(r"[:?.] ", s)[0] if len(c.words(re.split(r"[:?.] ", s)[0])) >= 4 else s
    q["label"] = s
    return q, how


def plant(ps, recs, whole, cl, cache):
    rng = random.Random(SEED + 1)
    good = [p for p, (k, _) in zip(ps, cl) if GROUP[k] == "right" and p["set"] == "DOI"]
    pick = rng.sample(good, 60); missed = collections.Counter()
    bags = {d: set(c.words(" ".join(r["titles"][:1]))) for d, r in recs.items() if r["found"]}
    for k, p in enumerate(pick):
        if k % 2 == 0:    # the most alike other work of the same ledger
            mine = bags[p["doi"]]
            other = max((d for d in sorted(bags) if d != p["doi"] and bags[d] != mine and mine and len(mine & bags[d]) / len(mine | bags[d]) < 0.8), key=lambda d: len(mine & bags[d]) / max(1, len(mine | bags[d])))
            r, kind = recs[other], "neighbour"
        else:             # one figure or letter of the DOI changed
            d = p["doi"]; at = rng.choice([i for i, ch in enumerate(d) if ch.isalnum() and i > d.index("/")]); new = d
            while new == d:
                new = d[:at] + rng.choice("0123456789" if d[at].isdigit() else "abcdefghijklmnopqrstuvwxyz") + d[at + 1:]
            f = file_of(cache, "planted." + new)
            if not f.exists():
                f.write_text(json.dumps(c.ask(new)), encoding="utf-8")
            other, r, kind = new, c.record(json.loads(f.read_text(encoding="utf-8"))), "slip"
        got = c.compare(dict(p, doi=other), r, whole[p["section"]])[0]; found = GROUP[got] != "right"
        missed[kind, got] += 1
        if not found:
            print("MISSED", kind, p["doi"], "->", other, got, "|", p["label"][:80], "|", rec_line(r)[:200])
    print("planted wrong", dict(missed), "called right by title:", sum(v for (_, g), v in missed.items() if g in ("right", "detail")), "by author and year:", sum(v for (_, g), v in missed.items() if g == "by-name"))
    tit = [p for p, (k, _) in zip(ps, cl) if k in ("right", "detail") and len(c.words(p["label"])) >= 4 and "10." not in p["label"]]
    cnt = collections.Counter()
    for p in rng.sample(tit, min(60, len(tit))):
        q, how = harmless(p, rng); k = c.compare(q, recs[p["doi"]], whole[p["section"]])[0]; cnt[how, GROUP[k]] += 1
    print("planted harmless", dict(cnt))


def licence(p, r, whole):
    """What we write (the words after the link, else the block, else the entry) beside what the register and the archive hold."""
    for scope, t in (("after", p["label"] + " " + p["after"]), ("block", p["block"] if not p["block"].startswith("|") else ""), ("entry", whole[p["section"]])):
        said = c.said_licences(t)
        if said:
            break
    else:
        scope, said = "-", []
    reg = [x for x in r["licences"] if not x.startswith("publisher")]
    own = r.get("archive_licence", "")
    have = own or (reg[0] if len(reg) == 1 else ", ".join(reg))
    opens = [x for x in said if x not in ("none", "publisher")]
    if not have:
        k = "register silent"
    elif not said:
        k = "we say nothing"
    elif have in said or all(x in said for x in reg) and reg:
        k = "agree"
    elif not opens:
        k = "in our favour"
    else:
        a, b = max(RANK.get(x, 3) for x in opens), RANK.get(have, 3)
        k = "in our favour" if b > a else "against us" if b < a else "agree"
    if own and reg and own not in reg:
        k += ", register and archive differ"
    return k, scope, said, have


def newer(d, r, recs_ask):
    m = re.search(r"(?:\.v|/)?(\d+)$", d); out = r["newer"]
    if r.get("archive_version") and re.search(r"figshare\.\d+\.v(\d+)$", d) and int(re.search(r"v(\d+)$", d).group(1)) < int(r["archive_version"]):
        out += " archive version %s" % r["archive_version"]
    return out.strip()


def score(ps, recs, whole, cl, table):
    for s in ("DOI", "archive link"):
        q = [(p, k) for p, k in zip(ps, cl) if p["set"] == s]; by = best(*zip(*q)) if q else {}
        print("\n%s: %d places, %d distinct" % (s, len(q), len(by)), dict(collections.Counter(k for _, (k, _) in q)), "\n  distinct:", dict(collections.Counter(by.values())))
        print("  agencies", dict(collections.Counter(recs[d]["agency"] for d in by)))
    print("\n== to read by hand: target")
    for p, (k, det) in zip(ps, cl):
        if GROUP[k] != "right" or det:
            print("\n#%d %s line %d %s %s %s\n WE: %s\n REG: %s" % (p["id"], k, p["line"], p["entry"], p["doi"], det, text_of(p, 260), rec_line(recs[p["doi"]])[:420]))
    print("\n== licences"); cnt = collections.Counter(); rows = []
    for p in ps:
        r = recs[p["doi"]]
        if r["found"]:
            k, scope, said, have = licence(p, r, whole); data = r["type"].lower() not in ("journal-article", "book-chapter", "proceedings-article", "posted-content", "journalarticle", "preprint", "text", "dissertation", "book", "monograph", "report")
            p["lic"] = (k, scope, said, have, data)
            cnt["data" if data else "paper", k] += 1
    for k, v in sorted(cnt.items()): print(k, v)
    seen = set()
    for p in ps:
        if "lic" in p and p["lic"][0] not in ("agree", "register silent") and (p["lic"][4] or p["lic"][0] != "we say nothing"):
            key = (p["doi"], p["entry"], p["lic"][0])
            if key not in seen:
                seen.add(key); print("L", p["id"], p["line"], p["entry"], p["doi"], p["lic"], recs[p["doi"]]["licences"])
    print("\n== notices and versions")
    for d in sorted({p["doi"] for p in ps}):
        r = recs[d]; v = newer(d, r, None)
        if r["notices"] or v or re.search(r"retract|withdrawn", " ".join(r["titles"]), re.I):
            print("V", d, [p["entry"] for p in ps if p["doi"] == d][:5], r["notices"], v[:200], r["version"])
    print("\n== the record asks for contact")
    for d in sorted({p["doi"] for p in ps}):
        for m in re.finditer(r"[^.]*\b(?:contact|permission|prior to use|before (?:using|use))\b[^.]*\.", recs[d]["text"], re.I):
            print("K", d, sorted({p["entry"] for p in ps if p["doi"] == d}), m.group()[:300].strip())
    with open(table, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("line entry doi set class detail licence_class licence_written licence_registered notices".split())
        for p, (k, det) in zip(ps, cl):
            l = p.get("lic", ("", "", [], "", ""))
            w.writerow([p["line"], p["entry"], p["doi"], p["set"], k, "; ".join(det), l[0], "/".join(dict.fromkeys(l[2])), l[3], "; ".join(recs[p["doi"]]["notices"])])


def main():
    what, ledger = sys.argv[1:3]; ps, whole = load(ledger)
    if what == "count":
        for s in ("DOI", "archive link"):
            q = [p for p in ps if p["set"] == s]
            print(s, len(q), "places", len({p["doi"] for p in q}), "distinct;", len({p["doi"] for p in q if p["kind"] == "link"}), "with a link")
        return
    cache = sys.argv[3]
    if what == "ask":
        return ask(ps, cache)
    recs = records(ps, cache); cl = classes(ps, recs, whole)
    if what == "draw": draw(ps, recs, sys.argv[4])
    if what == "gate": gate(ps, cl, sys.argv[4])
    if what == "plant": plant(ps, recs, whole, cl, cache)
    if what == "score": score(ps, recs, whole, cl, sys.argv[4])


if __name__ == "__main__":
    main()
