"""Reconstruct W02 speeds and check all three binary decisions, standard library only."""
import csv
import hashlib
import math
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
RELEASE = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
               sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)


def pressure(blob):
    # Only the specific little-endian MATLAB 5 layout in the pinned S06 inputs.
    if blob[126:128] != b'IM':
        raise ValueError("Unexpected MAT layout")
    pos = 128
    p = fs = None
    while pos < len(blob):
        kind, length = struct.unpack_from('<II', blob, pos)
        if kind != 14 or length < 48 or pos + length + 8 > len(blob):
            raise ValueError("Invalid matrix")
        field = blob[pos+40:pos+48]
        if field == b'\x01\0\x01\0p\0\0\0':
            dtype, size = struct.unpack_from('<II', blob, pos+48)
            if dtype != 9 or size != length-48:
                raise ValueError("Expected double pressure")
            p = list(struct.unpack_from(f'<{size//8}d', blob, pos+56))
        if field == b'\x01\0\x02\0fs\0\0':
            fs = blob[pos+48:pos+56]
        pos += length + 8
    if not p or fs != b'\x02\0\x01\0\x0a\0\0\0':
        raise ValueError(f"Expected pressure and 10 Hz, got {fs!r}")
    p[0] = p[1]
    return p


def check(row, call, p):
    tag = row["tag"]
    if call["Whale"] != "1" or not call["REC"].startswith(tag) or int(call["nClicks"]) < 5:
        raise ValueError("Invalid source assignment")
    t = float(call["TsTo"])
    span = sum(float(call[f"ICI{k}"]) for k in range(1, 5))
    fifth = math.floor(10 * (t + span))

    def depth(i):
        if not 4 <= i < len(p):
            raise ValueError("Missing depth")
        return sorted(p[i-4:i+1])[2]

    v = (depth(round((t-1)*10)) - depth(round((t-6)*10))) / 5
    if fifth + 12050 > len(p) or depth(fifth) <= 10:
        raise ValueError("Insufficient depth or coverage")
    consecutive = 0
    away = True
    for i in range(fifth, fifth+12049):
        consecutive = consecutive + 1 if depth(i) <= 10 else 0
        if consecutive == 50:
            away = False
            break
    if (span < .5, v >= .9, away) != tuple(bool(int(row[k])) for k in ("fast","descending","away")):
        raise ValueError(f"Decision mismatch at row {row['dialogue_row']}")
    return v


def extract(root):
    hashes = {path: h for h,path in (line.split() for line in
              (HERE/'inputs.sha256').read_text().splitlines() if ' S06/' in line or ' S01/' in line)}

    def verified(name):
        blob = (root/name).read_bytes()
        if hashlib.sha256(blob).hexdigest() != hashes[name]:
            raise ValueError(f"Bad checksum for {name}")
        return blob

    calls = dict(enumerate(csv.DictReader(verified('S01/sperm-whale-dialogues.csv')
                                         .decode('utf-8-sig').splitlines()), 2))
    with (HERE/'dive-events.csv').open() as f:
        rows = list(csv.DictReader(f))
    result = {}
    for tag in sorted({r['tag'] for r in rows}):
        group = [r for r in rows if r['tag'] == tag]
        name = f"S06/sw{group[0]['date'][2:4]}_{tag[2:]}prh10.mat"
        p = pressure(verified(name))
        if tag in RELEASE:
            p = p[:10*(RELEASE[tag]-30)]
        if not all(map(math.isfinite,p)):
            raise ValueError(name)
        for r in group:
            number = int(r['dialogue_row'])
            result[number] = check(r, calls[number], p)
    if len(result) != 45:
        raise ValueError("Expected 45 events")
    with (HERE/'dive-speeds.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['dialogue_row','speed_m_s'])
        writer.writerows(sorted(result.items()))
    print("Verified 45 events and wrote dive-speeds.csv")


if __name__ == '__main__':
    extract(Path(sys.argv[1]))
