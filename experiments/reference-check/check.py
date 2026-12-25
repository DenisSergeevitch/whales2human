"""Second count for T-2832, written from plan.md without the code of audit.py or check_references.py.

  check.py LEDGER CACHE HAND VERDICTS          LEDGER is SOURCES.md of b0a770703, CACHE the saved answers of the registers

Own rules, simpler than the plan's. For each DOI: is there a record, and do its title or first author stand
near it? Then author lists, years, volumes, first pages, licences, notices and newer versions, each by itself.
"""
import collections, csv, hashlib, html, json, re, sys, unicodedata, urllib.parse
from pathlib import Path

ledger, cache, hand, verdicts = sys.argv[1:5]
raw = Path(ledger).read_bytes(); text = raw.decode("utf-8")
print("ledger", hashlib.sha256(raw).hexdigest()[:16])


def flat(s):
    s = html.unescape(re.sub(r"</?[a-zA-Z][^>]*>", "", str(s or "")))
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch)).lower()
    for a, b in (("ø", "o"), ("ð", "d"), ("ł", "l"), ("ß", "ss"), ("æ", "ae"), ("’", "'")):
        s = s.replace(a, b)
    return " ".join(re.findall(r"[a-z0-9]+", s))


def doi_at(s):
    out, depth = "", 0
    for k, ch in enumerate(s):
        if ch in " \n\t`\"'<>|],*" or (ch == ";" and not re.match(r";\d", s[k:])):
            break
        if ch == "(":
            depth += 1
        if ch == ")":
            if not depth:
                break
            depth -= 1
        out += ch
    out = re.split(r"[?#]|/(?:full|pdf)$", out)[0]          # a view of a page is no other DOI
    return re.sub(r"/(?:full|pdf)$", "", urllib.parse.unquote(out.rstrip(".:;")).lower())


# paragraphs, bullets and table rows, with the section they stand in
units, sec = [], ""
for line in text.split("\n"):
    if re.match(r"#{1,2} ", line):
        sec = line.lstrip("# ").strip(); units.append([sec, line]); continue
    if not line.strip():
        units.append([sec, ""]); continue
    if line.startswith("|") or re.match(r"\s*([-*]|\d+\.)\s", line) or not units[-1][1]:
        units.append([sec, line])
    else:
        units[-1][1] += "\n" + line
whole = collections.defaultdict(str)
for s, u in units:
    if s != "Use log":
        whole[s] += "\n" + u

spots, seen_at = [], 0
for s, u in units:
    last = -1
    for m in re.finditer(r"10\.\d{4,9}/", u):
        if m.start() < last or u[m.start() - 1:m.start()].isalnum():
            continue
        d = doi_at(u[m.start():]); last = m.start() + len(d)
        if re.search(r"\.n\.vv$", d) or u[max(0, m.start() - 9):m.start()] == "org/dois/" or re.match(r"\]\(https?://doi\.org/" + re.escape(d) + r"\.v\d", u[m.start() + len(d):].lower()):
            continue                                         # a placeholder, an address of the register's interface, a link text whose link adds the version
        spots.append((d, s, u, m.start()))
