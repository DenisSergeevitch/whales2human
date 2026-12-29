"""Check proposed windows against a local snapshot of public hold notices."""
import argparse
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys

DEFAULT = Path(__file__).with_name("registry.json")
HEADER = ["source", "recorder", "recording", "start_s", "end_s", "pad_s"]
# SHA-256 of sorted held basenames joined by LF with no final LF.
HELD_SHA = "4c6ce9191463f3168c8b76c9d8ddb7ecaf623b55eca8f9f28be3548b8783e051"
AMAR = re.compile(r"(?:(AMAR[0-9]{3})\.)?([0-9]{8}T[0-9]{6}Z)(?:\.(?:WAV|FLAC))?")


def require(ok):
    if not ok:
        raise ValueError("invalid input")


def aliases(groups):
    index = {}
    for key, names in groups.items():
        require(isinstance(names, list))
        for name in [key, *names]:
            require(name and name.strip().upper() == name and name not in index)
            index[name] = key
    return index


def micros(value):
    # Reject sub-microsecond precision rather than rounding an interval inward.
    require(re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{1,6})?", value))
    return int(Decimal(value) * 1_000_000)


def interval(start, end, pad="0"):
    extra = micros(pad)
    if start == end == "":
        return None
    a, b = micros(start), micros(end)
    require(a < b)
    return a - extra, b + extra


def overlap(a, b):
    # Missing limits stand for the full recording.
    return a is None or b is None or max(a[0], b[0]) < min(a[1], b[1])


def recording(value, recorder):
    if not value:
        return None
    m = AMAR.fullmatch(value.upper())
    require(m and (not m[1] or m[1] == recorder))
    return datetime.strptime(m[2], "%Y%m%dT%H%M%SZ")


