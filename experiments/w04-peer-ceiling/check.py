"""Second implementation of the T-28 peer-ceiling audit.

Does not import score.py. Reads the pinned S28V workbook as zipped XML.
"""
from __future__ import annotations

import hashlib
import math
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

PIN = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def letters_to_index(ref: str) -> int:
    n = 0
    for ch in ref:
        if ch.isalpha():
            n = n * 26 + ord(ch.upper()) - 64
        else:
            break
    return n - 1


def read_full(path: Path):
    archive = zipfile.ZipFile(path)
    strings = []
    if "xl/sharedStrings.xml" in archive.namelist():
        root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
        for si in root.findall(MAIN + "si"):
            strings.append("".join(t.text or "" for t in si.findall(".//" + MAIN + "t")))
    workbook = ET.fromstring(archive.read("xl/workbook.xml"))
    rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    target = None
    relmap = {rel.get("Id"): rel.get("Target") for rel in rels}
    for sheet in workbook.findall(MAIN + "sheets/" + MAIN + "sheet"):
        if sheet.get("name") == "FULL":
            target = relmap[sheet.get(RID)]
            break
    if target is None:
        raise SystemExit("FULL sheet missing")
    target = "xl/" + target.lstrip("/").removeprefix("xl/")
    rows = []
    with archive.open(target) as fh:
        header = None
        for event, node in ET.iterparse(fh, events=("end",)):
            if node.tag != MAIN + "row":
                continue
            values = {}
            for cell in node.findall(MAIN + "c"):
                v = cell.find(MAIN + "v")
                if v is None or v.text is None:
                    continue
                raw = strings[int(v.text)] if cell.get("t") == "s" else v.text
                values[letters_to_index(cell.get("r", "A"))] = raw
            node.clear()
            if header is None:
                width = max(values) + 1
                header = [values.get(i, "") for i in range(width)]
                continue
            rows.append({header[i]: values.get(i) for i in range(len(header))})
    archive.close()
    return rows


def num(value, default=0.0):
    if value in (None, ""):
        return default
    return float(value)


def w04(gaps):
    if len(gaps) < 3:
        return None
    a, b, c = gaps[0], gaps[1], gaps[2]
    if a < 0.22 or b < 0.22 or c < 0.015 or c >= 0.16:
        return None
    return "sharp" if c / ((a + b) * 0.5) < (1.0 / 3.0) else "mild"


def near(case, peer):
    for x, y in zip(case[:2], peer[:2]):
        if max(x, y) / min(x, y) > 1.15:
            return False
    return True


def dist(case, peer):
    return (math.log(case[0]) - math.log(peer[0])) ** 2 + (math.log(case[1]) - math.log(peer[1])) ** 2


def main():
    path = Path(sys.argv[1])
    if digest(path) != PIN:
        raise SystemExit("S28V hash mismatch")
    rows = read_full(path)
    dropped = bad = dup = kept = 0
    groups = defaultdict(list)
    seen = defaultdict(list)
    for row in rows:
        year = int(float(row["Year"]))
        month = int(float(row["Month"]))
        day = int(float(row["Day"]))
        if 2005 <= year <= 2016:
            dropped += 1
            continue
        if year == 2023 or (year, month, day) in {(2018, 5, 20), (2018, 5, 23)}:
            continue
        clicks = int(float(row["NumClicks"]))
        intervals = [num(row.get(f"ICI{i}")) for i in range(1, 41)]
        gaps = intervals[: max(clicks - 1, 0)]
        if sum(x != 0 for x in intervals) != clicks - 1 or any(x <= 0 for x in gaps):
            bad += 1
            continue
        loc = (row.get("LocName") or "").strip() or "(blank)"
        key = (f"{year:04d}-{month:02d}-{day:02d}", loc)
        rec = row.get("REC")
        is_dup = False
        if clicks >= 2:
            for old_rec, old_gaps in seen[key, clicks]:
                if old_rec != rec and max(abs(p - q) for p, q in zip(gaps, old_gaps)) <= 0.002:
                    is_dup = True
                    break
        if is_dup:
            dup += 1
            continue
        seen[key, clicks].append((rec, gaps))
        kept += 1
        kind = w04(gaps)
        groups[key].append(
            {
                "kind": kind,
                "gaps": gaps,
                "clicks": clicks,
                "seven": clicks >= 7,
                "id": row.get("coda#"),
            }
        )

    sharp_n = sum(1 for cs in groups.values() for c in cs if c["kind"] == "sharp")
    mild_n = sum(1 for cs in groups.values() for c in cs if c["kind"] == "mild")
    sharp7 = sum(1 for cs in groups.values() for c in cs if c["kind"] == "sharp" and c["seven"])
    mild7 = sum(1 for cs in groups.values() for c in cs if c["kind"] == "mild" and c["seven"])

    def matched(mode):
        o = e = m = 0
        keys = set()
        distinct = set()
        sevens = set()
        for key, cs in groups.items():
            sharp = [c for c in cs if c["kind"] == "sharp"]
            mild = [c for c in cs if c["kind"] == "mild"]
            for case in sharp:
                peers = [p for p in mild if near(case["gaps"], p["gaps"])]
                peers.sort(key=lambda p: dist(case["gaps"], p["gaps"]))
                used = peers[:3] if mode == "top3" else peers
                if not used:
                    continue
                m += 1
                keys.add(key)
                o += case["seven"]
                e += sum(p["seven"] for p in used) / len(used)
                for p in used:
                    distinct.add((key, p["id"]))
                    if p["seven"]:
                        sevens.add((key, p["id"]))
        return o, m, e, len(keys), len(distinct), len(sevens)

    o3, m3, e3, k3, d3, s3 = matched("top3")
    oa, ma, ea, ka, da, sa = matched("all")
    mild_five = sum(1 for cs in groups.values() for c in cs if c["kind"] == "mild" and c["clicks"] == 5)
    ge6_sharp = [c for cs in groups.values() for c in cs if c["kind"] == "sharp" and c["clicks"] >= 6]
    ge6_mild = [c for cs in groups.values() for c in cs if c["kind"] == "mild" and c["clicks"] >= 6]
    print(f"CHECK rows {len(rows)} dropped {dropped} bad {bad} dup {dup} kept {kept}")
    print(f"CHECK openings sharp {sharp7}/{sharp_n} mild {mild7}/{mild_n}")
    print(f"CHECK top3 {o3}/{m3} vs {e3:.6f} keys {k3} distinct {d3} seven-peers {s3}")
    print(f"CHECK full {oa}/{ma} vs {ea:.6f} keys {ka} distinct {da} seven-peers {sa}")
    print(
        f"CHECK ceiling mild-five {mild_five}/{mild_n} "
        f">=6 sharp {sum(c['seven'] for c in ge6_sharp)}/{len(ge6_sharp)} "
        f"mild {sum(c['seven'] for c in ge6_mild)}/{len(ge6_mild)}"
    )


if __name__ == "__main__":
    main()
