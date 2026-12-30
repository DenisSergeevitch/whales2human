#!/usr/bin/env python3
"""Summarize the public LADC-GEMM ASV manifests and visual tables.

Reads files kept outside the repository. Prints derived counts only.
Does not download audio and does not print positions.
GRIIDC rebuilds each zip wrapper, so this program pins the inner members.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

# Inner members checked 28 December 2026. Zip wrappers are not pinned.
MEMBERS = {
    "asv2015_readme": (
        "R4.x261.233.0001-ReadMe.txt",
        "f19a98b3b129952471b9ac58ae88d326834e1a8ff19d9174f1fa70f56d1a50a3",
    ),
    "asv2015_manifest": (
        "R4.x261.233.0001-file-manifest.txt",
        "68946d094a91bf199f56f2c3dbde0229b066ea492d8f8b1dc70b8303bb66f4d4",
    ),
    "asv2015_hashes": (
        "R4.x261.233.0001.hashes.txt",
        "a7f0b9a9551bec646b00f4d29ab012e50e3c7d8742a876c804b705aac0d08654",
    ),
    "asv2017_readme": (
        "R4.x261.233.0002-ReadMe.txt",
        "fefb21e6060dcc86920b7b5cd350f6aef81281016d4a0e3573b5f6f474f5b387",
    ),
    "asv2017_manifest": (
        "R4.x261.233.0002-file-manifest.txt",
        "663aad026c90eb08207dc0ba27a09b6e23eb4d10cac40f96c88bb462fd8d663e",
    ),
    "asv2017_hashes": (
        "R4.x261.233.0002.hashes.txt",
        "46917a14433bdecae960a73b1b8e3d47844c3ccd6c0a128d48c7238b066e37a0",
    ),
    "vis2015_xlsx": (
        "LADC-GEMM Observation Data (GMT).xlsx",
        "76d7b8159e9832ae206720594e3af3629f901367fbc0517b6c8df7b12dd79782",
    ),
    "vis2017_xlsx": (
        "LADC-GEMM Observation Data_2017.xlsx",
        "657a26c26c7f729410233df6f3841f9c3715557fdeda1bc04e44ea3974e880fe",
    ),
    "vis2017_ethogram": (
        "Ethogram codes.pdf",
        "4a859e633c74e304fc798079284bea02bacadc61aefcca2fb694af50aaa17efe",
    ),
}

RATE_HZ = 500_000
BYTES_PER_SAMPLE = 2
WAV_HEADER_BYTES = 44
MATCH_TOLERANCE_S = 1.0


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_path(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def colrow(cell_ref: str) -> tuple[int, int]:
    match = re.match(r"([A-Z]+)(\d+)", cell_ref)
    if not match:
        raise ValueError(cell_ref)
    col = 0
    for char in match.group(1):
        col = col * 26 + ord(char) - 64
    return col, int(match.group(2))


def read_xlsx(data: bytes) -> list[dict[int, str | None]]:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", NS):
                shared.append("".join(node.text or "" for node in item.findall(".//m:t", NS)))
        sheet = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        rows: dict[int, dict[int, str | None]] = defaultdict(dict)
        for cell in sheet.findall(".//m:c", NS):
            ref = cell.get("r")
            if not ref:
                continue
            col, row = colrow(ref)
            value_node = cell.find("m:v", NS)
            value = None
            if cell.get("t") == "s" and value_node is not None and value_node.text is not None:
                value = shared[int(value_node.text)]
            elif value_node is not None:
                value = value_node.text
            rows[row][col] = value
    return [rows[index] for index in sorted(rows)]


def excel_date(value: str | None) -> str:
    if value is None:
        raise ValueError("missing date")
    return (datetime(1899, 12, 30) + timedelta(days=float(value))).date().isoformat()


def wav_rows(text: str) -> list[tuple[int, str]]:
    rows = []
    for line in text.splitlines():
        if not line or line[0] in "%#":
            continue
        parts = line.split(",", 3)
        if len(parts) == 4 and parts[3].lower().endswith(".wav"):
            rows.append((int(parts[0]), parts[3].replace("\\", "/").split("/")[-1]))
    return rows


def platform_of(name: str) -> str:
    if name.startswith("CE"):
        return "CE"
    if name.startswith("CW"):
        return "CW"
    return "other"


def date_of(name: str) -> str:
    match = re.search(r"(20\d{6})", name)
    if not match:
        raise ValueError(name)
    raw = match.group(1)
    return f"{raw[:4]}-{raw[4:6]}-{raw[6:]}"


def start_of(name: str) -> datetime:
    match = re.search(r"(20\d{6})_(\d{6})", name)
    if not match:
        raise ValueError(name)
    return datetime.strptime(match.group(1) + match.group(2), "%Y%m%d%H%M%S")


def hours(byte_count: int, channels: int) -> float:
    return byte_count / (RATE_HZ * BYTES_PER_SAMPLE * channels) / 3600


def duration_s(size: int, channels: int) -> float:
    payload = size - WAV_HEADER_BYTES
    return payload / (RATE_HZ * BYTES_PER_SAMPLE * channels)


def find_member_bytes(folder: Path, basename: str) -> bytes:
    candidates: list[bytes] = []
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.name == basename:
            candidates.append(path.read_bytes())
    for archive_path in sorted(folder.glob("*.zip")):
        with zipfile.ZipFile(archive_path) as archive:
            for name in archive.namelist():
                if name.replace("\\", "/").split("/")[-1] == basename:
                    candidates.append(archive.read(name))
    if not candidates:
        raise SystemExit(f"missing {basename} under the input folder")
    hashes = {sha256_bytes(data) for data in candidates}
    if len(hashes) != 1:
        raise SystemExit(f"{basename} copies disagree: {sorted(hashes)}")
    return candidates[0]


def load_members(folder: Path) -> dict[str, bytes]:
    loaded = {}
    for key, (basename, expected) in MEMBERS.items():
        data = find_member_bytes(folder, basename)
        got = sha256_bytes(data)
        if got != expected:
            raise SystemExit(f"{basename} sha256 {got} != {expected}")
        loaded[key] = data
    return loaded


def observed_wrappers(folder: Path) -> list[str]:
    lines = []
    for path in sorted(folder.glob("*.zip")):
        lines.append(f"zip_wrapper_observed {path.name} {sha256_path(path)}")
    return lines


def channel_matches(items: list[tuple[int, str]]) -> tuple[int, int, int, int, int]:
    ordered = sorted(((start_of(name), name, size) for size, name in items), key=lambda row: (row[0], row[1]))
    pairs = mono = stereo = neither = nonpositive = 0
    for index in range(len(ordered) - 1):
        start, name, size = ordered[index]
        next_start = ordered[index + 1][0]
        gap = (next_start - start).total_seconds()
        pairs += 1
        if gap <= 0:
            nonpositive += 1
            neither += 1
            continue
        mono_hit = abs(duration_s(size, 1) - gap) <= MATCH_TOLERANCE_S
        stereo_hit = abs(duration_s(size, 2) - gap) <= MATCH_TOLERANCE_S
        if mono_hit and not stereo_hit:
            mono += 1
        elif stereo_hit and not mono_hit:
            stereo += 1
        else:
            neither += 1
    return pairs, mono, stereo, neither, nonpositive


def summarize_asv(label: str, hash_text: str) -> list[str]:
    rows = wav_rows(hash_text)
    lines = [f"{label} wav files {len(rows)}"]
    by_platform: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for size, name in rows:
        by_platform[platform_of(name)].append((size, name))
    for platform in sorted(by_platform):
        items = by_platform[platform]
        dates = Counter(date_of(name) for _, name in items)
        total = sum(size for size, _ in items)
        tiny = sum(1 for size, _ in items if size < 100_000)
        pairs, mono, stereo, neither, nonpositive = channel_matches(items)
        lines.append(
            f"{label} {platform} files {len(items)} bytes {total} "
            f"hours_if_stereo {hours(total, 2):.2f} hours_if_mono {hours(total, 1):.2f} "
            f"tiny_under_100000 {tiny}"
        )
        lines.append(
            f"{label} {platform} consecutive_pairs {pairs} "
            f"match_mono_1s {mono} match_stereo_1s {stereo} "
            f"match_neither {neither} nonpositive_gap {nonpositive}"
        )
        for day in sorted(dates):
            lines.append(f"{label} {platform} {day} {dates[day]}")
    return lines


def summarize_visual(label: str, data: bytes, species_col: int, date_col: int, behavior_start: int) -> list[str]:
    rows = read_xlsx(data)
    header = rows[0]
    if header.get(species_col) != "Species":
        raise SystemExit(f"{label}: species column is not Species")
    records = [row for row in rows[1:] if row.get(1)]
    species = Counter(row.get(species_col) or "" for row in records)
    sperm = [row for row in records if (row.get(species_col) or "") == "SP"]
    by_date = Counter(excel_date(row.get(date_col)) for row in sperm)
    fluke = 0
    vocal = 0
    cue_col = species_col + 1
    for row in sperm:
        behaviors = " ".join(str(row.get(col) or "") for col in range(behavior_start, behavior_start + 8))
        tokens = behaviors.replace(",", " ").split()
        if "FOD" in tokens:
            fluke += 1
        cue = str(row.get(cue_col) or "")
        if re.search(r"\bV\b", cue) or "hydrophone" in cue.lower():
            vocal += 1
    lines = [
        f"{label} encounters {len(records)} sperm_whale {len(sperm)} "
        f"sperm_with_fluke_out_dive {fluke} sperm_cue_vocal_or_hydrophone {vocal}"
    ]
    for code, count in sorted(species.items()):
        lines.append(f"{label} species {code} {count}")
    for day in sorted(by_date):
        lines.append(f"{label} sperm_whale {day} {by_date[day]}")
    return lines


def run(folder: Path) -> str:
    members = load_members(folder)
    lines = [f"member {key} {MEMBERS[key][1]}" for key in MEMBERS]
    lines.extend(observed_wrappers(folder))
    lines.extend(summarize_asv("asv2015", members["asv2015_hashes"].decode("utf-8", "replace")))
    lines.extend(summarize_asv("asv2017", members["asv2017_hashes"].decode("utf-8", "replace")))
    lines.extend(summarize_visual("vis2015", members["vis2015_xlsx"], 17, 2, 25))
    lines.extend(summarize_visual("vis2017", members["vis2017_xlsx"], 15, 2, 24))
    return "\n".join(lines) + "\n"


def self_test() -> None:
    assert excel_date("42179") == "2015-06-24"
    assert excel_date("42895") == "2017-06-09"
    assert platform_of("CE__20150624_180818_138.wav") == "CE"
    assert platform_of("CW_20170614_122641_208.wav") == "CW"
    assert date_of("CW_20150701_141711_989.wav") == "2015-07-01"
    assert start_of("CE__20150624_180818_138.wav") == datetime(2015, 6, 24, 18, 8, 18)
    # Earlier two-channel hour reading of the 2015 C-Worker bytes.
    assert abs(hours(1_137_531_901_892, 2) - 157.99) < 0.01
    # 600 s one-channel file: 44-byte header plus 500 kHz, 16-bit, one channel.
    mono_size = WAV_HEADER_BYTES + RATE_HZ * BYTES_PER_SAMPLE * 600
    pairs, mono, stereo, neither, nonpositive = channel_matches(
        [(mono_size, "CE__20150625_132234_125.wav"), (100, "CE__20150625_133234_175.wav")]
    )
    assert (pairs, mono, stereo, neither, nonpositive) == (1, 1, 0, 0, 0)
    print("SELF_TEST_PASS")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", help="folder holding the four zip files or their inner members, outside the repository")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.folder:
        parser.error("folder is required unless --self-test is set")
    sys.stdout.write(run(Path(args.folder)))


if __name__ == "__main__":
    main()