def held_files(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        names = sorted(r["path"].split("/")[-1] for r in csv.DictReader(stream)
                       if r["split"] == "held")
    require(hashlib.sha256("\n".join(names).encode()).hexdigest() == HELD_SHA)
    return {(n.split(".")[0], recording(n, n.split(".")[0])) for n in names}


def unique(pairs):
    require(len(pairs) == len(dict(pairs)))
    return dict(pairs)


def registry(raw):
    data = json.loads(raw, object_pairs_hook=unique)
    fields = {"checked_utc", "sources", "recorders", "holds"}
    require(fields <= data.keys() <= fields | {"views"})
    datetime.strptime(data["checked_utc"], "%Y-%m-%dT%H:%M:%SZ")
    src = {name: (key,) for name, key in aliases(data["sources"]).items()}
    devices = {k: aliases(v) for k, v in data["recorders"].items()}
    require(devices.keys() <= data["sources"].keys())
    # A derived table can combine two archives. Expand only registered names,
    # never read a path supplied in a proposal.
    for folder, view in data.get("views", {}).items():
        require(set(view) == {"aliases", "archives"})
        archives = view["archives"]
        require(isinstance(archives, list) and archives and
                len(archives) == len(set(archives)) and set(archives) <= devices.keys())
        require(re.fullmatch(r"[A-Z0-9-]+", folder))
        names = aliases({folder: view["aliases"]})
        for name in (*names, f"EXPERIMENTS/{folder}", f"EXPERIMENTS/{folder}/"):
            require(name not in src)
            src[name] = tuple(archives)
    ids = set()
    required = {"id", "pr", "owner", "source", "question", "scope", "plan",
                "earliest_utc", "release"}
    for h in data["holds"]:
        require(required <= h.keys() <= required |
                {"recorders", "days", "file", "window_s", "reported_release"})
        require(re.fullmatch("[a-z0-9-]+", h["id"]) and h["id"] not in ids)
        ids.add(h["id"])
        require(type(h["pr"]) is int and h["pr"] > 0)
        require(h["owner"].startswith("@") and h["plan"].startswith("https://github.com/"))
        require(h["source"] in data["sources"] and h["question"] and h["scope"])
        if h["earliest_utc"] is not None:
            datetime.strptime(h["earliest_utc"], "%Y-%m-%dT%H:%M:%SZ")
        for link in (h.get("reported_release"), h["release"]):
            if link is None:
                continue
            require(re.fullmatch(r"https://github\.com/DenisSergeevitch/whales2human/"
                                 r"pull/" + str(h["pr"]) + r"#(?:issuecomment|pullrequestreview)-[0-9]+",
                                 link))
        if "recorders" in h:
            require(isinstance(h["recorders"], list) and h["recorders"])
            for name in h["recorders"]:
                require(name in data["recorders"][h["source"]])
        if "days" in h:
            require(h["days"] and "recorders" in h)
            for a, b in h["days"]:
                require(date.fromisoformat(a).isoformat() == a)
                require(date.fromisoformat(b).isoformat() == b and a <= b)
        if "file" in h:
            require(h["source"] in devices and len(h["recorders"]) == 1)
            require(recording(h["file"], h["recorders"][0]))
        if "window_s" in h:
            require("file" in h and len(h["window_s"]) == 2 and interval(*h["window_s"]))
    require(ids)
    return src, devices, data["holds"]


def candidates(row, src, devices):
    require(len(row) == len(HEADER))
    key, device, file, start, end, pad = [x.strip().upper() for x in row]
    when = interval(start, end, pad)
    proposals = []
    for source in src[key]:
        if source not in devices:
            # Only archive-wide screening available for tags and Rockhoppers.
            proposals.append((source, None, None, when))
            continue
        if device and device not in devices[source]:
            continue
        recorder = devices[source][device] if device else None
        stamp = recording(file, recorder)
        require(not stamp or recorder)
        require(stamp or not when)
        proposals.append((source, recorder, stamp, when))
    require(proposals)  # Unknown device in every candidate archive.
    return proposals


def matches(rule, proposal, held):
    source, recorder, stamp, when = proposal
    if rule["release"] is not None or rule["source"] != source:
        return False
    if recorder is None or "recorders" not in rule:
        return True
    if recorder not in rule["recorders"]:
        return False
    if stamp is None:
        return True
    if rule["id"] == "1545" and held is not None and (recorder, stamp) not in held:
        return False
    if "file" in rule and stamp != recording(rule["file"], recorder):
        return False
    if "window_s" in rule and not overlap(interval(*rule["window_s"]), when):
        return False
    if "days" in rule and when:
        # Keep the nominal file day too, even for excerpts crossing midnight.
        lo = min(stamp, stamp + timedelta(microseconds=when[0])).date().isoformat()
        hi = max(stamp, stamp + timedelta(microseconds=when[1]-1)).date().isoformat()
        return any(a <= hi and b >= lo for a, b in rule["days"])
    return True


def scan(stream, index, held=None):
    rows = csv.reader(stream, strict=True)
    require(next(rows, None) == HEADER)
    sources, devices, holds = index
    hits = set()
    n = 0
    for n, row in enumerate(rows, 1):
        for p in candidates(row, sources, devices):
            for rule in holds:
                if matches(rule, p, held):
                    hits.add(rule["id"])
    require(n)
    return sorted(hits)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("windows", type=Path)
    parser.add_argument("--registry", type=Path, default=DEFAULT)
    parser.add_argument("--adeon", type=Path, help="T-1545 public file manifest")
    args = parser.parse_args(argv)
    try:
        index = registry(args.registry.read_text(encoding="utf-8"))
        held = held_files(args.adeon) if args.adeon else None
        with args.windows.open(encoding="utf-8-sig", newline="") as stream:
            hits = scan(stream, index, held)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError,
            OverflowError, csv.Error):
        print("STOP: check window fields, source and recorder aliases, registry and manifest.",
              file=sys.stderr)
        return 2
    if hits:
        print("REVIEW:", ", ".join(hits))
        return 1
    print("No listed overlap. Still check encounters, newer drafts and steward restrictions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
