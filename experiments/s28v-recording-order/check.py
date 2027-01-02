"""Order of recordings in the 2018 to 2020 rows of S28V, sheet FULL.

Usage: python3 -I check.py <path to rsos211737_si_002.xlsx>
Standard library only. Follows plan.md in this folder.
"""
import sys, zipfile, re, hashlib, datetime, collections
import xml.etree.ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"


def read_sheet(path, name):
    z = zipfile.ZipFile(path)
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    target = [("xl/" + rels[s.get(RID)]) for s in wb.iter(NS + "sheet") if s.get("name") == name][0]
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si"):
            shared.append("".join(t.text or "" for t in si.iter(NS + "t")))
    rows = []
    with z.open(target) as f:
        for _, el in ET.iterparse(f):
            if el.tag != NS + "row":
                continue
            row = {}
            for c in el.iter(NS + "c"):
                letters = re.match(r"[A-Z]+", c.get("r")).group(0)
                i = 0
                for ch in letters:
                    i = i * 26 + ord(ch) - 64
                v = c.find(NS + "v")
                if c.get("t") == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter(NS + "t"))
                elif v is None:
                    val = ""
                elif c.get("t") == "s":
                    val = shared[int(v.text)]
                else:
                    val = v.text
                row[i - 1] = val
            rows.append(row)
            el.clear()
    head = rows[0]
    names = [head[i] for i in sorted(head)]
    return [{names[i]: r.get(i, "") for i in range(len(names))} for r in rows[1:]]


def name_time(rec):
    m = re.fullmatch(r"ST_(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)", rec)
    if m:
        y, mo, d, h, mi, s = map(int, m.groups())
        return datetime.datetime(2000 + y, mo, d, h, mi, s)
    m = re.fullmatch(r"(\d{4})(\d\d)(\d\d)_(\d\d)(\d\d)_codas", rec)
    if m:
        y, mo, d, h, mi = map(int, m.groups())
        return datetime.datetime(y, mo, d, h, mi)
    if WIDE:
        # Added after the first run: three more forms seen among the names.
        m = re.match(r"DSWP\d\d_(\d{4})(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)_", rec)
        if m:
            return datetime.datetime(*map(int, m.groups()))
        m = re.fullmatch(r"(\d{4})(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)_codas", rec)
        if m:
            return datetime.datetime(*map(int, m.groups()))
        m = re.fullmatch(r"(\d{4})(\d\d)(\d\d)_(\d\d)(\d\d)[AB]_codas", rec)
        if m:
            return datetime.datetime(*map(int, m.groups()))
    return None


WIDE = False


