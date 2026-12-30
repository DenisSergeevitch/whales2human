"""Recount two necessary conditions. No caller inference or network access."""

import argparse
import csv
from dataclasses import dataclass
import hashlib
import io
import json
import lzma
import math
from pathlib import Path
import re

SPAN = 47 * 0.25
OLD = "fb9e3153b923af13cddc127ebdcdb0b8dc9382b93793b4d47e129a680ee8985f"
NEW = "d2399a2a9738d9a4161112aff15e9c2f1a25ed2ba4867e7c43919f41f73f5e1e"
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SENSORS = "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f"
ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Cut:
    seconds: float | None
    cue: int | None
    others: bool
    tagged: bool
    vocal: bool
    timed: bool
    rate: int
    channel: str


def checked(path, digest, *, normalize=False):
    data = path.read_bytes()
    if normalize:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"different release: {path.name}")
    return data


def ceiling(clicks, dives):
    # Give every dive one mark. Its first block then costs 47 more,
    # additional blocks cost 48. Take the smaller bound.
    if not 1 <= dives <= clicks:
        raise ValueError("each represented dive needs at least one mark")
    return min(clicks // 48, (clicks - dives) // 47)


def catalogue(path, digest):
    text = lzma.decompress(checked(path, digest)).decode()
    decoder = json.JSONDecoder()
    start = re.compile(r"\S")
    pos, cuts = 0, {}
    while match := start.search(text, pos):
        row, pos = decoder.raw_decode(text, match.start())
        key = row["record_number"]
        if not key.startswith("91003") or (row["observation_date"] or "")[:10] != "1991-10-21":
            continue
        names = {x.get("name", "").lower() for x in row["animal"]["genus"]}
        if not names.intersection({"physeter catodon", "physeter macrocephalus"}):
            continue
        if key in cuts:
            raise ValueError("duplicate recording key")
        value = row["signal"].get("cut_size")
        seconds = float(value) if value is not None else math.nan
        position = row["signal"]["position"]
        note = row["note"].lower()
        cuts[key] = Cut(
            seconds if math.isfinite(seconds) and seconds > 0 else None,
            position.get("cue"), "two other whales heard" in note,
            "lone clicker - tagged whale" in note, bool(row["animal"]["vocal"]),
            position.get("time") is not None, row["sound"]["sample_rate"],
            row["sound"]["channel"]["_source_nc"],
        )
    return cuts


def summarize(cuts):
    valid = {k: v for k, v in cuts.items() if v.seconds is not None}
    print("cuts, unknown, tagged note, vocal list, position time:", len(cuts),
          len(cuts) - len(valid), sum(v.tagged for v in cuts.values()),
          sum(v.vocal for v in cuts.values()), sum(v.timed for v in cuts.values()))
    cues = []
    for passes in (False, True):
        group = [v for v in valid.values() if (v.seconds >= SPAN) == passes]
        cues.append({v.cue for v in group if v.cue is not None})
        times = [v.seconds for v in group]
        print("at least", SPAN, passes, "cuts, min, max, others heard, cues:",
              len(group), min(times, default=None), max(times, default=None),
              sum(v.others for v in group), len(cues[-1]))
    print("shared cues:", len(cues[0] & cues[1]))
    return sorted(k for k, v in valid.items() if v.seconds >= SPAN)


def streaminfo(data):
    if (len(data) < 42 or data[:4] != b"fLaC" or data[4] & 127
            or data[5:8] != b"\x00\x00\x22"):
        raise ValueError("expected native FLAC with STREAMINFO")
    fields = int.from_bytes(data[18:26], "big")
    rate, channels, samples = fields >> 44, 1 + ((fields >> 41) & 7), fields % (1 << 36)
    if not rate or not samples:
        raise ValueError("unknown rate or length")
    return rate, channels, samples, data[26:42]


def files(directory, keys, cuts):
    manifest = ROOT / "w01-watkins-gap/inputs.sha256"
    lines = manifest.read_text(encoding="utf8").splitlines()
    pins = {name: digest for digest, name, _ in map(str.split, lines)}
    # Post hoc: check the channel description in the original CSV too.
    data = checked(directory / "raw-source.csv", pins["raw-source.csv"])
    rows = [r for r in csv.DictReader(io.StringIO(data.decode(), newline='')) if r["RN"] in keys]
    if sorted(r["RN"] for r in rows) != keys:
        raise ValueError("missing or repeated cut")
    for row in rows:
        cut = cuts[row["RN"]]
        if (row["NC"], int(row["CU"].split()[0]), int(row["SR"]), float(row["CS"])) != (
                cut.channel, cut.cue, cut.rate, cut.seconds):
            raise ValueError("catalogue disagrees with source fields")
    print("original channel codes:", sorted({r["NC"] for r in rows}))
    identities = set()
    for key in keys:
        name = key + ".flac"
        rate, channels, samples, pcm = streaminfo(checked(directory / name, pins[name]))
        if any(pcm):
            identities.add(pcm)
        print("catalogue rate, FLAC rate, channels, samples, seconds, passes:",
              cuts[key].rate, rate, channels, samples, samples / rate, samples / rate >= SPAN)
    print("distinct nonzero PCM digests:", len(identities))


def may_keys(path):
    manifest = ROOT / "behaviour-labels/inputs.sha256"
    tags = re.findall(rb"sw16_(\d{3})([a-z])prh", checked(manifest, SENSORS, normalize=True))
    names = {b"sw16_" + day + side for day, side in tags if 122 <= int(day) <= 152}
    data = checked(path, CLICKS)
    for name in sorted(names):
        key = b"sw16_134ad" if name == b"sw16_134a" else name
        print(name.decode(), key.decode(), b'"' + key + b'"' in data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--files", type=Path)
    parser.add_argument("--clall", type=Path)
    args = parser.parse_args()
    for whale, n, d in [(4, 414, 5), (5, 46, 2)]:  # S785P Table I
        print("whale, pooled, respecting dives:", whale, n // 48, ceiling(n, d))
    older = catalogue(args.old, OLD)
    newer = catalogue(args.new, NEW)
    if older != newer:
        raise ValueError("selected catalogue fields differ")
    selected = summarize(newer)
    if args.files:
        files(args.files, selected, newer)
    if args.clall:
        may_keys(args.clall)
