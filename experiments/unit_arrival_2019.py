"""T-1093 transfer check on 2019-20: structure-only feasibility audit (no cue, no outcome).

Question: does the frozen T-1093 rule (experiments/unit_arrival.py, plan 44f78c93) show any gain on
the Dominica dates of 2019-20 in the S28V coda catalogue (Vachon et al. 2022)? Before any cue value
is computed, this script counts how many 2019-20 dates could qualify under the frozen T-1093
eligibility rules and compares that with T-1093's frozen minimum sample. It never reads the
next-day presence row and never computes a coda-type share.

Standard library only. The .xlsx workbook is read as a zip of XML. Inputs are passed as paths and
checked against pinned SHA-256:

  S28V rsos211737_si_002.xlsx  0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8
       https://ndownloader.figshare.com/files/35056751  (figshare 10.6084/m9.figshare.19732274.v1)
  S120 Unit_presence_absence.csv  e51b2361abfebf0857cee7e579634df2d68068fe67d6e52c778bc6ec3283a664
  S01  DominicaCodas.csv          53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45

  python3 -I experiments/unit_arrival_2019.py --workbook W.xlsx --presence P.csv --codas C.csv

Imported unchanged from experiments/unit_arrival.py: SHA (S120, S01), N_DAYS, MIN_CODAS, IDENTITY,
read_presence, read_codas, sha256. The minimum sample (25 scored dates, >= 5 of each outcome) is
the one hard-coded in unit_arrival.verdict().
"""
import argparse, collections, datetime as dt, os, re, sys, zipfile
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unit_arrival as T  # noqa: E402  (frozen T-1093 scorer; only constants and readers used)

SHA_WORKBOOK = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
YEARS = (2019, 2020)
MIN_DATES = 25        # unit_arrival.verdict(): reserved >= 25 dates
MIN_EACH = 5          # ... with >= 5 dates of each outcome
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RNS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


# ---------- xlsx (zip of XML) ----------
def _xml(z, name):
    raw = z.read(name)
    if b"<!DOCTYPE" in raw[:4096] or b"<!ENTITY" in raw[:4096]:
        sys.exit(f"refusing {name}: DOCTYPE/ENTITY in workbook XML")
    return raw


def sheet_names(path):
    with zipfile.ZipFile(path) as z:
        return [s.get("name") for s in ET.fromstring(_xml(z, "xl/workbook.xml")).iter(NS + "sheet")]


def read_sheet(path, name):
    """Return the sheet as a list of rows (lists of strings, blanks as '')."""
    with zipfile.ZipFile(path) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            ss = ["".join(t.text or "" for t in si.iter(NS + "t"))
                  for si in ET.fromstring(_xml(z, "xl/sharedStrings.xml")).iter(NS + "si")]
        rmap = {r.get("Id"): r.get("Target")
                for r in ET.fromstring(_xml(z, "xl/_rels/workbook.xml.rels"))}
        sheet = next(s for s in ET.fromstring(_xml(z, "xl/workbook.xml")).iter(NS + "sheet")
                     if s.get("name") == name)
        target = "xl/" + rmap[sheet.get(RNS + "id")]
        with z.open(target) as f:
            head = f.read(4096)
        if b"<!DOCTYPE" in head or b"<!ENTITY" in head:
            sys.exit(f"refusing {target}: DOCTYPE/ENTITY")
        rows = []
        with z.open(target) as f:
            for _, el in ET.iterparse(f):
                if el.tag != NS + "row":
                    continue
                r = {}
                for c in el.iter(NS + "c"):
                    col = 0
                    for ch in re.match(r"[A-Z]+", c.get("r")).group(0):
                        col = col * 26 + ord(ch) - 64
                    v = c.find(NS + "v")
                    if c.get("t") == "s":
                        val = ss[int(v.text)]
                    elif c.get("t") == "inlineStr":
                        val = "".join(x.text or "" for x in c.iter(NS + "t"))
                    else:
                        val = v.text if v is not None and v.text else ""
                    r[col - 1] = val
                rows.append([r.get(i, "") for i in range(max(r) + 1 if r else 0)])
                el.clear()
    return rows


