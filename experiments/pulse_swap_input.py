"""Offline S04 reader and donor selection for pulse-swap-plan.md.

Release(data, decoder) takes the parent of S04 and a trusted absolute FLAC
executable. No workbook application, macros, shell or intermediate audio files.
Worksheet rows are one-based including the header. Times are samples at 60 kHz.
"""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain, combinations, product
from math import isfinite
from pathlib import Path
import runpy
from struct import pack, unpack_from
import subprocess

import numpy as np


DECODER_SHA256 = "60841f9438638498968fd0092de0d8b3dea3662210357cfa01722a6e0c1a3b8d"
MANIFEST_READER = "6d3024d4c1286accfd717e5d11deb7fa92abad295d91fa4a39c1dba7f4b06c26"
MANIFESTS = {
    "may-audio.sha256": "79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86",
}

# May 20 uses one recorder, excluding the paired excerpts and disputed B27.
# May 23 file 8 is a sensitivity only. Retain numeric order for noise donors.
A = [f"sw140b_Coda_{i}" for i in (11, 12, 13, 14, 25)]
B = [f"sw143a_Coda_{i}" for i in (1, 2, 3, 4, 5, 6, 7, 9)]
C = [f"sw143a_Coda_{i}" for i in range(1, 10)]
allfiles = A + C


def panels():
    return {"20": A, "23": B, "23+": C}


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _verified(path, digest):
    _require(path.is_file() and not path.is_symlink(), "Expected a regular file")
    _require(path.stat().st_size <= 40_000_000, "Oversized S04 input or decoder")
    raw = path.read_bytes()
    _require(sha256(raw).hexdigest() == digest, f"Digest mismatch for {path.name}")
    return raw


def _pins():
    # Pin only the 27 worksheet rows. Other studies can extend inputs.sha256.
    helper = Path(__file__).with_name("burst_input.py")
    _verified(helper, MANIFEST_READER)
    api = runpy.run_path(str(helper))
    rows = api["manifest"]("inputs.sha256", {f"S04/{f}.xls" for f in api["FILES"]}, api["BASE"])
    pins = {Path(name).name: key for name, key in rows.items()}
    for filename, digest in MANIFESTS.items():
        raw = _verified(Path(__file__).with_name(filename), digest)
        for line in raw.decode().splitlines():
            key, name = line.split()
            if name.startswith("S04/sw"):
                base = Path(name).name
                _require(name == "S04/" + base and base not in pins, "Bad manifest")
                pins[base] = key
    _require(len(pins) == 54, "Incomplete S04 archive list")
    return pins


def _workbook(raw):
    """Read only the regular-sector Workbook stream of the pinned OLE files."""
    _require(raw[:8] == bytes.fromhex("d0cf11e0a1b11ae1"), "Bad OLE header")
    sectors = [raw[i:i+512] for i in range(512, len(raw), 512)]
    nfat, root = unpack_from("<II", raw, 44)
    _require(0 < nfat <= 109 and len(raw) % 512 == 0, "Unsupported OLE layout")
    fat = []
    for i in unpack_from(f"<{nfat}I", raw, 76):
        fat.extend(unpack_from("<128I", sectors[i]))

    def stream(i):
        result = bytearray()
        seen = set()
        while i != 0xfffffffe:
            _require(i < len(sectors) and i not in seen, "Broken OLE sector chain")
            seen.add(i)
            result.extend(sectors[i])
            i = fat[i]
        return result

    directory = stream(root)
    offset = directory.find("Workbook\0".encode("utf-16le"))
    _require(offset >= 0 and offset % 128 == 0, "Missing Workbook entry")
    first, size = unpack_from("<IQ", directory, offset + 116)
    data = stream(first)
    _require(4096 <= size <= len(data), "Unsupported Workbook size")
    return data[:size]


def _sheet(raw):
    """Read numeric literals only from the single sheet in this release."""
    data = _workbook(raw)

    def records(pos):
        while pos < len(data):
            tag, size = unpack_from("<HH", data, pos)
            pos += 4
            _require(pos + size <= len(data), "Truncated BIFF record")
            if tag == 10:
                return
            _require(tag not in (6, 0x206, 0x406, 0x4bc, 0x221, 0x2f),
                     "Formula or encryption in S04 workbook")
            yield tag, data[pos:pos+size]
            pos += size
        raise ValueError("Missing BIFF end record")

    # RK stores a signed 30-bit integer or the high bits of a float64.
    def rk(value):
        x = value >> 2 if value & 2 else unpack_from("<d", pack("<ii", 0, value & ~3))[0]
        return x / 100 if value & 1 else x

    [start] = [unpack_from("<I", b)[0] for tag, b in records(0) if tag == 0x85]
    cells = defaultdict(dict)
    for tag, b in records(start):
        if tag not in (0x203, 0x27e, 0xbd):  # NUMBER, RK, MULRK
            continue
        row, col = unpack_from("<HH", b)
        if tag == 0x203:
            values = [unpack_from("<d", b, 6)[0]]
        else:
            values = [rk(unpack_from("<i", b, i)[0]) for i in range(6, len(b)-3, 6)]
        for j, value in enumerate(values, col):
            _require(j not in cells[row+1] and isfinite(value), "Bad numeric cell")
            cells[row+1][j] = value

    if not any(1 in r for r in cells.values()):
        return {}  # Eight sheets have no numeric wearer column.
    rows = {}
    for i, r in sorted(cells.items()):
        _require(r[1] in (0, 1) and r[0] == int(r[0]) > 0, "Bad role or click count")
        cols = sorted(j for j in r if j >= 4)
        _require(cols == list(range(4, int(r[0]) + 4)), "Missing or extra marks")
        ticks = tuple(round(60000 * r[j]) for j in cols)
        _require(all(a < b for a, b in zip(ticks, ticks[1:])), "Unordered marks")
        rows[i] = int(r[1]), ticks
    return rows


