"""Calendar screening only. Dryad's public file metadata do not index the events."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from hashlib import file_digest, sha256
import csv
import json
import math
from pathlib import Path
import re
import struct
import sys
from xml.etree import ElementTree

import pdfplumber

HASH = {
    "s1.pdf": "5d50f30ca4a9c2810e736b043bf482dba8c98b3712ed1c2f26acf58e8abb000f",
    "cohen.xml": "5c4cf9998ab501cf3ee813dddc2e27a33a172d7f2c8ec14f653f3ded5e56d146",
    "gofmx_dates4.m": "27db8922547042f698b21aae3cec2f8f1a394a81ff8e51f3177c255e1ef8bf2a",
    "SpermWhale_5minBin.csv": "b21add8d0d98d1f9cd00e453a188bb0a32eeb8faf6b4f330037fd206a8e71cfd",
    "USWTR06E_DL08_111022_205115.x.flac": "fa98ccb2a88287be35763d31958f176763f0e07c365ba57d281b47aad91e530c",
}
DAY = timedelta(days=1)
COVER = date(2016, 5, 1), date(2019, 4, 30)
GULF = date(2010, 5, 16), date(2017, 7, 18)


@dataclass(frozen=True)
class Period:
    tag: str
    site: str
    lo: date
    hi: date
    xy: tuple


def checked(path):
    with path.open("rb") as handle:
        assert file_digest(handle, "sha256").hexdigest() == HASH[path.name]
    return path


def gate(root):
    doc = json.loads((root/"version4.json").read_bytes())
    files = doc["_embedded"]["stash:files"]
    assert len(files) == doc["total"] == 12
    row, = [q for q in files if q["path"] == "PmBoat.zip"]
    assert row["_links"]["self"]["href"] == "/api/v2/files/3226827"
    assert row["_links"]["stash:version"]["href"] == "/api/v2/versions/298990"
    assert row["size"] == 14027057544 and row["digestType"] == "sha-256"
    assert row["digest"] == "dc3fba45f48a9f364b1a68d5741dc1ffefac9045a7877121c5c1c0731028f068"
    assert all(f["path"].endswith(".zip") or f["path"] == "README.md" for f in files)
    print("Dryad outer entries", len(files), "PmBoat bytes", row["size"])
    print("No event inventory supplied. Fragment denominator, new share and group count unknown.")


def decimal(degmin):
    deg, minute = re.findall(r"\d+(?:\.\d+)?", degmin)
    return int(deg)+float(minute)/60


def usdate(s):
    return datetime.strptime(s, "%m/%d/%Y").date()


def training(root):
    with pdfplumber.open(checked(root/"s1.pdf")) as pdf:
        lines = pdf.pages[0].extract_text().splitlines()
    for line in lines:
        words = line.split()
        if not words or words[-1] not in ("Training", "CS"):
            continue
        if len(words) > 9:
            site = words[1] if words[0] in ("WAT", "GOM") else words[0]
        if words[-1] == "Training":
            n, lat, lon, depth, lo, hi = words[-9:-3]
            yield Period(site+n, site, usdate(lo), usdate(hi), (decimal(lat), -decimal(lon)))


def cohen(root):
    first = ElementTree.parse(checked(root/"cohen.xml")).find(".//table-wrap")
    for row in first.findall(".//tr")[1:]:
        cols = [" ".join(x.itertext()).strip() for x in row.findall("td")]
        if len(cols) == 9:
            site = re.search(r"\(([A-Z]+)\)", cols[0])[1]
        n, lat, lon, depth, lo, _, hi, _ = cols[-8:]
        yield Period(site+n, site, usdate(lo), usdate(hi), (decimal(lat), -decimal(lon)))


def gulf(root):
    code = checked(root/"gofmx_dates4.m").read_text()
    for site in ("MC", "GC", "DT"):
        part = code.split(f"strcmp(siteCode,'{site}')")[1].split("elseif")[0]
        xy = {}
        for line in part.splitlines():
            if "/60" in line and "%" in line:
                data, suffix = line.split("%", 1)
                numbers = re.findall(r"\d+(?:\.\d+)?", data)
                lat, la, _, lon, lo, _ = map(float, numbers)
                xy[suffix.strip()] = (lat+la/60, -(lon+lo/60))
        for line in part.splitlines():
            entries = re.findall(r"datenum\(\[([^]]+)\]\)", line.split("%")[0])
            if not entries:
                continue
            label = re.search(r"%(?:mc|gc|dt)(\d+)", line, flags=re.I)
            n = label[1] if label else "01"
            try:
                lo, hi = [date(*map(int, x.split()[:3])) for x in entries]
            except ValueError:
                # MATLAB has a literal 2016 0 0. No guessed month or day.
                assert (site, n) == ("DT", "09")
                print("unresolved interval DT09, end date 2016 0 0")
                continue
            yield Period(site+n, site, lo, hi, xy[n])


def dates(a, b):
    return {a+i*DAY for i in range((b-a).days+1)}


def separation(a, b):
    x, y = map(math.radians, a)
    u, v = map(math.radians, b)
    k = math.sin((x-u)/2)**2+math.cos(x)*math.cos(u)*math.sin((y-v)/2)**2
    return 12742000*math.asin(math.sqrt(k))


def classify(a, b):
    if a.lo == b.lo and a.hi == b.hi:
        return "exact"
    if a.lo == b.hi or b.lo == a.hi:
        return "boundary"
    if b.lo <= a.lo and a.hi <= b.hi:
        return "inside"
    if a.lo <= b.lo and b.hi <= a.hi:
        return "contains"
    return "partial"


def intersect(a, refs, pad, limit=(date.min, date.max)):
    # Merge clipped, half-open intervals. Independently build a set of days.
    intervals = []
    by_day = set()
    for b in refs:
        if b.site != a.site:
            continue
        start, end = max(a.lo, b.lo-pad, limit[0]), min(a.hi, b.hi+pad, limit[1])
        if start <= end:
            intervals.append((start, end+DAY))
        by_day.update(d for d in dates(b.lo-pad, b.hi+pad) if limit[0] <= d <= limit[1])
    total, last = 0, date.min
    for start, stop in sorted(intervals):
        total += max(0, (stop-max(last, start)).days)
        last = max(last, stop)
    result = by_day & dates(a.lo, a.hi)
    assert total == len(result)
    return result


def onslow(path):
    with checked(path).open("rb") as f:
        blob = f.read(8192)
    i = blob.index(b"harp")
    n, = struct.unpack_from("<H", blob, i+44)
    ticks = []
    for j in range(n):
        y, m, d, h, minute, s, ms, _, extent, _, rate = struct.unpack_from(
            "<6BH4I", blob, i+64+32*j)
        start = datetime(2000+y, m, d, h, minute, s, ms*1000, timezone.utc)
        assert rate == 200000
        end = start+timedelta(seconds=extent/(2*rate))
        if ticks and ticks[-1][1] == start:
            ticks[-1] = ticks[-1][0], end
        else:
            ticks.append((start, end))
    assert sum(((b-a).total_seconds()*200000 for a, b in ticks)) == (
        int.from_bytes(blob[18:26], "big") & ((1 << 36)-1))
    print("Onslow sectors", n, "UTC intervals", len(ticks))
    for start, end in ticks:
        print(start.isoformat(), end.isoformat())
    return ticks


def catalogue(root, file):
    parent = Path("experiments/peak-spacing/files.csv")
    assert sha256(parent.read_text().encode()).hexdigest() == (
        "8866d4595e7f0fd6132d11b19591abe26f432bea136c1e708c4cc76832bc9cd5")
    lookup = {"WAT_NC": "NC", "WAT_HZ": "HZ", "HAT": "HAT", "GofMX": "DT",
              "JAX": "JAX", "SOCAL": "SOCAL", "DCPP": "DCPP"}
    index, digest, instrument = {}, sha256(), []
    for path in sorted((root/"noaa").glob("*.json")):
        body = path.read_bytes()
        meta = json.loads(body)
        digest.update(path.name.encode()+b"\0"+sha256(body).digest())
        assert len(meta["CHANNELS"]) == 1
        instrument.append(meta["INSTRUMENT_ID"])
        dep = meta["DEPLOYMENT"]
        index[path.stem] = (float(dep["DEPLOY_LAT"]), float(dep["DEPLOY_LON"]))
    print("NOAA records, blank instrument IDs", len(index), instrument.count(""))
    print("NOAA metadata SHA256", digest.hexdigest())
    roles, conflicts = Counter(), Counter()
    sites = defaultdict(list)
    with parent.open(encoding="utf8") as f:
        for q in csv.DictReader(f):
            folder, name = q["object"].split("/")[3], Path(q["object"]).name
            key, = [s for s in lookup if name.startswith(s)]
            site = lookup[key]
            day = datetime.strptime(name.split("_")[-2], "%y%m%d").date()
            assert day == date.fromisoformat(q["date"])
            tag = folder.split("_")[-2]
            if len(tag) == 6 and tag != day.strftime("%y%m%d"):
                conflicts[site] += 1
            roles[site, q["role"]] += 1
            sites[site].append(Period(name, site, day, day, index[folder]))
    print("DCLDE site marked control donor distinct_dates other_directory_dates")
    for site in sorted(sites):
        print(site, *(roles[site, k] for k in ("marked", "control", "donor")),
              len({s.lo for s in sites[site]}), conflicts[site])
    for start, end in onslow(file):
        periods = dates(start.date(), (end-timedelta(microseconds=1)).date())
        for d in sorted(periods):
            sites["ONB"].append(Period("USWTR06-E", "ONB", d, d, index["swal_uswtr06-e"]))
    return sites


def bins(root, windows):
    counts = defaultdict(Counter)
    touched = defaultdict(set)
    for tag, group in windows.items():
        for d in group:
            touched[d].add(tag)
    with checked(root/"SpermWhale_5minBin.csv").open() as f:
        rows = csv.reader(f)
        sites = [k.removeprefix("WAT_") for k in next(rows)]
        now = datetime.combine(COVER[0], datetime.min.time())
        for row in rows:
            assert datetime.strptime(row[0], "%d-%b-%Y %H:%M:%S") == now
            for tag in touched[now.date()]:
                col = sites.index(tag.rstrip("0123456789"))
                x = float(row[col])
                counts[tag]["missing" if math.isnan(x) else "inf" if math.isinf(x)
                            else "finite"] += 1
                counts[tag]["zero"] += int(x == 0)
            now += timedelta(minutes=5)
    assert now.date() == COVER[1]+DAY
    print("Cohen five-minute labels by clipped station-day finite incl_zero zero missing inf")
    for tag, c in sorted(counts.items()):
        assert sum(c[k] for k in ("finite", "missing", "inf")) == len(windows[tag])*288
        print(tag, *(c[k] for k in ("finite", "zero", "missing", "inf")))
    total = sum(counts.values(), Counter())
    print("totals", *(total[k] for k in ("finite", "zero", "missing", "inf")))


def report(root, file):
    gate(root)
    s1, atl, gom = list(training(root)), list(cohen(root)), list(gulf(root))
    print("training rows, Cohen deployments, usable Gulf intervals", len(s1), len(atl), len(gom))
    assert len({a.tag for a in s1}) == len(s1)
    assert len(atl) == 35
    sites = catalogue(root, file)
    by_tag = defaultdict(list)
    for b in gom:
        by_tag[b.tag].append(b)
    matched = []
    for a in s1:
        for k, v in by_tag.items():
            if (a.site == v[0].site and a.lo == min(b.lo for b in v)
                    and a.hi == max(b.hi for b in v)):
                matched.append((a.tag, k))
    print("Gulf exact outer dates", len(matched), *[f"{a}/{k}" for a, k in matched])
    print("site-row start end | Cohen days padded in_csv | Gulf effort days padded in_S397G_span"
          " | DCLDE or Onslow dates padded files nearest_metres")
    windows, comparisons = {}, []
    total_risk, padded_risk = set(), set()
    for a in s1:
        cols = []
        for refs, limit in ((atl, COVER), (gom, GULF)):
            hit = intersect(a, refs, 0*DAY)
            expanded = intersect(a, refs, DAY)
            clipped = intersect(a, refs, 0*DAY, limit)
            cols.extend([len(hit), len(expanded), len(clipped)])
            if clipped and refs is atl:
                windows[a.tag] = clipped
            if hit:
                total_risk.add(a.tag)
            if expanded:
                padded_risk.add(a.tag)
            for b in refs:
                if b.site == a.site and max(a.lo, b.lo) <= min(a.hi, b.hi):
                    comparisons.append((a.tag, b.tag, b.lo, b.hi, classify(a, b),
                                        round(separation(a.xy, b.xy))))
        refs = sites.get(a.site, [])
        hit = intersect(a, refs, 0*DAY)
        expanded = intersect(a, refs, DAY)
        records = {b.tag for b in refs if b.lo in hit}
        if hit:
            total_risk.add(a.tag)
        if expanded:
            padded_risk.add(a.tag)
        offset = min((separation(a.xy, b.xy) for b in refs if b.lo in hit), default=None)
        print(a.tag, a.lo, a.hi, *cols, len(hit), len(expanded), len(records),
              round(offset) if offset is not None else "-")
    print("training rows with a candidate, with buffer", len(total_risk), len(padded_risk))
    print("S1 tag reference tag reference dates relation distance_metres")
    for row in comparisons:
        print(*row)
    bins(root, windows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions must be on")
    report(Path(sys.argv[1]), Path(sys.argv[2]))
