"""Four merged studies of ours again, without the faults that others found since. Rules: plan.md beside this file.

python3 -I faults.py PHOTOGRAPHS S19A CLALL DIVES DEPLOYMENTS          every run, a table. Needs numpy, two minutes
python3 -I faults.py review PHOTOGRAPHS S19A CLALL DIVES DEPLOYMENTS   checks added after review, see README.md. Two minutes
python3 -I faults.py run late+two PROGRAM ARGUMENTS ...                 one published program on derived tables, its whole output
python3 -I faults.py derive late+two FOLDER SOURCE ...                  the derived tables alone, written to a folder
Every source is checked by its SHA-256 before a row is changed. The mends are written to new files, the derived tables, each with
its own SHA-256, and the published programs read those. The programs are not changed, with one exception: two of them ask for the
checksum of an original table. For a derived table a copy is run that asks for the checksum of the derived one, see ready().
"""
import csv, hashlib, html, io, os, re, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor

E = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BOOK = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
SOURCES = {BOOK: "photographs", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856": "codas",
           "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2": "clicks",
           "0b0cc639d2a9dccf965b1536e9c64f4a338645a966128b54476b2ae7e0f00e6a": "dives",
           "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee": "deployments"}      # in the order of the arguments
PAIRS = {"sw119b": ("sw119a", 1870), "sw090b": ("sw090a", 1450), "sw091b": ("sw091a", 2000)}      # second tag: first tag, seconds between their starts
SKIP = {"091a": (6432, 11.23), "078c": (16346, 13)}                                               # the record skips so many seconds here
UNKNOWN = {"quiet106": ("106b", 17197), "quiet119": ("119a", 31202)}                              # added in review: dives beside a companion's dive without a listed click
NEEDS = {"late": "codas", "two": "codas", "skip": "dives", "clicks": "dives", "dives": "dives", "span": "dives", "clusters": "photographs", "night": "photographs", **dict.fromkeys(UNKNOWN, "dives")}
own = lambda r: r["Focal"] not in ("", "0", "0.0")


