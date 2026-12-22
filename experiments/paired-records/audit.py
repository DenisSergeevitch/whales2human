"""Check public timing, grouping and dive summaries. Never output locations."""
import argparse
import csv
import hashlib
import io
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from functools import cache
from itertools import product
from pathlib import Path

HASHES = {
    "964726.tab": "48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54",
    "968456.tab": "44dfa866ecdd77b6a4950803b492249a4eb265b5ade59953bea306b8eb55bac8",
    "field.pdf": "ea3349f0ef39d152b287c3c81d3333a79fca0fb7eb92dfdb58e076ccb6edfc76",
    "guerra.pdf": "b33bac39d921ff505d6700abf64c9bcda16c1089da7492afa462c7f2b8259a69",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(path):
    content = path.read_bytes()
    require(hashlib.sha256(content).hexdigest() == HASHES[path.name],
            f"{path.name} changed. Inspect the release before comparing.")
    return content


def read_release(path):
    header, body = verify(path).decode("utf-8").split("*/\n", 1)
    events = {}
    pattern = (r"(Pmacrocephalus_\w+) \* LATITUDE: ([\d.-]+) \* LONGITUDE: ([\d.-]+)"
               r" \* DATE/TIME(?: START)?: (\S+)")
    for event, lat, lon, clock in re.findall(pattern, header):
        require(event not in events, "duplicate event in metadata")
        events[event] = dict(at=datetime.fromisoformat(clock), site=(lat, lon),
                             ids=set(), dives=set(), times=[], rows=[], data=[])
    for r in csv.DictReader(io.StringIO(body), delimiter="\t"):
        item = events[r["Event"]]
        item["data"].append(r)
        item["ids"].add(int(r["Spec ID"]))
        item["dives"].add(int(r["Dive no"]))
        item["times"].append(datetime.fromisoformat(r["Date/Time"]))
        item["rows"].append((r.get("DDU [s]"), r["Date/Time"]))
    for item in events.values():
        require(len(item["ids"]) == 1 and min(item["times"]) == item["at"],
                "event ID or declared origin does not match its rows")
        item["id"] = next(iter(item["ids"]))
        item["day"] = item["at"].date()
    return events


def pdf_text(path):
    return subprocess.run(["pdftotext", "-layout", "-", "-"], input=verify(path),
                          stdout=subprocess.PIPE, check=True).stdout.decode()


def field_days(path):
    entries = re.findall(r"(?m)^\s*(\d\d/\d\d/20\d\d)\s+(sw\d\d_\d{3}[a-z])\s+DTAG-",
                         pdf_text(path))
    days = defaultdict(list)
    for date, tag in entries:
        days[datetime.strptime(date, "%d/%m/%Y").date()].append(tag)
    require(len(days) == len(entries) == 24, "review Table 3 extraction")
    return days


def depth_series(event, size):
    # Integer millimetres keep ties deterministic across platforms.
    values = {}
    for row in event["data"]:
        if row.get("DDU [s]") != size:
            continue
        key = int(row["Dive no"])
        depth = round(float(row["Dive depth [m]" if size else "DMD [m]"]) * 1000)
        require(size or key not in values, "repeated maximum")
        values[key] = max(values.get(key, depth), depth)
    return dict(sorted(values.items()))


def fit(series, targets):
    """Match every target once in order. Skip only segment dives."""
    entries = list(series.items())

    @cache
    def cost(i, j):
        if j == len(targets):
            return 0, ()
        if len(entries) - i < len(targets) - j:
            return float("inf"), ()
        number, depth = entries[i]
        loss, path = cost(i + 1, j + 1)
        return min(cost(i + 1, j), (loss + abs(depth - targets[j]), (number,) + path))

    loss, path = cost(0, 0)
    return loss / (1000 * len(targets)), path


def depth_check(segments, match):
    print("day size_s equal_no mean_gt_max gt10m gt100m first_buzz_dive_minus_stamp_s",
          "candidates same_MAE_m other_MAE_m other_day reversed_same_MAE_m")
    for a, b in sorted(match, key=lambda p: p[0]["day"]):
        maxima = depth_series(b, None)
        targets = list(maxima.values())
        for size in ("30", "60", "180", "300"):
            depths = depth_series(a, size)
            overlap = depths.keys() & maxima.keys()
            diff = [depths[k] - maxima[k] for k in overlap]
            rows = [r for r in a["data"] if r["DDU [s]"] == size]
            flagged = {r["Dive no"] for r in rows if int(r["Dive no buzzes [#]"])}
            first = min(r["Date/Time"] for r in rows if r["Dive no"] in flagged)
            delta = int((datetime.fromisoformat(first) - b["at"]).total_seconds())
            eligible = [(depth_series(c, size), c["day"])
                        for c in segments.values() if c is not a]
            others = [(fit(ds, targets)[0], day) for ds, day in eligible
                      if len(ds) >= len(targets)]
            best, other = min(others)
            same, path = fit(depths, targets)
            require(path, "same-day series too short")
            reverse, _ = fit(depths, targets[::-1])
            print(a["day"], size, len(diff), *(sum(x > t for x in diff)
                  for t in (0, 10000, 100000)), delta, 1 + len(others),
                  f"{same:.3f}", f"{best:.3f}", other, f"{reverse:.3f}")
            if a["day"].isoformat() == "2019-05-17":
                print("May (DMD dive, segment dive, DMD minus largest mean in m)",
                      [(k, n, (maxima[k]-depths[n])/1000) for k, n in zip(maxima, path)])
                if size != "30":
                    continue
                early = [r for r in a["data"] if datetime.fromisoformat(r["Date/Time"]) < b["at"]]
                print("May earlier rows, rows with buzz, largest mean (m)", len(early),
                      sum(int(r["Dive no buzzes [#]"]) > 0 for r in early),
                      max(float(r["Dive depth [m]"]) for r in early))


def compare(folder):
    segments = read_release(folder / "964726.tab")
    dives = read_release(folder / "968456.tab")
    days = field_days(folder / "field.pdf")
    require(all(len(set(v["times"])) == 1 for v in dives.values()), "multiple timestamps")
    print("events and rows:", *((len(d), sum(len(v["times"]) for v in d.values()))
                                 for d in (segments, dives)))
    pairs = list(product(segments.values(), dives.values()))
    same_id = [(a, b) for a, b in pairs if a["id"] == b["id"]]
    same_year = [(a, b) for a, b in same_id if a["day"].year == b["day"].year]
    for name, rows in [("Spec ID", same_id), ("year + Spec ID", same_year)]:
        disagree = sum(a["day"] != b["day"] and a["site"] != b["site"] for a, b in rows)
        print(f"{name}: {disagree}/{len(rows)} differ in date AND site")
    print("start_date 964726 968456 Table3_by_date first_minus_tag_s shared_dives earlier_rows")
    match = [(a, b) for a, b in pairs if (a["day"], a["site"]) == (b["day"], b["site"])]
    for a, b in sorted(match, key=lambda p: p[0]["day"]):
        delta = int((a["at"] - b["at"]).total_seconds())
        common = len(a["dives"] & b["dives"])
        early = sum(t < b["at"] for t in a["times"])
        print(a["day"], a["id"], b["id"], ",".join(days.get(a["day"], [])) or "-",
              f"{delta:+d}", f"{common}/{len(b['dives'])}", early)
    print("same date and site:", len(match), "of", len(pairs), "cross-release combinations")
    for size in ("30", "60", "180", "300"):
        counts = Counter((event, stamp) for event, item in segments.items()
                         for duration, stamp in item["rows"] if duration == size)
        print(f"{size}s: {counts.total()} rows, {len(counts)} event-times,"
              f" {sum(c > 1 for c in counts.values())} repeated keys")
    depth_check(segments, match)


def new_zealand(path):
    # Published durations, not the programmed release delay (column four).
    pattern = (r"(?m)^\s*(\d{3}[ab])\s+(\d+-[A-Za-z]+-\d\d)\s+(\d+:\d+)\s+"
               r"([ap])\.m\.\s+\d+\.\d+\s+(\d+\.\d+)\s+\d+\s+\d+\s*$")
    by_day = defaultdict(list)
    entries = re.findall(pattern, pdf_text(path))
    require(len(entries) == 6, "review Table 1 extraction")
    for name, day, time, half, hours in entries:
        start = datetime.strptime(f"{day} {time} {half}m", "%d-%b-%y %I:%M %p")
        by_day[day].append((name, start, start + timedelta(hours=float(hours))))
    for day, records in by_day.items():
        if len(records) < 2:
            continue
        starts = [s for _, s, _ in records]
        ends = [e for _, _, e in records]
        minutes = (min(ends) - max(starts)).total_seconds() / 60
        print("Kaikoura", day, *(r[0] for r in records),
              f"nominal overlap {max(0, minutes):.0f} min (no synchronization inferred)")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    args = p.parse_args()
    compare(args.folder)
    new_zealand(args.folder / "guerra.pdf")