def _duplicates(sheets):
    # Compare complete gap sequences across all role files before choosing views.
    duplicates = set()
    for f, g in combinations(sheets, 2):
        if f[:5] != g[:5]:
            continue
        for (i, (_, x)), (j, (_, y)) in product(sheets[f].items(), sheets[g].items()):
            if len(x) == len(y) and all(abs((b-a) - (d-c)) <= 120
                                        for a, b, c, d in zip(x, x[1:], y, y[1:])):
                duplicates.update(((f, i), (g, j)))
    return duplicates


def rms(x):
    return np.sqrt(np.mean(np.square(x, dtype=float)))


def _window(x, k):
    _require(120 <= k <= len(x) - 120, "Missing 4 ms cut")
    y = x[k-120:k+120].astype(float)
    return y - y.mean()


def center(x, k):
    """Earliest largest absolute deviation in the half-open ±2 ms window."""
    y = abs(_window(x, k))
    j = int(np.argmax(y))
    return k - 120 + j, float(y[j])


def snippet(x, j):
    y = _window(x, j)
    taper = 0.5 * (1 - np.cos(np.linspace(0, np.pi, 15)))
    y[:15] *= taper
    y[-15:] *= taper[::-1]
    norm = np.linalg.norm(y)
    _require(norm > 0, "Zero donor norm")
    return y / norm


def roster(rows, role, clean):
    """Exclusion counts, chronological pairs, and unused worksheet row numbers."""
    counts = Counter()
    available = []
    for i, row in rows.items():
        if row["role"] != role:
            continue
        counts["calls"] += 1
        if row["exclude"]:
            counts[row["exclude"]] += 1
            continue
        # These flags can overlap. Record them in both panels.
        if row["full"]:
            counts["full"] += 1
        if row["weak"]:
            counts["weak"] += 1
        if not clean or not (row["full"] or row["weak"]):
            available.append(i)
    available.sort(key=lambda i: (rows[i]["t"][0], i))
    counts["available"] = len(available)
    pairs = []
    j = 0
    while j + 1 < len(available):
        i, k = available[j:j+2]
        a, b = rows[i], rows[k]
        pos = sorted(a["pos"] + b["pos"])
        if b["t"][0] - a["t"][0] > 30 * 60000:
            counts["far"] += 1
        elif (any(v-u < 240 for u, v in zip(pos, pos[1:]))
              or len(set(a["hashes"] + b["hashes"])) != 6):
            counts["joint"] += 1
        else:
            pairs.append((i, k))
            j += 1
        j += 1
    spare = sorted(set(available) - set(chain.from_iterable(pairs)))
    counts["remaining"] = len(spare)
    counts["pairs"] = len(pairs)
    return counts, pairs, spare


def _backgrounds(n, rows, pairs):
    donors = [rows[i] for i in chain.from_iterable(pairs)]
    pos = sorted(p for row in donors for p in row["pos"])
    _require(all(v-u >= 240 for u, v in zip(pos, pos[1:])), "Shared donor samples")
    _require(len({h for row in donors for h in row["hashes"]}) == len(pos),
             "Repeated donor waveform")
    return [t for t in range(0, n - 30000 + 1, 30000)
            if all(p+120 <= t or p-120 >= t+30000 for p in pos)]