def source(path):
    """Name and content of a source. Any file but the five that the studies used stops the run."""
    with open(path, "rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest(); name = SOURCES.get(digest); f.seek(0); data = f.read() if name and name != "clicks" else b""
    if not name or data and hashlib.sha256(data).hexdigest() != digest:
        sys.exit(f"{path} is not a source of these studies. Its SHA-256 is {digest}. Nothing was mended or run")
    return name, data


def on_both(rows_):
    """(tag, time) of the codas that are credited to the wearer on both tags of a pair."""
    rows, out = {}, set()
    for r in rows_:
        if own(r):
            rows.setdefault(r["Tag"], []).append((float(r["TsTo"]), r["nClicks"], [float(r[f"ICI{i}"] or 0) for i in range(1, 41)], r["TsTo"]))
    for b, (a, g) in PAIRS.items():
        for s, n, x, k in rows[a]:
            for t, m, y, q in rows[b]:
                if n == m and abs(s - t - g) < 1 and max(abs(u - v) for u, v in zip(x, y)) <= .002:
                    out |= {(a, k), (b, q)}
    return out


def table(name, kinds, skip, clock, data):
    """A derived copy of one of the three CSV tables, rows left out, rows changed."""
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")); names = rows.fieldnames; rows = list(rows)
    both = on_both(rows) if name == "codas" and "two" in kinds else set(); out = io.StringIO(newline=""); n = [0, 0]

    def later(tag, v):
        at, by = skip.get(tag, (1e9, 0)); by = (by if float(v) > at else 0) + clock.get(tag, 0); return str(float(v) + by) if by else v

    def one(r):
        """The row as the programs should read it, None if it is left out."""
        if name == "codas":
            if ("late" in kinds and r["Tag"] == "sw106a" and float(r["TsTo"]) > 30625) or (r["Tag"], r["TsTo"]) in both:
                return None
            return {**r, "TsTo": later(r["Tag"][2:], r["TsTo"])} if "skip" in kinds else r
        t = r["tag"].split("_")[1]; moved = "skip" in kinds or ("clicks" in kinds and t == "091a")
        if name == "dives":
            a, b = float(r["start_s"]), float(r["end_s"])
            if ("dives" in kinds and t == "119a" and a in (14864, 18252)) or ("clicks" in kinds and t == "078c" and (a if "span" in kinds else b) > 16346):
                return None
            if any(k in kinds and (t, a) == q for k, q in UNKNOWN.items()):
                return None
            return {**r, "start_s": later(t, r["start_s"]), "end_s": later(t, r["end_s"])} if moved else r
        if "clicks" in kinds and t == "078c":
            return {**r, "off_whale_s": "16346"}
        return {**r, "on_whale_s": later(t, r["on_whale_s"]), "off_whale_s": later(t, r["off_whale_s"])} if moved else r
    w = csv.DictWriter(out, names, lineterminator="\n"); w.writeheader()
    for r in rows:
        q = one(r); n[0] += q is None; n[1] += q is not None and q != r
        if q is not None:
            w.writerow(q)
    return out.getvalue().encode(), f"{n[0]} rows left out, {n[1]} with another time", sum(n)


def workbook(kinds, data):
    """A derived copy of the photographs, with the clusters of 5 March 2010 told apart and without the photographs at night of 10 April 2016."""
    z = zipfile.ZipFile(io.BytesIO(data)); n = [0, 0]; texts = z.read("xl/sharedStrings.xml").decode()
    words = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", s))) for s in re.findall(r"<si>(.*?)</si>", texts, re.S)]
    page = z.read("xl/worksheets/sheet1.xml").decode(); rows = list(re.finditer(r"<row[^>]*?>.*?</row>", page, re.S))
    cells = lambda row: {c: (words[int(v)] if 't="s"' in a else v) for c, a, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?[^/]|)>(?:(?!</c>).)*?<v>([^<]*)</v>', row, re.S)}
    col = {v: k for k, v in cells(rows[0].group()).items()}

    def one(m):
        row = m.group(); q = cells(row); t = q.get(col["DateTime"], "")
        if not re.fullmatch(r"[\d.E+-]+", t):
            return row
        d, s = divmod(round(float(t) * 86400), 86400)
        if "night" in kinds and d == 42470 and not 5.5 * 3600 <= s <= 19 * 3600:            # 10 April 2016
            n[1] += 1; return ""
        c = q.get(col["Cluster"], "")
        if "clusters" in kinds and d == 40242 and s >= 10 * 3600 + 22 * 60 and re.fullmatch(r"2010260(2[89]|3[0-6])(\.0)?", c):       # 5 March 2010
            n[0] += 1; new = re.sub(rf'(<c r="{col["Cluster"]}\d+")([^>]*?)>((?:(?!</c>).)*?)<v>[^<]*</v>', lambda k: k[1] + k[2].replace(' t="s"', "") + ">" + k[3] + f"<v>{int(float(c)) + 900000000}</v>", row, flags=re.S)
            assert new != row; return new
        return row
    page = re.sub(r"<row[^>]*?>.*?</row>", one, page, flags=re.S)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as w:                                          # stored with one fixed date, so that the same mends give the same file
        for i in z.namelist():
            q = zipfile.ZipInfo(i, (1980, 1, 1, 0, 0, 0)); q.create_system = 3; w.writestr(q, page if i == "xl/worksheets/sheet1.xml" else z.read(i))
    return out.getvalue(), f"{n[0]} photographs in another cluster, {n[1]} at night left out", sum(n)


def derive(kinds, paths, folder):
    """Checks the sources, then writes a derived table to the folder for each one that these mends change.
    Returns the file to read for each source, the SHA-256 of each derived table and a line about each."""
    kinds = set(kinds.split("+")) - {"none"}; skip, clock = dict(SKIP), {}; read, digest, told = {}, {}, []
    for k in [k for k in kinds if re.fullmatch(r"skip\d+", k)]:                  # skip9 to skip17: another length for the uncertain skip of 078c
        skip["078c"] = (16346, int(k[4:])); kinds = kinds - {k} | {"skip"}
    for k in [k for k in kinds if k.startswith("clock:")]:                       # added in review. clock:078c:-5 moves the whole clock of a tag, with skip only
        clock[k.split(":")[1]] = int(k.split(":")[2]); kinds = kinds - {k}
    content = {}
    for p in paths:
        name, content[name] = source(p); read[name] = p
    if not kinds <= set(NEEDS) or (clock and "skip" not in kinds) or any(NEEDS[k] not in read for k in kinds):
        sys.exit(f"these mends are not known, or their table is not among the sources: {', '.join(sorted(kinds))}. Nothing was run")
    for name in read:
        if kinds and name != "clicks":
            data, text, n = workbook(kinds, content[name]) if name == "photographs" else table(name, kinds, skip, clock, content[name])
            if n:
                read[name] = os.path.join(folder, "derived-" + name + (".xlsx" if name == "photographs" else ".csv")); digest[name] = hashlib.sha256(data).hexdigest()
                with open(read[name], "xb") as f:
                    f.write(data)
                told.append(f"{name}: {text}, SHA-256 {digest[name]}")
    return read, digest, told


def ready(program, digest, folder):
    """The published program itself, or a copy for derived tables. slaps.py and the shared loader sizing.py accept the original files only, by SHA-256.
    In the copy each such checksum is that of the derived table, so the programs still check what they read. Nothing else is changed."""
    here = os.path.dirname(os.path.abspath(program)); study = os.path.basename(here); original = {n: d for d, n in SOURCES.items()}
    texts = {os.path.join(study, n): os.path.join(here, n) for n in sorted(os.listdir(here)) if n.endswith(".py")} | {os.path.join("photo-departures", "sizing.py"): os.path.join(E, "photo-departures", "sizing.py")}
    texts = {n: open(p, encoding="utf-8").read() for n, p in texts.items()}
    if not any(original[n] in t for n in digest for t in texts.values()):
        return program
    for n, t in texts.items():
        for k, d in digest.items():
            t = t.replace(original[k], d)
        os.makedirs(os.path.join(folder, "programs", os.path.dirname(n)), exist_ok=True)
        with open(os.path.join(folder, "programs", n), "w", encoding="utf-8") as f:
            f.write(t)
    return os.path.join(folder, "programs", study, os.path.basename(program))


def run(kinds, program, args):
    """One published program on derived tables. Its output is passed on as it is."""
    files = [a for a in args if a != "counts" and not a.startswith("--")]
    with tempfile.TemporaryDirectory() as folder:
        read, digest, told = derive(kinds, files, folder); instead = {p: read[source(p)[0]] for p in files}
        print("\n".join(["derived " + t for t in told] or ["nothing derived, the sources as they are"]), file=sys.stderr, flush=True)
        return subprocess.run([sys.executable, "-I", "-B", ready(program, digest, folder), *[instead.get(a, a) for a in args]]).returncode


SHOW = {("T-2892", "leave.py"): (r"  planned ", r"  mirror"), ("T-2892", "second.py"): (r"PLANNED",), ("T-2966", "along.py"): (r"  planned ", r"  together within 1 min"),
        ("T-2966", "second.py"): (r"  joint after a call, days kept",), ("T-2862", "start_clicking.py"): (r"  PLANNED",), ("T-2862", "second.py"): (r"  as planned",),
        ("T-2890", "slaps.py"): (r"  planned",), ("T-2890", "second.py"): (r"others leave after slaps",)}      # the lines of the planned number and of a lead


def main(*paths):
    names = [source(p)[0] for p in paths]
    if names != list(SOURCES.values()):
        sys.exit("give the sources in this order: " + ", ".join(SOURCES.values()))
    print("Sources, checked before any row was changed\n" + "\n".join(f"  {n:12s}SHA-256 {d}" for d, n in SOURCES.items()))
    at = dict(zip(names, paths)); four, three = ["photographs", "codas", "dives", "deployments"], ["clicks", "dives", "deployments"]
    studies = {"T-2892": ("untagged-listeners", "leave.py", four, ("late", "two", "skip", "late+two+skip")), "T-2966": ("leaving-along", "along.py", four, ("late", "two", "skip", "late+two+skip")),
               "T-2862": ("start-clicking", "start_clicking.py", three, ("clicks", "dives", "clicks+dives")), "T-2890": ("tail-slaps", "slaps.py", ["photographs"], ("clusters", "night", "clusters+night"))}

    def go(program, args, name):
        r = subprocess.run([sys.executable, "-I", "-B", program, *args, *([] if name == "second.py" else ["--score"])], capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, (program, r.stderr[-400:]); return r.stdout
    with tempfile.TemporaryDirectory() as top, ThreadPoolExecutor(7) as ex:
        plain = {(t, n): ex.submit(go, os.path.join(E, studies[t][0], n), [at[x] for x in studies[t][2]], n) for t, n in SHOW}; print("\nWithout a mend, the whole output against the published file, every line in its place")
        for (study, name), x in plain.items():
            file = "second.txt" if name == "second.py" else "score.txt"; told = open(os.path.join(E, studies[study][0], file), encoding="utf-8").read(); x = plain[study, name] = x.result()
            if x != told:
                a, b = x.splitlines(), told.splitlines(); i = next((i for i, (u, v) in enumerate(zip(a, b)) if u != v), min(len(a), len(b)))
                sys.exit(f"  {study} {name}: NOT the published {file}. {len(a)} lines against {len(b)}, first difference in line {i + 1}. No mended table was run")
            print(f"  {study} {name}: the same {len(told.splitlines())} lines as {file}")
        print("All eight agree.\n\nDerived tables, all from the sources above"); made, shown = {}, set()
        for study, (_, _, need, kinds) in studies.items():
            for k in kinds:
                folder = os.path.join(top, study, k); os.makedirs(folder); made[study, k] = *derive(k, [at[x] for x in need], folder), folder
                for t in made[study, k][2]:
                    if (k, t) not in shown:
                        shown.add((k, t)); print(f"  {k:15s}{t}")
        texts = {(t, k, n): ex.submit(go, ready(os.path.join(E, studies[t][0], n), made[t, k][1], made[t, k][3]), [made[t, k][0][x] for x in studies[t][2]], n) for t, n in SHOW for k in studies[t][3]}
        changed = 0
        for study, name in SHOW:
            print(f"\n{study} {name}"); old = plain[study, name].splitlines()
            word = lambda x: " / ".join(re.sub(r"(?i)^.*verdict:?\s*", "", y).strip() for y in x if re.search(r"(?i)\bverdict\b", y))
            for k in ("none", *studies[study][3]):
                x = old if k == "none" else texts[study, k, name].result().splitlines(); now = word(x); assert now, (study, k, name, x[:3]); changed += now != word(old)
                print(f"  {k:15s}{'VERDICT CHANGES to ' if now != word(old) else ''}{now}, {sum(a != b for a, b in zip(x, old)) + abs(len(x) - len(old))} lines differ")
                for pattern in SHOW[study, name]:
                    print("      " + re.sub(r"\s+", " ", next(y for y in x if re.match(pattern, y))).strip())
    print(f"\nverdicts that change: {changed}")


def review(photographs, codas, clicks, dives, deployments):
    """Added after the review of 29 December 2026. Nothing here was planned."""
    four = [photographs, codas, dives, deployments]; three = [clicks, dives, deployments]

    def go(j):
        kinds, program, args = j; r = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), "run", kinds, os.path.join(E, program), *args], capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stderr[-400:]; return r.stdout.splitlines()

    def minute(k):
        x = next(y for y in go((k, "leaving-along/along.py", four + ["--score"])) if y.startswith("  together within 1 min")); return re.search(r"p ([\d.]+)", x)[1]
    skips, moves = range(9, 18), range(-5, 6)
    tags = ["106a", "106b", "114a", "114b", "119a", "119b", "061b", "078a", "078b", "085a", "090a", "090b", "091a", "091b", "097a", "100a", "100b", "133a", "133b", "134a"]
    beside = [("clicks+dives", "all mends"), ("clicks+dives+span", "and the dive of 078c that begins before the break kept"), ("clicks+dives+quiet106", "without the dive of 106b at 17,197 s"),
              ("clicks+dives+quiet119", "without the dive of 119a at 31,202 s"), ("clicks+dives+quiet106+quiet119", "without both")]
    with ThreadPoolExecutor(7) as ex:
        grid = list(ex.map(minute, [f"late+two+skip{k}+clock:078c:{m}" for m in moves for k in skips])); alone = list(ex.map(minute, [f"late+two+skip+clock:{t}:{m}" for t in tags for m in (-5, 5)]))
        start = list(ex.map(go, [(k, "start-clicking/" + p, a) for k, _ in beside for p, a in (("start_clicking.py", three + ["--score"]), ("second.py", three))]))
    print("T-2966, together within 1 minute: p if the clock of 078c skipped so many seconds (across) and all of it has to be moved by so many (down)\n     " + "".join(f"{k:>7d}" for k in skips))
    for i, m in enumerate(moves):
        print(f"{m:+5d}" + "".join(f"{p:>7s}" for p in grid[i * len(skips):(i + 1) * len(skips)]))
    names = [f"{t} {m:+d} s" for t in tags for m in (-5, 5)]; usual = max(set(alone), key=alone.count)
    print(f"the clock of one of the {len(tags)} other tags 5 s back or on, skip 13 s: p {usual} in {alone.count(usual)} of {len(alone)}; " + ", ".join(f"{n} p {p}" for n, p in zip(names, alone) if p != usual))
    print("\nT-2862, dives with the companion clicking and silent, by the list as it is | without clicks that both tags have")
    for i, (_, name) in enumerate(beside):
        a, b = start[2 * i:2 * i + 2]; one = lambda x, w: re.sub(r"\s+", " ", next(y for y in x if y.startswith(w))).strip()
        print(f"{name}\n    {one(a, '  PLANNED')} {one(a, 'VERDICT')}\n    second program: {one(b, '  as planned')}")


if __name__ == "__main__":
    if sys.argv[1] == "review":
        review(*sys.argv[2:7])
    elif sys.argv[1] == "run":
        sys.exit(run(sys.argv[2], sys.argv[3], sys.argv[4:]))
    elif sys.argv[1] == "derive":
        os.makedirs(sys.argv[3], exist_ok=True); print("\n".join(derive(sys.argv[2], sys.argv[4:], sys.argv[3])[2]))
    else:
        main(*sys.argv[1:6])