# ---------- audit ----------
def to_log_units(fv):
    """FVUnit label -> set of presence-log letters, or None if it names no single log unit set.
    'F-U' is read as {F, U} (the log's merged F&U column, as in T-1093). Numbered groups and UNK
    are not log units."""
    parts = fv.split("-")
    if fv == "UNK" or any(not p.isalpha() for p in parts):
        return None
    return set(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workbook", required=True, help="S28V rsos211737_si_002.xlsx")
    ap.add_argument("--presence", required=True)
    ap.add_argument("--codas", required=True)
    a = ap.parse_args()
    for k, path, want in (("workbook", a.workbook, SHA_WORKBOOK),
                          ("presence", a.presence, T.SHA["presence"]),
                          ("codas", a.codas, T.SHA["codas"])):
        h = T.sha256(path)
        print(f"{k} sha256 {h} {'OK' if h == want else 'MISMATCH'}")
        if h != want:
            sys.exit(2)

    print("\n== S28V workbook structure ==")
    for s in sheet_names(a.workbook):
        print(f"  sheet {s!r}")
    rows = read_sheet(a.workbook, "FULL")
    H = rows[0]
    R = [dict(zip(H, r + [""] * (len(H) - len(r)))) for r in rows[1:]]
    print(f"FULL: {len(R)} rows, {len(H)} columns: {', '.join(H[:14])}, ICI1..ICI{len(H) - 14}")

    def date(r):
        return dt.date(int(r["Year"]), int(r["Month"]), int(r["Day"]))

    late = [r for r in R if int(r["Year"]) in YEARS]
    print(f"2019-20 rows: {len(late)}; by LocName: "
          + ", ".join(f"{k} {v}" for k, v in collections.Counter(r["LocName"] for r in late).most_common()))
    dom = [r for r in late if r["LocName"] == "DOM"]
    print(f"2019-20 Dominica (DOM) rows: {len(dom)} on {len({date(r) for r in dom})} dates "
          f"(2019: {len({date(r) for r in dom if r['Year'] == '2019'})}, "
          f"2020: {len({date(r) for r in dom if r['Year'] == '2020'})})")
    for c in ("FVUnit", "SGUnit", "THUnit"):
        print(f"  {c}: " + ", ".join(f"{k or '(blank)'} {v}"
                                     for k, v in collections.Counter(r[c] for r in dom).most_common()))

    # overlap with S01 by date
    s01, clan = T.read_codas(a.codas)
    s01_dates = set(s01)
    dom_all = {date(r) for r in R if r["LocName"] == "DOM"}
    early = {d for d in dom_all if 2005 <= d.year <= 2016}
    print(f"\nS01 dates {len(s01_dates)} ({min(s01_dates)} .. {max(s01_dates)}). S28V DOM dates 2005-2016: "
          f"{len(early)}, of which in S01: {len(early & s01_dates)}. S28V DOM dates before 2005: "
          f"{sum(d.year < 2005 for d in dom_all)}. S28V 2019-20 DOM dates in S01: "
          f"{len({date(r) for r in dom} & s01_dates)}")

    # S01 history of each log unit (classified codas, i.e. CodaType not -NOISE); no shares computed
    hist = collections.Counter()
    for d in s01:
        for u, (n, _k) in s01[d].items():
            hist[u] += n

    pres = T.read_presence(a.presence)
    days = sorted(pres)
    print(f"presence rows: 2019 {sum(d.year == 2019 for d in days)}, 2020 {sum(d.year == 2020 for d in days)}")

    # per date, frozen T-1093 eligibility (structure only)
    by_date = collections.defaultdict(collections.Counter)
    five = collections.Counter()
    for r in dom:
        by_date[date(r)][r["FVUnit"]] += 1
        five[(date(r), r["FVUnit"])] += r["NumClicks"] == "5"
    funnel = collections.Counter()
    print("\nper date (no outcome shown): date | FVUnit codas (5-click) | log row | days to next row | "
          "log units | caller logged that day | S01 earlier classified codas | status")
    eligible = []
    for d in sorted(by_date):
        labs = by_date[d]
        nxt = next((x for x in days if x > d), None)
        gap = (nxt - d).days if nxt else None
        units = set()
        bad_label = False
        for fv in labs:
            u = to_log_units(fv)
            if u is None:
                bad_label = True
            else:
                units |= u
        hist_n = {u: hist.get(u, 0) for u in sorted(units)}
        ec1 = all(clan.get(u) in T.IDENTITY for u in units)
        if d not in pres:
            status = "no presence row"
        elif gap is None or gap > T.N_DAYS:
            status = f"next row > {T.N_DAYS} days"
        elif bad_label or not units:
            status = "no log unit label (UNK or numbered group)"
        elif not ec1:
            status = "unit not EC1 in S01 / no S01 history"
        elif sum(hist_n.values()) < T.MIN_CODAS:
            status = "no earlier codas"
        elif sum(labs.values()) < T.MIN_CODAS:
            status = f"< {T.MIN_CODAS} codas that day"
        else:
            status = "could qualify"
            eligible.append(d)
        funnel[status] += 1
        lab = " ".join(f"{k} {v} ({five[(d, k)]})" for k, v in sorted(labs.items()))
        logged = "-" if d not in pres or not units else ("yes" if units & pres[d] else "no")
        print(f"  {d} | {lab:22s} | {'yes' if d in pres else 'no ':3s} | {str(gap):>4s} | "
              f"{'+'.join(sorted(units)) or '-':5s} | {logged:3s} | "
              f"{' '.join(f'{u}:{n}' for u, n in hist_n.items()) or '-':12s} | {status}")
    print("\nfunnel (2019-20 Dominica dates): " + "; ".join(f"{k}: {v}" for k, v in funnel.items()))
    print(f"dates that could qualify under the frozen T-1093 rule: {len(eligible)} "
          f"({', '.join(str(d) for d in eligible)})")
    print(f"of these on 2019-04-13 .. 2019-05-04 (one 22-day field period): "
          f"{sum(dt.date(2019, 4, 13) <= d <= dt.date(2019, 5, 4) for d in eligible)}")
    no_fu = [d for d in eligible if all(to_log_units(k) != {"F", "U"} for k in by_date[d])]
    print(f"  without joint F-U labels (codas cannot be split between F and U): {len(no_fu)}")
    joinable = [d for d in by_date if d in pres and
                (lambda n: n is not None and (n - d).days <= T.N_DAYS)(next((x for x in days if x > d), None))]
    print(f"  upper bound, any label (UNK read from the log, L allowed without history): {len(joinable)}")
    extra = sorted({date(r) for r in R if r["LocName"] == "DOM" and 2017 <= int(r["Year"]) <= 2018})
    extra_j = [d for d in extra if d in pres and
               (lambda n: n is not None and (n - d).days <= T.N_DAYS)(next((x for x in days if x > d), None))]
    print(f"  context only, outside this check: S28V DOM dates 2017-18: {len(extra)}, with a log row and "
          f"next row <= {T.N_DAYS} days: {len(extra_j)} (labels not checked)")
    print(f"frozen T-1093 minimum: {MIN_DATES} scored dates with >= {MIN_EACH} of each outcome")
    if len(eligible) < MIN_DATES:
        print(f"\nVERDICT: INCONCLUSIVE - underpowered by construction ({len(eligible)} < {MIN_DATES} "
              f"possible dates). Not scored: no cue and no outcome computed.")
    else:
        print("\nminimum reachable: proceed to a frozen plan before computing any cue")


if __name__ == "__main__":
    main()