dois = sorted({d for d, *_ in spots})
arch = {m.group(1) for m in re.finditer(r"zenodo\.org/records?/(\d+)", text)} | {m.group(1) for m in re.finditer(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", text)}
print("different DOIs", len(dois), "| strings with a DOI", len(spots), "| arXiv and Zenodo numbers linked without a DOI", len(arch))

files = {}
for f in Path(cache).glob("*.json"):
    if not f.name.startswith("planted"):
        j = json.loads(f.read_text(encoding="utf-8")); files[urllib.parse.unquote(j["doi"]).lower()] = j if j.get("record") or urllib.parse.unquote(j["doi"]).lower() not in files else files[urllib.parse.unquote(j["doi"]).lower()]


def rec(d):
    j = files.get(d); r = j and j.get("record")
    if not r:
        return None
    if j["agency"] == "Crossref":
        q = j.get("parent") or r
        ys = {y[0][0] for k in ("issued", "published-print", "published-online", "published", "posted") for y in [(q.get(k) or {}).get("date-parts") or [[None]]] if y[0][0]}
        return dict(titles=(q.get("title") or []) + (q.get("original-title") or []), authors=[a.get("family") or a.get("name") for a in q.get("author") or q.get("editor") or []], years=ys,
                    vol=q.get("volume") or "", page=(q.get("page") or q.get("article-number") or ""), kind=r.get("type"), journal=" ".join(q.get("container-title") or []), agency="Crossref",
                    lic=[x["URL"] for x in r.get("license") or []], notes=[(u.get("type"), u["DOI"].lower()) for u in r.get("updated-by") or []], rel=r.get("relation") or {})
    ys = {int(m.group()) for x in [r.get("publicationYear")] + [q.get("date") for q in r.get("dates") or []] for m in [re.match(r"(?:19|20)\d\d", str(x))] if m}
    return dict(titles=[t.get("title") for t in r.get("titles") or []], authors=[a.get("familyName") or str(a.get("name")).split(",")[0] for a in r.get("creators") or []], years=ys, vol="", page="",
                kind=(r.get("types") or {}).get("resourceTypeGeneral"), journal="", agency="DataCite", lic=[" ".join(str(v) for v in x.values()) for x in r.get("rightsList") or []], notes=[],
                rel=[(x.get("relationType"), x.get("relatedIdentifier")) for x in r.get("relatedIdentifiers") or []])


print("\n== 1. target")
gone = [d for d in dois if not rec(d)]
print("not registered:", len(gone), gone)


def named(d, u, at, ctx):
    r = rec(d)
    if not r:
        return "nowhere"
    near, para, entry = flat(u[max(0, at - 700):at + 350]), flat(u), flat(ctx)
    ts = [flat(t) for t in r["titles"] if t]
    if any(t and (t in near or (len(t.split()) >= 8 and " ".join(t.split()[:8]) in near)) for t in ts):
        return "1 title word for word near it"
    first = flat(r["authors"][0]).split() if r["authors"] else []
    if first and first[-1] in near.split() and any(str(y) in near for y in r["years"]):
        return "2 first author and year near it"
    if any(t and len(t.split()) >= 4 and t in entry for t in ts):
        return "3 title elsewhere in the entry"
    if first and first[-1] in para.split():
        return "4 first author in the paragraph"
    if first and first[-1] in entry.split():
        return "5 first author in the entry only"
    return "6 neither title nor first author in the entry"


best = {}
for d, s, u, at in spots:
    k = named(d, u, at, whole[s] if s != "Use log" else ""); best[d] = min(best.get(d, k), k)
for k, v in sorted(collections.Counter(best.values()).items()):
    print("  %-48s %d" % (k, v))
print("read by eye:")
for d in dois:
    if best[d][0] in "456":
        r = rec(d); print("   ", best[d][0], d, sorted({s.split()[0] for x, s, *_ in spots if x == d}), "|", (r["authors"] or ["-"])[0], sorted(r["years"]), "|", re.sub(r"\s+", " ", str(r["titles"][0] if r["titles"] else "-"))[:110])

print("\n== 2. hand list and verdicts")
h = list(csv.DictReader(open(hand, encoding="utf-8"))); v = {r["doi"]: r for r in csv.DictReader(open(verdicts, encoding="utf-8"))}
print("blind reading of 60:", dict(collections.Counter(r["hand"] for r in h)))
print("the 'cannot tell' among them, in verdicts.csv:", dict(collections.Counter(v[r["doi"]]["after_reading"] for r in h if r["hand"] == "cannot tell")))
main = [r for r in v.values() if r["set"] == "DOI"]
print("verdicts, DOIs:", len(main), dict(collections.Counter(r["after_reading"] for r in main)))
print("program class:", dict(collections.Counter(r["program_class"] for r in main)))

print("\n== 3. details, Crossref papers: author lists in bold straight before a link")
n = 0; bad = collections.OrderedDict()
for d, s, u, at in spots:
    r = rec(d)
    if not r or r["agency"] != "Crossref" or not r["authors"]:
        continue
    before = u[:at]; last = max(before.rfind("**"), 0)
    m = re.search(r"\*\*([^*]+?)\*\*[^\[\]*]{0,60}\[(?:[^\[\]]|\[[^\[\]]*\])*\]\(https?://(?:dx\.)?doi\.org/$", before)
    if not m or not re.search(r",| and ", m.group(1)):
        continue
    who = re.sub(r"\([^)]*\)", "", m.group(1)); short = bool(re.search(r"et al|colleagues|others", who))
    ours = [flat(x).split()[-1] for x in re.split(r", and |,| and |;| & ", re.sub(r"et al\.?|and colleagues|and others|and \w+ others", "", who)) if flat(x) and not re.fullmatch(r"(?:jr|sr|ii|iii)", flat(x))]
    reg = [flat(a).split()[-1] for a in r["authors"] if flat(a)]; n += 1
    extra = [x for x in ours if x not in " ".join(flat(a) for a in r["authors"]).split()]; lack = [] if short else [x for x in reg if x not in flat(who).split()]
    if extra or lack or ours[:1] != reg[:1]:
        bad[d, s.split()[0]] = (extra, lack, ours[:1], reg[:1], len(ours), len(reg))
print("lists compared", n, "| with a difference", len(bad))
for k, x in bad.items():
    print("   ", *k, "ours not in register", x[0], "| register not ours", x[1][:12], "| first", x[2], x[3], "| %d of %d" % x[4:])

print("\n== 4. details: year in brackets, volume and first page after the link")
for d, s, u, at in spots:
    r = rec(d)
    if not r or r["agency"] != "Crossref":
        continue
    end = u.find(")", at + len(d) - 1); after = u[at + len(d):at + len(d) + 200]; after = re.split(r"\]\(|\n", after)[0]; before = u[max(0, at - 60 - 400):at]
    b = re.search(r"\((?:[^()]*?)((?:19|20)\d\d)\)\W{0,6}\[(?:[^\[\]]|\[[^\[\]]*\])*\]\(https?://doi\.org/$", before); a = re.match(r"\)[^()]{0,80}\(((?:19|20)\d\d)\)", after)
    y = int((b or a).group(1)) if (b or a) else None
    if y and y not in r["years"]:
        print("    year", d, s.split()[0], y, sorted(r["years"]))
    m = re.match(r"\)[,. ]*(?:\((?:19|20)\d\d\)[,. ]*)?\*?([A-Z][^*\d]{3,80}?)\*?[,. ]+(?:vol\.? ?)?(\d{1,4})\s*(?:\(([^()]*)\))?\s*[:,]\s*(?:pp?\. ?|article )?([A-Za-z]?\d[\w.]*)", after)
    if m and r["vol"]:
        page = re.split(r"[–-]", r["page"])[0].lower()
        if m.group(2) != r["vol"] and int(m.group(2)) not in range(1900, 2030):
            print("    volume", d, s.split()[0], m.group(1), m.group(2), "register", r["vol"])
        if page and m.group(4).rstrip(".").lower().lstrip("e") != page.lstrip("e") and not re.match(r"(19|20)\d\d", m.group(4)):
            print("    page", d, s.split()[0], m.group(4), "register", r["page"])
        if r["journal"] and not (set(flat(m.group(1)).split()) & set(flat(r["journal"]).split())):
            print("    journal", d, s.split()[0], m.group(1), "| register", r["journal"])

print("\n== 5. notices and newer versions")
for d in dois:
    r = rec(d)
    if not r:
        continue
    for t, x in r["notes"]:
        if x != d:
            print("    notice", d, t, x)
    if r["agency"] == "DataCite":
        for t, x in r["rel"]:
            if t in ("IsPreviousVersionOf", "IsObsoletedBy"):
                print("    newer version, DataCite", d, sorted({s.split()[0] for z, s, *_ in spots if z == d}), x)
    else:
        for t in ("is-preprint-of", "is-replaced-by", "is-corrected-by"):
            for x in r["rel"].get(t, []):
                print("    relation", d, t, x.get("id"))

print("\n== 6. archive records, open licence or not")
OPEN = r"creativecommons|cc[ -]?by|cc[ -]?0|cc[ -]zero|public ?domain|gpl|\bmit\b|apache|bsd"
cnt = collections.Counter(); lst = []
for d in dois:
    r = rec(d)
    if not r or r["agency"] != "DataCite" or r["kind"] in ("Preprint", "JournalArticle"):
        continue
    own = (files[d].get("archive") or {}).get("license") or ((files[d].get("archive") or {}).get("metadata") or {}).get("license") or {}
    have = bool(re.search(OPEN, " ".join(r["lic"]) + str(own), re.I)); cnt[have] += 1
    if have and "figshare" in d and files[d].get("archive") and not own.get("name"):
        lst.append(d)
print("archive records", sum(cnt.values()), "| open licence in a register", cnt[True], "| silent", cnt[False], "| Figshare's own record empty while DataCite is open", len(lst))

# What the ledger itself says beside the fifteen DOIs that the page counts as "we write an open licence, the register is silent".
# Class read by eye by the second reader; the words quoted are looked up here, so a wrong quotation stops the program.
fifteen = {
    "10.17605/osf.io/9t6qu": ("another work", "The paper is CC BY 4.0."),
    "10.17605/osf.io/a32ke": ("we say none", "We found no separate dataset license on OSF."),
    "10.25921/0ysj-0c90": ("another work", "The repository's MIT licence covers contributor work."),
    "10.25921/e12p-gj65": ("we say none", "The archive names no licence."),
    "10.25921/dyh7-sb91": ("another work", "[Adrift markers]"),
    "10.25921/nbme-wn64": ("another work", "[S285A](#s285a-adrift-markers) (`AllDetections_wGPS.csv`, CC0 1.0)"),
    "10.25923/w5xx-jz73": ("another work", "[Adrift markers]"),
    "10.7289/v5c8276m": ("another work", "ERA5 daily weather, CC BY 4.0 API data."),
    "10.25921/15ey-mh50": ("we say unclear", "**Terms of the archive are unclear.**"),
    "10.25921/3xxc-dy12": ("we say unclear", "the landing page names no licence"),
    "10.25921/z787-9y54": ("open licence written", "gives the licence CC0 1"),
    "10.26179/5e6056035c01b": ("open licence written", "AcousticTrends_BlueFinLibrary"),
    "10.7266/n7-qbmn-tq98": ("open licence written", ""),
    "10.7266/n7319thr": ("open licence written", ""),
    "10.82144/55546033": ("open licence written", "provider listing states CC BY"),
}
one = " ".join(text.split())
for d, (k, q) in fifteen.items():
    assert d in dois and " ".join(q.split()) in one, (d, q)
print("\n== 7. the fifteen 'open licence written, register silent' read again:", dict(collections.Counter(k for k, _ in fifteen.values())))
for d, (k, q) in fifteen.items():
    print("    %-24s %-24s %s" % (k, d, q))
never = {"10.5061/dryad.hmgqnk9nj": "S2675A", "10.5281/zenodo.24578461": "S2675A", "10.5281/zenodo.24578475": "S2675A", "10.5281/zenodo.25462166": "S1425D", "10.5061/dryad.w9ghx3fw2": "S2408H", "10.5061/dryad.rbnzs7hb4": "S2555K"}
print("counted as 'we write an open licence', but the licence word belongs to another work, register open:", never)
a, b = 18 + len(never), 43 + len(never) + sum(k != "open licence written" for k, _ in fifteen.values())
print("records without a licence here: page 18 of 43 = %.0f%%, corrected %d of %d = %.0f%%" % (1800 / 43, a, b, 100 * a / b))

if len(sys.argv) > 5:       # a sixth word asks two public services again, about 40 requests, no name or address sent
    import random, time, urllib.request, urllib.error

    def ask(url):
        time.sleep(0.5)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "reference-check/1.0"}), timeout=40) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            return err.read().decode("utf-8", "replace")
    if sys.argv[5] == "figshare":
        print("\n== 8. Figshare's own harvest service (OAI-PMH) for the records whose licence is empty in its other interface, and two controls")
        for n in [re.search(r"figshare\.(\d+)", d).group(1) for d in lst] + ["15135932", "23435097"]:
            x = ask("https://api.figshare.com/v2/oai?verb=GetRecord&metadataPrefix=oai_datacite&identifier=oai:figshare.com:article/" + n)
            print("    ", n, re.findall(r'creativecommons[^"]*" rightsIdentifier="([^"]*)"', x) or "nothing")
    if sys.argv[5] == "doi":
        print("\n== 9. 20 DOIs drawn (seed 5) and the 2 not registered, asked again at doi.org")
        c = collections.Counter()
        for d in random.Random(5).sample([d for d in dois if rec(d)], 20) + gone:
            code = json.loads(ask("https://doi.org/api/handles/" + urllib.parse.quote(d, safe="/") + "?type=URL"))["responseCode"]
            c[code] += 1
            if code != 1:
                print("    ", d, code)
        print("    answers (1 = registered, 100 = unknown):", dict(c))