class Release:
    def __init__(self, data, decoder):
        self.root = Path(data) / "S04"
        _require(self.root.is_dir() and not self.root.is_symlink(), "Missing S04 directory")
        _require(Path(decoder).is_absolute(), "Supply an absolute FLAC path")
        self.decoder = Path(decoder).resolve(strict=True)
        _verified(self.decoder, DECODER_SHA256)
        self.pins = _pins()
        self.sheets = {}
        for name, digest in sorted(self.pins.items()):
            if name.endswith(".xls"):
                rows = _sheet(_verified(self.root / name, digest))
                if rows:
                    self.sheets[name[:-4]] = rows
        _require(len(self.sheets) == 19 and set(allfiles) <= self.sheets.keys(),
                 "Missing role-assigned files")
        self.dupes = _duplicates(self.sheets)
        for f in self.sheets:
            self._clip(f)  # Check all assigned streams before the first decode.

    def _clip(self, f):
        _require(f in self.sheets, "Unknown S04 recording")
        name = f + ".flac"
        raw = _verified(self.root / name, self.pins[name])
        _require(raw[:4] == b"fLaC" and raw[4] & 127 == 0 and raw[5:8] == b"\0\0\x22",
                 "Missing FLAC STREAMINFO")
        info = int.from_bytes(raw[18:26], "big")
        n = info & ((1 << 36) - 1)
        _require(info >> 36 == (60000 << 8 | 15) and 0 < n < 45_000_000,
                 "Expected 60 kHz mono signed 16-bit recording")
        return raw, n

    def decode(self, f):
        raw, n = self._clip(f)
        _verified(self.decoder, DECODER_SHA256)
        pcm = subprocess.run(
            [str(self.decoder), "--decode", "--silent", "--stdout", "--force-raw-format",
             "--endian=little", "--sign=signed", "-"],
            input=raw, stdout=subprocess.PIPE, check=True, timeout=90, env={"LC_ALL": "C"}
        ).stdout
        _require(len(pcm) == 2 * n, "Decoded sample count mismatch")
        return np.frombuffer(pcm, dtype="<i2")

    def collect(self, f, x):
        """Keep every row and its first exclusion, then flag clipping and low peaks."""
        marks = [(i, j, t) for i, (_, seq) in self.sheets[f].items()
                 for j, t in enumerate(seq)]
        rows = {}
        for i, (role, t) in self.sheets[f].items():
            row = rows[i] = dict(role=role, line=i, t=t, exclude="")
            if len(t) < 3:
                row["exclude"] = "short"
            elif (f, i) in self.dupes:
                row["exclude"] = "dup"
            elif any((i, k) != (j, m) and abs(t[k]-s) <= 720
                     for k in range(3) for j, m, s in marks):
                row["exclude"] = "crowd"
            elif t[0] < 120 or t[2] + 120 > len(x):
                row["exclude"] = "edge"
            if row["exclude"]:
                continue

            pos, peaks = zip(*(center(x, k) for k in t[:3]))
            if pos[0] < 1440 or pos[2] + 240 > len(x):
                row["exclude"] = "edge"
                continue
            cuts = [x[p-120:p+120] for p in pos]
            if min(peaks) == 0 or any(np.ptp(u.astype(int)) == 0 for u in cuts):
                row["exclude"] = "zero"
                continue
            prior = tuple(rms(x[p-1440:p-240]) for p in pos)
            full = sum(int(np.count_nonzero((w == -32768) | (w == 32767)))
                       for w in (x[p-240:p+240] for p in pos))
            earlier = t[0] - 1800, t[2] - 1800
            shifted = None
            if min(earlier) >= 240 and all(abs(u-v) > 360 for u in earlier for _, _, v in marks):
                shifted = [center(x, u)[0] for u in earlier]
            row.update(pos=pos, peaks=peaks, prior=prior, full=full, shifted=shifted,
                       weak=any(a < 5*b for a, b in zip(peaks, prior)),
                       hashes=[sha256(z.tobytes()).hexdigest() for z in cuts])
        return rows

    def assemble(self):
        """Return trial rows, file metadata, and exclusions by panel, role, rule, file.

        Trial fields are day, role, clean, file, donor A, donor B, background file,
        block start and unused rows. Freeze the complete result before scoring.
        """
        trials, sources, lengths, stats = [], {}, {}, {}
        for f in allfiles:
            x = self.decode(f)
            lengths[f] = len(x)
            sources[f] = self.collect(f, x)
        for (day, files), role, clean in product(panels().items(), (0, 1), (True, False)):
            pairs, spare, blocks = {}, {}, {}
            for f in files:
                counts, pairs[f], spare[f] = roster(sources[f], role, clean)
                stats[day, role, clean, f] = counts
                blocks[f] = _backgrounds(lengths[f], sources[f], pairs[f])
            # Each adjacent file serves exactly one predecessor in a panel.
            for f, g in zip(files, files[1:] + files[:1]):
                counts = stats[day, role, clean, f]
                counts["retained"] = min(len(pairs[f]), len(blocks[g]))
                counts["no_background"] = len(pairs[f]) - counts["retained"]
                for (i, j), t in zip(pairs[f], blocks[g]):
                    if sha256(f"{f} {i} {j} 402".encode("ascii")).digest()[-1] & 1:
                        i, j = j, i
                    trials.append([day, role, clean, f, i, j, g, t, spare[f]])
        return trials, sources, stats
