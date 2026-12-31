"""The five public tables of codas as rows that count once. Python 3.11+, standard library only.

  tables.load(name, folder)   name: S01 S02 S03 S19A S782M. Folder with the pinned files (see FILES). Returns a list of Coda
  python3 tables.py FOLDER    prints how many rows each rule leaves out

Rules, the same for every table: a coda needs its date with day, month and year; the gaps are read from ICI1 up to the first that is missing or not above 0; their number plus one must be
the listed number of clicks (S03 lists no clicks, there it is taken from the gaps); a coda with a gap under 15 ms is left out; every coda counts once."""
import collections, csv, datetime, hashlib, math, pathlib, re, sys

FILES = {"S01": ("DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
         "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
         "S03": ("s03_galapagos_2023.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
         "S19A": ("S19A.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
         "S782M": ("med.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71")}
CLANS = {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}
HEBREW = {"מרץ": "03", "מאי": "05", "אפר": "04"}
NO_TYPE = {"", "#N/A", "NA", "N/A"}
ROOT = pathlib.Path(__file__).resolve().parents[2]
Coda = collections.namedtuple("Coda", "line date place type gaps more")     # place: unit (S01), clan (S02), basin (S782M), "" else


def number(text):
    try: v = float(str(text).strip())
    except (TypeError, ValueError): return None
    return v if math.isfinite(v) else None


def gaps(row, most):
    out = []
    for k in range(1, most + 1):
        v = number(row.get(f"ICI{k}"))
        if v is None or v <= 0: break
        out.append(v)
    return tuple(out)


def day(text):
    """One spelling for every date: 2015-03-31. None if day, month or year is missing"""
    t = (text or "").strip()
    for a, b in HEBREW.items(): t = t.replace(a, b)
    m = re.fullmatch(r"(\d{4})-(\d\d?)-(\d\d?)", t)
    if m: return f"{m[1]}-{int(m[2]):02d}-{int(m[3]):02d}"
    if re.fullmatch(r"\d{8}", t): return f"{t[:4]}-{t[4:6]}-{t[6:]}"
    m = re.fullmatch(r"(\d\d?)[/-](\d\d?)[/-](\d{4})", t)
    return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}" if m else None


def coarse(date, g):
    """The rule of experiments/pacific-steps/coarse.py: June 1992 to April 1993, every gap a multiple of 5 ms"""
    return "1992-06-01" <= date <= "1993-04-30" and all(abs(1000 * x - 5 * round(200 * x)) < 0.051 for x in g)


def raw(name, folder):
    file, sha = FILES[name]; data = (pathlib.Path(folder) / file).read_bytes(); got = hashlib.sha256(data).hexdigest()
    if got != sha: raise SystemExit(f"{file}: other version {got}")
    return list(enumerate(csv.DictReader(data.decode("utf-8-sig").splitlines()), 2))


def repeats(name, rows):
    """Lines to leave out so that every coda counts once"""
    if name in ("S01", "S19A"):
        sys.path.insert(0, str(ROOT / "tools")); import coda_pairs
        return coda_pairs.second({"S01": "DominicaCodas"}.get(name, name))
    if name == "S782M":
        twice = {r["second"] for r in csv.DictReader(open(ROOT / "experiments/mediterranean-repeats/repeats.csv"))}
        return {line for line, r in rows if r["codanum"].strip() in twice}
    return set()


def load(name, folder, count=None):
    rows = raw(name, folder); gone = repeats(name, rows); why = collections.Counter(); out = []
    if name == "S19A":                                                       # one tag for each date: the one with most rows
        tags = collections.defaultdict(collections.Counter)
        for _, r in rows: tags[day(r["Date"])][r["Tag"]] += 1
        best = {d: min(c, key=lambda t: (-c[t], t)) for d, c in tags.items()}
    seen = set()
    for line, r in rows:
        why["rows"] += 1
        if name == "S782M":
            m = [int(r[k]) for k in ("year", "month", "day")]; d = f"{m[0]}-{m[1]:02d}-{m[2]:02d}"
        else: d = day(r["Date" if name in ("S01", "S19A") else "date"])
        if d is None: why["no full date"] += 1; continue
        if name == "S02" and r["year"].strip() != d[:4]: why["date and year disagree"] += 1; continue
        if name == "S782M" and r["codacontam"].strip().lower() != "clean": why["not clean"] += 1; continue
        if name == "S02" and r["clan_name"].strip() not in CLANS: why["no named clan"] += 1; continue
        if name == "S19A" and r["Tag"] != best[d]: why["other tag of the date"] += 1; continue
        if line in gone: why["second row of a coda"] += 1; continue
        g = gaps(r, 40); n = number(r.get("nClicks") or r.get("nclicks")) if name != "S03" else len(g) + 1
        if len(g) < 2 or n is None or round(n) != len(g) + 1: why["clicks and gaps disagree, or under 3 clicks"] += 1; continue
        if min(g) < 0.015: why["gap under 15 ms"] += 1; continue
        if name == "S02":                                                    # the same row entered again
            key = (d, r["loc"], g)
            if key in seen and not coarse(d, g): why["same gaps as an earlier row of the date"] += 1; continue
            seen.add(key)
        kind = (r.get({"S01": "CodaType", "S02": "coda_type", "S19A": "guy_coda_type", "S782M": "codatype"}.get(name, "-")) or "").strip()
        if kind in NO_TYPE or "NOISE" in kind.upper(): kind = ""
        place = {"S01": "Unit", "S02": "clan_name", "S782M": "loc"}.get(name); place = r[place].strip() if place else ""
        more = {}
        if name == "S02": more = {"coarse": coarse(d, g), "loc": r["loc"].strip()}
        if name == "S01": more = {"year": int(d[:4])}
        if name == "S782M": more = {"year": int(d[:4])}
        if name == "S19A": more = {"ipi": tuple(v for k in range(1, 41) if (v := number(r.get(f"IPI{k}"))) is not None and 2 <= v <= 9), "focal": number(r["Focal"])}
        if name == "S03": more = {k: number(r[k]) for k in ("mean_pk1", "mean_pk2", "meandist_pk1", "meandist_pk2", "meandiff_pk1", "mismatchpct")} | {"vowel": r["autovbycoda"].strip()}
        why["kept"] += 1; out.append(Coda(line, d, place, kind, g, more))
    if count is not None: count.update(why)
    return out


if __name__ == "__main__":
    for name in FILES:
        c = collections.Counter(); rows = load(name, sys.argv[1], c); print(name, dict(c))
        by = collections.defaultdict(collections.Counter)
        for r in rows: by[len(r.gaps) + 1][r.date] += 1
        print("   clicks: dates with 6 codas or more:", {n: sum(v >= 6 for v in by[n].values()) for n in sorted(by)})
