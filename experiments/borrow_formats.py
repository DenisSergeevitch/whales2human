"""Cross-check T-486's frozen locators against T-1011 and the WAV headers."""
import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path
import wave


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("inputs", type=Path, help="directory with DominicaCodas.csv and wav/")
parser.add_argument("pairs", type=Path, help="T-1011 clip-rows.csv at 16f3ea48")
parser.add_argument("--coverage", type=Path, help="coverage.csv from borrow.py, reads all 594 WAVs")
args = parser.parse_args()
here = Path(__file__).parent
data = args.pairs.read_bytes()
if hashlib.sha256(data).hexdigest() != (
        "32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55"):
    raise ValueError("Expected the pinned T-1011 map, including its original line endings")
lines = {int(r["clip"]): int(r["line"]) for r in csv.DictReader(data.decode().splitlines())}
catalog = rows(args.inputs / "DominicaCodas.csv")
links = [r for r in rows(here / "borrow-links.csv") if r["clip"]]
clips = {int(r["clip"]): r for r in links}
assert len(clips) == len(links) == 594
for clip, r in clips.items():
    # T-1011 counts the header as line 1. Read IDs from the actual row.
    assert catalog[lines[clip] - 2]["codaNUM2018"] == r["uid"], clip
print("Matching clip and catalog ID pairs", len(clips))

selected = {int(r["clip"]): r for r in rows(here / "borrow-audio.csv")}
formats = {}
digest = hashlib.sha256()
for clip in sorted(clips if args.coverage else selected):
    path = args.inputs / "wav" / f"{clip}.wav"
    checksum = hashlib.sha256(path.read_bytes())
    digest.update(checksum.digest())
    with wave.open(str(path)) as wav:
        fmt = wav.getframerate(), wav.getnchannels()
    group = clips[clip]["group"]
    assert formats.setdefault(group, fmt) == fmt, group
    if clip in selected:
        r = selected[clip]
        assert checksum.hexdigest() == r["sha256"]
        assert (r["group"], r["uid"], int(r["hz"])) == (group, clips[clip]["uid"], fmt[0])

counts = Counter(r["group"] for r in selected.values())
for group, n in counts.items():
    print("Selected group", group, "clips", n, "Hz and channels", formats[group])
assert counts == {"64": 4, "826": 6, "1124": 2, "1130": 2, "1133": 6}
assert formats["64"] == (44100, 1)
assert all(formats[k] == (48000, 2) for k in counts if k != "64")

if args.coverage:
    assert digest.hexdigest() == "546f38fa9e3c8f33a9869f7c207bf49a14fa2dbf71b2dabd76d7337797a7fbbe"
    all_formats = Counter(formats[r["group"]] for r in links)
    print("All linked clips by Hz and channels", dict(all_formats))
    assert all_formats == {(44100, 1): 236, (48000, 2): 332, (96000, 2): 26}
    triads = [r for r in rows(args.coverage) if r["level"] == "fragment" and r["mode"] == "5R1"]
    disputed = {r["key"] for r in triads if formats[r["key"]] == (48000, 2)}
    eligible = [r for r in triads if int(r["n_supported"]) == 3]
    assert len(triads) == 19 and len(disputed) == 14
    assert len(eligible) == 9 and sum(int(r["n_cues"]) for r in eligible) == 13
    retained = [r["key"] for r in eligible if r["key"] not in disputed]
    print("Three-label fragments", len(triads), "at 48 kHz", len(disputed))
    print("Eligible 5R1 fragments outside 48 kHz", len(retained), "of", len(eligible))
    assert not retained
