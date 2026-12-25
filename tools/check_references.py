#!/usr/bin/env python3
"""Ask the open DOI registers whether a reference leads to the work we name.

  python3 -I tools/check_references.py 10.1098/rsos.180914        one DOI, show the record
  python3 -I tools/check_references.py --section S785M            every DOI of one ledger entry
  python3 -I tools/check_references.py --new [origin/main]        every DOI on lines this branch adds

Standard library only. At most two requests a second, no name and no address
in a request. A flag means "read this yourself", never "this is wrong":
about two in three lines of a new branch may be flagged and still be right.
"""
import argparse, html, json, re, subprocess, sys, time, unicodedata
import urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT = "reference-check/1.0"
PAUSE = 0.6
LINK = re.compile(r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(https?://(?:dx\.)?doi\.org/(10\.\d{4,9}/[^\s]+?)\)(?=[^\w/.-]|[.](?:\W|$)|-\W|$)", re.I)
BARE = re.compile(r"(?<![\w/.])(?:https?://(?:dx\.)?doi\.org/|doi:\s?)?(10\.\d{4,9}/[a-z0-9][^\s\]\[\"'<>|`)*,;]+)", re.I)
STOP = set("a an the of in on and or for to from with by at as is are be its their our into data supplementary material information dataset".split())
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
ACCESS = re.compile(r"\d{4}-\d\d-\d\d|\d{1,2}(?:\s*[–-]\s*\d{1,2})?\s+" + MONTH + r"\s+\d{4}|" + MONTH + r"\s+\d{1,2}(?:,?\s*\d{1,2})*,?\s+\d{4}")


def fold(s):
    s = html.unescape(re.sub(r"</?[a-zA-Z][^>]*>", "", s or ""))
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return s.replace("ø", "o").replace("Ø", "O").replace("ð", "d").replace("ł", "l").replace("ß", "ss").replace("æ", "ae").lower()


def words(s):
    return [w for w in re.findall(r"[a-z0-9]+", fold(s)) if w not in STOP and (len(w) > 1 or w.isdigit())]


# ---------- the ledger ----------
def blocks(text):
    """Paragraphs, list items and table rows, each with its line number and entry."""
    out, cur, start, sec = [], [], 0, "top"
    def flush():
        if cur:
            out.append((start, sec, "\n".join(cur)))
        cur.clear()
    for i, line in enumerate(text.split("\n"), 1):
        if re.match(r"#{1,4} ", line):
            flush()
            if not line.startswith("### "):
                sec = line.lstrip("# ").strip()
            out.append((i, sec, line)); continue
        if not line.strip():
            flush(); continue
        if line.startswith("|") or re.match(r"\s*(?:[-*]|\d+\.)\s", line):
            flush()
        if not cur:
            start = i
        cur.append(line)
    flush()
    return out


def places(text):
    """Every DOI of the text with the words that stand around it."""
    found = []
    for line, sec, b in blocks(text):
        marks = [(m.start(), m.end(), m.group(1), m.group(2), "link") for m in LINK.finditer(b)]
        for m in BARE.finditer(b):
            if not any(s <= m.start() < e for s, e, *_ in marks):
                marks.append((m.start(), m.end(), "", m.group(1).rstrip(".:"), "text"))
        marks.sort()
        for k, (s, e, label, doi, kind) in enumerate(marks):
            before = b[marks[k - 1][1] if k else 0:s]
            after = b[e:marks[k + 1][0] if k + 1 < len(marks) else len(b)]
            found.append(dict(doi=urllib.parse.unquote(doi).lower(), written=doi, line=line + b[:s].count("\n"), entry=sec.split()[0] if sec else "",
                              section=sec, label=" ".join(label.split()), kind=kind, block=b,
                              before=" ".join(before.split()), after=" ".join(after.split())))
    return found


# ---------- the registers ----------
_last = [0.0]
def get(url):
    wait = PAUSE - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    for attempt in range(4):
        _last[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code not in (429, 500, 502, 503, 504):
                return err.code, None
            time.sleep(5 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, ValueError, OSError):
            time.sleep(3 * (attempt + 1))
    return 0, None


def ask(doi):
    """Raw answers: which agency holds the DOI, then that agency's record."""
    q = urllib.parse.quote(doi, safe="/")
    status, ra = get("https://doi.org/doiRA/" + q)
    agency = (ra[0].get("RA") or ra[0].get("status")) if ra else "no answer %s" % status
    raw = {"doi": doi, "agency": agency, "record": None, "archive": None}
    if agency == "Crossref":
        s, j = get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe=""))
        raw["record"] = j and j.get("message"); raw["status"] = s
        part = re.match(r"(.+)\.[a-z]\d{3}$", doi)      # a table or supplement carries no title: ask for its paper
        if part and raw["record"] and raw["record"].get("type") == "component":
            raw["parent"] = (get("https://api.crossref.org/works/" + urllib.parse.quote(part.group(1), safe=""))[1] or {}).get("message")
    elif agency == "DataCite":
        s, j = get("https://api.datacite.org/dois/" + q)
        raw["record"] = j and j["data"]["attributes"]; raw["status"] = s
        m = re.search(r"figshare\.(?:c\.)?(\d+)", doi)
        if m and ".c." not in doi:
            raw["archive"] = get("https://api.figshare.com/v2/articles/" + m.group(1))[1]
        m = re.search(r"zenodo\.(\d+)", doi)
        if m:
            raw["archive"] = get("https://zenodo.org/api/records/" + m.group(1))[1]
    return raw


def licence_name(s):
    s = fold(s)
    m = re.search(r"(?:cc|creativecommons\.org/licenses|creative commons)[\s/-]*(?:attribution)?[\s/-]*(by(?:-n[cd]|-sa)*)", s.replace("by nc", "by-nc").replace("nc nd", "nc-nd").replace("nc sa", "nc-sa").replace("by sa", "by-sa").replace("by nd", "by-nd"))
    if m:
        return "CC " + m.group(1).upper()
    if re.search(r"cc[\s-]?0|cc[\s-]zero|publicdomain/zero|public domain dedication", s):
        return "CC0"
    if "attribution" in s:
        return "CC BY" + ("-NC" if "noncommercial" in s.replace("-", "") else "") + ("-ND" if "noderiv" in s.replace("-", "") else "") + ("-SA" if "sharealike" in s.replace("-", "") else "")
    if re.search(r"publicdomain/mark|public domain|u\.?s\.? government", s):
        return "public domain"
    for k, v in (("gpl", "GPL"), ("mit", "MIT"), ("apache", "Apache"), ("bsd", "BSD"), ("open data commons|odc-", "ODC")):
        if re.search(r"\b(?:%s)" % k, s):
            return v
    return ""


def record(raw):
    """The few fields we compare, in one shape for both registers."""
    r, a = raw.get("record"), raw.get("archive")
    out = dict(agency=raw["agency"], found=bool(r), titles=[], authors=[], years=[], journal="", volume="", page="",
               type="", licences=[], notices=[], newer="", version="", text="")
    if not r:
        return out
    if raw.get("parent"):
        r = dict(raw["parent"], type="part of a paper")
    if raw["agency"] == "Crossref":
        t = (r.get("title") or [""])[0]
        out["titles"] = [x for x in [t, t + " " + " ".join(r.get("subtitle") or [])] + (r.get("original-title") or []) if x.strip()]
        out["authors"] = [p.get("family") or p.get("name") or "" for p in r.get("author") or r.get("editor") or []]
        for k in ("issued", "published-print", "published-online", "published", "posted", "created", "content-created"):
            d = (r.get(k) or {}).get("date-parts") or [[None]]
            if d[0] and d[0][0] and k != "created":
                out["years"].append(d[0][0])
        out.update(journal=" ".join(r.get("container-title") or []), volume=r.get("volume") or "", type=r.get("type") or "",
                   page=r.get("page") or r.get("article-number") or "")
        out["licences"] = sorted({licence_name(x["URL"]) or "publisher's own: " + x["URL"] for x in r.get("license") or []})
        out["notices"] = sorted({"%s %s" % (u.get("type"), u.get("DOI")) for u in r.get("updated-by") or []})
        rel = r.get("relation") or {}
        out["newer"] = " ".join("%s %s" % (k, x.get("id")) for k in ("is-preprint-of", "has-version", "is-replaced-by") for x in rel.get(k, []))
    else:
        out["titles"] = [t["title"] for t in r.get("titles") or [] if t.get("title")]
        out["authors"] = [p.get("familyName") or (p.get("name") or "").split(",")[0] for p in (r.get("creators") or []) + (r.get("contributors") or [])]
        out["years"] = [r.get("publicationYear")] + [int(m.group()) for d in r.get("dates") or [] if d.get("dateType") in ("Issued", "Available", "Created", "Submitted", "Updated") for m in [re.match(r"\d{4}", str(d.get("date")))] if m]
        out["type"] = (r.get("types") or {}).get("resourceTypeGeneral") or ""
        out["licences"] = sorted({licence_name(" ".join(str(x.get(k) or "") for k in ("rights", "rightsUri", "rightsIdentifier"))) or str(x.get("rights") or x.get("rightsUri"))[:80] for x in r.get("rightsList") or [] if "info:eu-repo" not in str(x)})
        out["version"] = str(r.get("version") or "")
        out["newer"] = " ".join("%s %s" % (x.get("relationType"), x.get("relatedIdentifier")) for x in r.get("relatedIdentifiers") or [] if x.get("relationType") in ("IsPreviousVersionOf", "IsObsoletedBy"))
        out["text"] = " ".join(str(d.get("description") or "") for d in r.get("descriptions") or [])
    if a:
        lic = a.get("license") or (a.get("metadata") or {}).get("license") or {}
        out["archive_licence"] = licence_name(str(lic.get("name") or lic.get("id") or "")) or str(lic.get("name") or lic.get("id") or "")
        if "version" in a:
            out["archive_version"] = str(a["version"])
    out["years"] = sorted({int(y) for y in out["years"] if y})
    return out


# ---------- the comparison ----------
def holds(title, text, need=0.8):
    t = set(words(title)); w = set(words(text))
    return bool(t) and len(t & w) / len(t) >= need


def surnames(rec):
    return [words(a)[-1] for a in rec["authors"] if words(a)]


def compare(p, rec, section_text=""):
    """Class of one place: right, detail, by-name, by-entry, other, nowhere, nothing-named."""
    if not rec["found"]:
        return ("nowhere" if "not exist" in str(rec["agency"]).lower() or "invalid" in str(rec["agency"]).lower() or rec["agency"] in ("Crossref", "DataCite") else "no-answer"), []
    label, before, after = p["label"], p["before"], p["after"]
    titled = len(words(label)) >= 4 and "10." not in label
    near = " ".join((before[-400:], label, after[:250]))
    # the title: in the link itself; else in the words before it
    where = label if titled else before + " " + label
    title = any(holds(t, where) for t in rec["titles"])
    if titled and rec["titles"]:
        lw = set(words(label)); share = max(len(lw & set(words(t))) / len(lw) for t in rec["titles"] + [" ".join(rec["titles"])])
        # a short register title must not swallow a longer, different one; a title cut short by us is still that title
        title = (title and share >= 0.6) or (len(lw) >= 4 and share == 1)
    if title and min(len(set(words(t))) for t in rec["titles"]) <= 2 and not titled:
        title = any(s in words(near) for s in surnames(rec)) or len(words(rec["titles"][0])) == 2
    years = {int(y) for y in re.findall(r"\b(?:19|20)\d\d\b", ACCESS.sub(" ", near))}
    names = surnames(rec); nearw = set(words(near))
    author = bool(names) and names[0] in nearw
    year = bool(years & set(rec["years"]))
    detail = []
    if years and not year:
        detail.append("year %s, register %s" % ("/".join(map(str, sorted(years))), "/".join(map(str, rec["years"]))))
    bold = [b for b in re.findall(r"\*\*(.+?)\*\*", before) if re.search(r",| and | & ", b) and not re.search(r"[.:]$", b)]
    if bold and names and rec["authors"]:
        said = [words(x)[-1] for x in re.split(r",| and | & |;", re.sub(r"\(.*?\)|et al\.?|and colleagues|and others", "", bold[-1])) if words(x) and x.strip()[:1].isupper()]
        known = set(words(" ".join(rec["authors"]))) | {"".join(words(a)) for a in rec["authors"]}
        miss = [x for x in said if x not in known]
        if said and miss:
            detail.append("names not in the register: " + ", ".join(miss[:6]))
        elif said and names[0] not in said:
            detail.append("first author in the register: " + names[0])
    m = re.search(r"(?<![\d.])(\d{1,4})\s*(?:\(([^()]{1,12})\))?\s*[:,]\s*(?:pp?\.\s*)?([A-Za-z]?\d{1,7})\s*[–-]\s*([A-Za-z]?\d{1,7})", re.sub(r"\*", "", after[:220]))
    if m and rec["volume"] and rec["page"]:
        if m.group(1) != rec["volume"]:
            detail.append("volume %s, register %s" % (m.group(1), rec["volume"]))
        first = re.split(r"[–-]", rec["page"])[0]
        if fold(m.group(3)).lstrip("0") != fold(first).lstrip("0"):
            detail.append("first page %s, register %s" % (m.group(3), first))
    inlabel = BARE.search(label)
    if inlabel and inlabel.group(1).lower().rstrip(".") != p["doi"]:
        detail.append("the text says %s" % inlabel.group(1))
    if title:
        return ("detail" if detail else "right"), detail
    if author and (year or not years):
        return "by-name", [d for d in detail if not d.startswith("year")]
    named = titled or bool(bold) or bool(re.search(r"[A-Z][\w’'-]+[^.;]{0,60}\(?(?:19|20)\d\d\)?", ACCESS.sub(" ", (before[-120:] + " " + label))))
    if section_text and any(holds(t, section_text, 0.9) and len(set(words(t))) >= 4 for t in rec["titles"]):
        return ("title-elsewhere" if named else "by-entry"), detail
    if named:
        return "other", detail
    return "nothing-named", detail


SAID = [("none", r"\bno (?:\w+ ){0,3}(?:licen[cs]e|terms)|licen[cs]e(?: is| was)?(?: not| un)\s?(?:stated|clear|given|found)|(?:licen[cs]e|terms)[^.;]{0,30}(?:not stated|unclear|unstated|none stated|not given)|without (?:a |an )?licen[cs]e|none stated"),
        ("publisher", r"publisher(?:['’]s)? (?:\w+ )?(?:terms|copyright|page)|copyright|©|all rights reserved")]


def said_licences(text):
    t = fold(re.sub(r"https?://(?!creativecommons)\S+", " ", text)); out = []
    for m in re.finditer(r"cc[\s-]?by(?:[\s-](?:nc|nd|sa)\b)*|creativecommons\.org/licenses/by[a-z-]*|cc[\s-]?0|cc[\s-]zero|publicdomain/zero|publicdomain/mark|public domain|\bgpl\S*|\bmit licen[cs]e|\bapache\b|open data commons|odc-\w+", t):
        n = licence_name(re.sub(r"cc[\s-]?by", "cc by", m.group()).replace(" nc", "-nc").replace(" nd", "-nd").replace(" sa", "-sa"))
        out.append((m.start(), n))
    for n, pat in SAID:
        out += [(m.start(), n) for m in re.finditer(pat, t)]
    return [n for _, n in sorted(out) if n]


def show(p, rec, cls, detail):
    print("\nline %s, %s  %s\n  we write: %s" % (p.get("line", "-"), p.get("entry", "-"), p["doi"], (p["before"][-160:] + " [" + p["label"] + "] " + p["after"][:120]).strip()))
    if rec["found"]:
        print("  register: %s (%s) %s. %s %s %s" % (", ".join(rec["authors"][:4]) + (" and others" if len(rec["authors"]) > 4 else ""), "/".join(map(str, rec["years"])), html.unescape(rec["titles"][0] if rec["titles"] else "no title"), rec["journal"], rec["volume"], rec["page"]))
        print("  licence:  %s%s" % (", ".join(rec["licences"]) or "none in the register", "; the archive says " + rec["archive_licence"] if rec.get("archive_licence") else ""))
        said = said_licences(p["label"] + " " + p["after"])
        if said:
            print("  we say:   " + ", ".join(dict.fromkeys({"none": "no licence", "publisher": "publisher's terms"}.get(x, x) for x in said)))
    if rec["notices"]:
        print("  NOTICE:   " + "; ".join(rec["notices"]))
    if rec["newer"]:
        print("  versions: " + rec["newer"][:200])
    if cls:
        print("  result:   " + cls + ("  (" + "; ".join(detail) + ")" if detail else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("doi", nargs="*"); ap.add_argument("--section"); ap.add_argument("--new", nargs="?", const="origin/main")
    a = ap.parse_args(); cache = {}; flags = 0
    def rec_of(d):
        if d not in cache:
            cache[d] = record(ask(d))
        return cache[d]
    for d in a.doi:
        d = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s?)", "", d).lower(); r = rec_of(d)
        show(dict(doi=d, before="", label="", after=""), r, "" if r["found"] else "nowhere: " + str(r["agency"]), [])
    if a.section or a.new:
        text = (ROOT / "SOURCES.md").read_text(encoding="utf-8"); ps = places(text)
        if a.section:
            if a.section.lower() not in {s.split()[0].lower() for _, s, _ in blocks(text) if s.split()}:
                ap.error("SOURCES.md has no entry %s" % a.section)
            ps = [p for p in ps if p["entry"].lower() == a.section.lower()]
        else:
            diff = subprocess.run(["git", "diff", "-U0", a.new + "...HEAD", "--", "SOURCES.md"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
            added = set()
            for m in re.finditer(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", diff, re.M):
                added |= set(range(int(m.group(1)), int(m.group(1)) + int(m.group(2) or 1)))
            ps = [p for p in ps if p["line"] in added]
        whole = {"Use log": ""}
        for _, sec, b in blocks(text):
            if sec != "Use log":
                whole[sec] = whole.get(sec, "") + "\n" + b
        for p in ps:
            r = rec_of(p["doi"]); c, det = compare(p, r, whole.get(p["section"], ""))
            flags += c not in ("right", "by-name") or bool(r["notices"]); show(p, r, c, det)
        print("\n%d places, %d to read by hand" % (len(ps), flags))
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
