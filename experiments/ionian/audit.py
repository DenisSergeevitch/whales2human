"""Read Caruso et al.'s NEMO displays and compare the published track hours.

All inputs local. See plan.md for tests, units and alternatives.
"""

import argparse
import csv
import hashlib
import io
import re
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations, groupby, product
from pathlib import Path

from PIL import Image, ImageOps


ZIP = "NEMO-OvDE_Dataset.zip"
INPUTS = {
    ZIP: "3469ca0e38517199446fce57c052d578c30f3cfa4c094be7d01df1bdadcfea7b",
    "caruso.pdf": "07cd8b269418ad2df1508fd1ffbef366ba03ebe48370bf86cb6a6a3241f5d3b4",
    "di-mauro.pdf": "90cff687651fae8dbdaef88b66cdbfcad901902e3731695aac43fd3cea6523e4",
}
GLYPHS = dict(zip("""
2fc50dd36fa6 ccff7fe23480 b61998d1b356 909c3efc7400 4571ef200669
5b0852a3c25d 2b51afad1ef3 9bb6e1c2e259 6fdca478f958 58faf4bcd68c
a8100ae6aa19""".split(), "0123456789.", strict=True))
FLAGS = {
    **dict.fromkeys("ff4a6c5109fe 1ded2237d3e9 1b314c453d40".split(), "LOW"),
    **dict.fromkeys("4c389c3cb4d4 e2888488146e 49e720c156e7".split(), "HIGH"),
    **dict.fromkeys("606bbff5bda7 1f23a13c4a1c bc5fa1df62aa".split(), "GOOD"),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def runs(mask):
    for ink, indices in groupby(enumerate(mask), lambda pair: pair[1]):
        if ink:
            pos = [i for i, _ in indices]
            yield pos[0], pos[-1] + 1


def number(strip):
    """Separate digits by blank columns. Fail closed on unexpected glyphs."""
    result = ""
    for l, r in runs(strip.getprojection()[0]):
        img = strip.crop((l, 0, r, strip.height))
        data = img.crop(img.getbbox()).tobytes()
        lines = (data[i:i+r-l] for i in range(0, len(data), r-l))
        key = digest(b"".join(k for k, _ in groupby(lines)))[:12]
        result += GLYPHS[key]
    if result and not re.fullmatch(r"\d+(?:\.\d+)?", result):
        raise ValueError(result)
    return result


def panel(data, clicks):
    image = Image.open(io.BytesIO(data))
    if image.size == (1876, 1001):  # single September _2 pair, visually checked
        if clicks:
            zone = image.crop((1650, 0, 1760, 1001)).convert("RGB").getchannel("R")
            return int(number(ImageOps.invert(zone))), "wide", False
        red = image.convert("RGB").getchannel("R")
        if (red.crop((1664, 130, 1760, 200)).getextrema() == (255, 255)
                and red.crop((1664, 230, 1760, 300)).getextrema() == (0, 0)):
            return "LOW", "", "", ""
        raise ValueError("Nonblank extra view")
    if image.size != (1200, 901) or image.format != "PNG":
        raise ValueError((image.size, image.format))
    if clicks:
        zone = image.crop((1060, 0, 1128, 901)).convert("RGB").getchannel("R")
        axis = image.crop((131, 368, 981, 423)).convert("RGB")
        ink = ImageOps.invert(zone)
        return int(number(ink)), digest(axis.tobytes())[:12], ink.crop((0, 478, 68, 570)).getbbox() is None
    rgb = image.crop((1064, 0, 1161, 460)).convert("RGB")
    column = [rgb.getpixel((0, y)) for y in range(460)]
    flags = []
    for color in [(0, 255, 255), (0, 255, 0)]:
        for top, end in runs(pixel == color for pixel in column):
            data = rgb.crop((0, top, 97, end)).getchannel("G").tobytes()
            flags.append(FLAGS[digest(data)[:12]])
    values = []
    clipped = []
    for name, color in [("energy", (255, 0, 0)), ("waveform", (0, 0, 255))]:
        [(top, end)] = runs(pixel == color for pixel in column[:400])
        box = rgb.crop((0, top, 66, end)).getchannel("R")
        if name == "energy":
            box = ImageOps.invert(box)
        labels = []
        for lo, hi in runs(box.getprojection()[1]):
            if lo == 0 or hi == box.height or hi-lo < 10:
                clipped.append(name)
            else:
                labels.append(number(box.crop((0, lo, 66, hi))))
        values.append(" ".join(labels))
    return " ".join(flags), " ".join(clipped), *values


def read_archive(source):
    """One row per pair of panels, including the additional _2 view."""
    views = []
    with zipfile.ZipFile(source) as z:
        members = [i.filename for i in z.infolist() if i.filename.endswith(".png")]
        pairs = {}
        for path in members:
            stem, name, suffix = re.fullmatch(
                r"(.+)_fig(1_Clicks|2_Cepstrum)(_2)?\.png", path).groups()
            pairs.setdefault((stem, suffix or ""), {})[int(name[0])] = path
        if 2 * len(pairs) != len(members):
            raise ValueError("Duplicate path or unpaired view")
        for (stem, suffix), paths in sorted(pairs.items()):
            [(day, clock)] = re.findall(r"(\d{8})[ _](\d{6})", stem)
            start = datetime.strptime(day+clock, "%Y%m%d%H%M%S")
            family = "2006" if start.year == 2006 else stem.split("/")[-2][-2]
            a, b = z.read(paths[1]), z.read(paths[2])
            try:
                count, axis, missed = panel(a, True)
                flag, clipped, red, blue = panel(b, False)
            except (ValueError, KeyError) as exc:
                raise ValueError((stem, suffix, exc)) from exc
            views.append(dict(start=start.isoformat(), family=family, extra=suffix,
                              count=count, axis=axis, missed=missed, flag=flag, clipped=clipped,
                              energy=red, waveform=blue,
                              click_file=paths[1], click_sha256=digest(a),
                              ipi_file=paths[2], ipi_sha256=digest(b)))
    return sorted(views, key=lambda v: (v["start"], v["family"], v["extra"]))


def check_logs(source, views, out):
    """Match names, never execute or follow anything in a command log."""
    detail = []
    with zipfile.ZipFile(source) as z:
        for info in sorted(z.infolist(), key=lambda x: x.filename):
            path = info.filename
            if info.is_dir() or path.endswith(".png"):
                continue
            month = re.search(r"Command Window_(2005-\d\d)-4CH$", path)[1]
            lines = z.read(info).splitlines()
            loading, loaded = [[line[len(p):].decode("ascii").replace("/", "_")
                                for line in lines if line.startswith(p)]
                               for p in (b"Loading file: ", b"Loaded file: ")]
            counts = Counter(loaded)
            plotted = Counter()
            for row in views:
                if row["start"].startswith(month):
                    key = Path(row["click_file"]).name.split("_fig1_")[0]
                    row["loads"] = counts[key]
                    if row["family"] == "3":
                        plotted[key] += 1
            print(month, "log order agrees", loading == loaded,
                  "loads / names / 3 views / names / missing plots / unlogged views",
                  len(loaded), len(counts), plotted.total(), len(plotted),
                  (counts-plotted).total(), (plotted-counts).total())
            for name in sorted(counts.keys() | plotted.keys()):
                detail.append(dict(month=month, key=name, loads=counts[name], views3=plotted[name]))
    save(out/"loads.csv", detail)


def values(view, field="energy"):
    if view["count"] < 50:
        return []
    return sorted(x for x in map(Decimal, view[field].split()) if 2 <= x <= 10)


def error(x, literal):
    if literal:
        return Decimal("0.05") + Decimal("0.5").scaleb(x.as_tuple().exponent)
    return Decimal("0.05005")


def pairs(view, mode):
    """Possible pairs in one view. Never mix singleton labels across views."""
    for a, b in combinations(values(view), 2):
        if mode == "nominal":
            if b-a >= Decimal("0.3"):
                yield a, b
            continue
        da, db = (error(x, mode == "literal") for x in (a, b))
        if b-a < Decimal("0.3") + da + db:
            continue
        if all(abs(b-n*a) > db+n*da for n in range(2, 6)):
            yield a, b


def support(group, mode="screened"):
    options = [list(pairs(v, mode)) for v in group]
    agree = False
    if group and all(options):
        for assignment in product(*options):
            # All low intervals overlap and all high intervals overlap.
            if all(max(x-error(x, mode == "literal") for x in slot)
                   <= min(x+error(x, mode == "literal") for x in slot)
                   for slot in zip(*assignment)):
                agree = True
                break
    return int(any(options)), int(bool(group) and all(options)), int(agree)


def figure7(pdf):
    # Object 169, embedded JPEG at its native resolution.
    with pdf.open("rb") as f:
        f.seek(1407348)
        data = f.read(299047)
    if digest(data) != "e541384b7bb9fb66e01e199784f91d78bb5f52e561d65f4634f7acfadd556d65":
        raise ValueError("Unexpected Fig. 7")
    return Image.open(io.BytesIO(data)).convert("RGB")


def on_chart(chart, stamp, value, shift):
    day = (datetime.fromisoformat(stamp)-datetime(2004, 12, 31)).total_seconds()/86400
    x = 125 + (day+shift)*(2017.5-125)/350
    y = 872.5 - 804*(float(value)-1.8)/4.8
    for i in range(max(0, round(x)-6), min(chart.width, round(x)+7)):
        for j in range(max(0, round(y)-6), min(chart.height, round(y)+7)):
            r, g, b = chart.getpixel((i, j))
            if (i-x)**2 + (j-y)**2 <= 36 and r > max(g, b)+60:
                return True
    return False


def summarize(views, grouped, chart):
    print("starts", len(grouped), "views", len(views))
    for field in ["click_sha256", "ipi_sha256"]:
        print(field, "repeat copies", len(views)-len({v[field] for v in views}))
    for family in ["2", "3", "2006"]:
        rows = [v for v in views if v["family"] == family]
        days = Counter(v["start"][:10] for v in rows)
        print("family", family, "views / dates / distinct starts / >=50 / clipped / crop miss",
              len(rows), len(days), len({v["start"] for v in rows}),
              sum(v["count"] >= 50 for v in rows), sum(bool(v["clipped"]) for v in rows),
              sum(v["missed"] for v in rows))
        timed = [v for v in rows if v["axis"] == "e2dc1b56b76b"]
        print("  five-minute axes / >271 / >811", len(timed),
              *(sum(v["count"] > cutoff for v in timed) for cutoff in (271, 811)))
        for field in ["energy", "waveform"]:
            raw = [Decimal(x) for v in rows for x in v[field].split()]
            freq = Counter(len(values(v, field)) for v in rows)
            print(" ", field, "raw views / values / off-grid / eligible views / values / k:views",
                  sum(bool(v[field]) for v in rows), len(raw),
                  sum(abs(x*96-round(x*96)) > Decimal("0.0048") for x in raw),
                  len(rows)-freq[0], sum(k*n for k, n in freq.items()), dict(sorted(freq.items())))
        if family != "2006":
            print("  chart -7 -1 0 1 7",
                  *(sum(on_chart(chart, v["start"], x, shift) for v in rows for x in values(v))
                    for shift in [-7, -1, 0, 1, 7]))
        else:
            published = Counter("4.48 5.05 5.05 5.07 5.11 5.75 5.73 5.72 5.73 5.11 5.08 5.02 5.18 5.02 4.92".split())
            available = Counter(str(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
                                for v in rows if v["start"].startswith("2006-10") for x in values(v))
            print("  Table 1 overlap / displays / misses", (published & available).total(),
                  available.total(), sorted((published-available).elements()))
    groups = [g for t, g in grouped.items() if t.startswith("2005")]
    print("2005 clocks / days / views per clock", len(groups),
          len({g[0]["start"][:10] for g in groups}), dict(sorted(Counter(map(len, groups)).items())))
    for mode in ["nominal", "screened", "literal"]:
        scores = [support(g, mode) for g in groups]
        print(mode, "any / every / agree / agree both folders", *map(sum, zip(*scores)),
              sum(s[2] and len({v["family"] for v in g}) == 2 for s, g in zip(scores, groups)))


def track_hours(grouped, out):
    """Panel labels transcribed from the Di Mauro PDF. No time-zone assumption."""
    scenarios = []
    named = set()
    for aug, octs, offset in product([0, 12], [(0, 1), (12, 13), (0, 13)], range(-2, 3)):
        times = [("6", 8, 11, aug), *(("11b", 10, 14, h) for h in octs),
                 ("5", 10, 8, 16), *(("11a", 8, 9, h) for h in (8, 9, 10)),
                 ("12", 8, 30, 11)]
        stamps = [(datetime(2005, m, d, h)+timedelta(hours=offset)).isoformat()
                  for fig, m, d, h in times]
        named.update(stamps)
        scenario = dict(aug=aug, oct_first=octs[0], oct_last=octs[1], offset=offset)
        for label, subset in [("two", stamps[:3]), ("other", stamps[3:])]:
            scores = [support(grouped.get(t, [])) for t in subset]
            scenario[label+"_found"] = sum(t in grouped for t in subset)
            for metric, totals in zip(["any", "every", "agree"], zip(*scores)):
                scenario[label+"_"+metric] = sum(totals)
            if label == "two":
                scenario["aug_agree"] = scores[0][2]
                scenario["oct_agree"] = scores[1][2]+scores[2][2]
        scenarios.append(scenario)
    save(out/"scenarios.csv", scenarios)
    keep = []
    for t, group in grouped.items():
        if t in named or (t.startswith("2005") and any(
                values(v) or values(v, "waveform") or v["clipped"] for v in group)):
            for v in group:
                row = {k: v[k] for k in ("start", "family", "extra", "count", "flag",
                                          "clipped", "energy", "waveform", "loads")}
                row["axis300"] = int(v["axis"] == "e2dc1b56b76b")
                row["pair"] = int(bool(list(pairs(v, "screened"))))
                keep.append(row)
    save(out/"labels.csv", keep)
    print("named or shifted starts / found", len(named), len(named & grouped.keys()))
    print("labels rows", len(keep))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    archive = args.archive or args.inputs/ZIP
    for name, expected in INPUTS.items():
        with (archive if name == ZIP else args.inputs/name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("Input version changed: " + name)
    args.output.mkdir(exist_ok=True, parents=True)
    views = read_archive(archive)
    for v in views:
        v["loads"] = ""
    check_logs(archive, views, args.output)
    save(args.output/"views.csv", views)
    grouped = defaultdict(list)
    for view in views:
        grouped[view["start"]].append(view)
    summarize(views, grouped, figure7(args.inputs/"caruso.pdf"))
    track_hours(grouped, args.output)


if __name__ == "__main__":
    main()