def report(groups, label):
    print(f"\n== {label}: {len(groups)} groups, {sum(len(g) for g in groups.values())} rows")
    split_recs = 0; n_recs = 0; changes = 0; back = 0; same = 0; untimed_changes = 0
    back_groups = []; split_groups = []; multi = 0
    pairs = 0; cross = 0; gaps = []; key_falls = 0; key_pairs = 0; key_fall_groups = set()
    for g, rows in groups.items():
        recs = [r["REC"] for r in rows]
        blocks = [recs[0]]
        for a in recs[1:]:
            if a != blocks[-1]:
                blocks.append(a)
        distinct = len(set(recs)); n_recs += distinct
        if distinct > 1:
            multi += 1
        extra = len(blocks) - distinct
        if extra:
            split_recs += sum(1 for r in set(recs) if blocks.count(r) > 1); split_groups.append((g, len(rows), distinct, len(blocks)))
        gb = 0
        for a, b in zip(blocks, blocks[1:]):
            ta, tb = name_time(a), name_time(b)
            if ta is None or tb is None:
                untimed_changes += 1; continue
            changes += 1
            if tb < ta:
                back += 1; gb += 1
            elif tb == ta:
                same += 1
        if gb:
            back_groups.append((g, len(rows), distinct, gb))
        for a, b in zip(rows, rows[1:]):
            pairs += 1
            if a["REC"] != b["REC"]:
                cross += 1
                ta, tb = name_time(a["REC"]), name_time(b["REC"])
                if ta and tb:
                    gaps.append((tb - ta).total_seconds() / 60)
            try:
                ka, kb = float(a["coda#"]), float(b["coda#"]); key_pairs += 1
                if kb < ka:
                    key_falls += 1; key_fall_groups.add(g)
            except ValueError:
                pass
    print(f"recordings: {n_recs}; groups with two or more recordings: {multi}")
    print(f"Q2 recordings split into more than one block: {split_recs}, in {len(split_groups)} groups")
    for x in split_groups[:40]:
        print("   split:", x[0], "rows", x[1], "recordings", x[2], "blocks", x[3])
    print(f"Q3 changes of recording between two timed names: {changes}; later {changes - back - same}, same time {same}, earlier {back}; changes with an untimed name: {untimed_changes}")
    print(f"Q3 groups with a step back: {len(back_groups)}, rows in them {sum(x[1] for x in back_groups)}")
    for x in back_groups[:60]:
        print("   back:", x[0], "rows", x[1], "recordings", x[2], "steps back", x[3])
    if WIDE:
        for g, rows in groups.items():
            if g in {x[0] for x in back_groups}:
                recs = [r["REC"] for r in rows]; bl = [[recs[0], 1]]
                for r in recs[1:]:
                    if r == bl[-1][0]:
                        bl[-1][1] += 1
                    else:
                        bl.append([r, 1])
                print("   blocks of", g, ":", "; ".join(f"{n} x {k}" for k, n in bl))
    gs = sorted(gaps)
    import statistics
    qs = statistics.quantiles(gs, n=4, method="inclusive") if len(gs) > 1 else [float("nan")] * 3
    def q(p):
        return qs[{.25: 0, .5: 1, .75: 2}[p]]
    print(f"Q4 neighbouring rows: {pairs}; in two recordings: {cross} ({100 * cross / max(pairs, 1):.1f}%)")
    print(f"Q4 minutes between the two starts (timed names, {len(gs)} pairs): median {q(.5):.1f}, quartiles {q(.25):.1f} to {q(.75):.1f}, min {gs[0] if gs else float('nan'):.1f}, max {gs[-1] if gs else float('nan'):.1f}")
    print(f"Q5 neighbouring keys: {key_pairs}; falls of coda#: {key_falls}, in {len(key_fall_groups)} groups")
    if WIDE:
        # Added after the first run: rows whose recording starts earlier than a recording listed above them.
        late = 0; per = []
        for g, rows in groups.items():
            top = None; n = 0
            for r in rows:
                t = name_time(r["REC"])
                if t is None:
                    continue
                if top is not None and t < top:
                    n += 1
                if top is None or t > top:
                    top = t
            if n:
                per.append((g, len(rows), n)); late += n
        print(f"Added: rows listed after a recording that starts later: {late} of {sum(len(v) for v in groups.values())}, in {len(per)} groups")
        for x in per:
            print("   ", x[0], "rows", x[1], "of them after a later recording", x[2])


def main():
    path = sys.argv[1]
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("sha256", digest, "OK" if digest == SHA else "MISMATCH")
    assert digest == SHA
    rows = [r for r in read_sheet(path, "FULL")]
    print("rows in FULL:", len(rows))
    run(rows, "AS PLANNED: two forms of name")
    global WIDE
    WIDE = True
    run(rows, "ADDED AFTER THE FIRST RUN: five forms of name")


def run(rows, title):
    print("\n" + "#" * 8, title)
    sel = [r for r in rows if r["Year"] in ("2018", "2019", "2020")]
    print("rows of 2018 to 2020:", len(sel), dict(collections.Counter(r["Year"] for r in sel)))
    # Q1 names
    recs = collections.Counter(r["REC"] for r in sel)
    timed = {k for k in recs if name_time(k)}
    print(f"\nQ1 recording names: {len(recs)}; read as a time: {len(timed)} ({sum(recs[k] for k in timed)} rows); other: {len(recs) - len(timed)} ({sum(recs[k] for k in recs if k not in timed)} rows)")
    forms = collections.Counter()
    for k in recs:
        if k not in timed:
            forms[re.sub(r"\d", "9", k)] += recs[k]
    for f, n in forms.most_common(15):
        print("   other form:", f, "rows", n)
    mism = collections.Counter()
    for r in sel:
        t = name_time(r["REC"])
        if t and (t.year, t.month, t.day) != (int(r["Year"]), int(r["Month"]), int(r["Day"])):
            mism[(r["REC"], r["LocName"], r["Year"], r["Month"], r["Day"])] += 1
    print(f"Q1 rows whose name gives another date than Year, Month, Day: {sum(mism.values())} in {len(mism)} recording-dates")
    for k, n in list(mism.items())[:25]:
        print("   ", k, "rows", n)
    groups = collections.OrderedDict()
    for r in sel:
        groups.setdefault((r["LocName"], r["Year"], r["Month"], r["Day"]), []).append(r)
    # are groups themselves contiguous in the sheet?
    seq = [(r["LocName"], r["Year"], r["Month"], r["Day"]) for r in sel]
    blocks = 1 + sum(1 for a, b in zip(seq, seq[1:]) if a != b)
    print(f"\ngroups (place and date): {len(groups)}; blocks of one group in the sheet: {blocks}")
    report(groups, "all groups")
    report(collections.OrderedDict((g, v) for g, v in groups.items() if len(v) >= 20), "groups with 20 rows or more")


main()
