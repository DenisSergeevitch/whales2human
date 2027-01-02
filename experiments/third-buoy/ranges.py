"""Read only the pinned WhaleSonic slices. This handles their specific HDF5 layout only."""
from http.client import IncompleteRead
import re
import struct
import time
import urllib.request
import zlib

import numpy as np

ROOT = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/"
RATE = 100_000


def request(url, start, length):
    headers = {"Accept-Encoding": "identity", "User-Agent": "whales2human-acoustic-replay/1"}
    if start is not None:
        end = start + length - 1
        headers["Range"] = f"bytes={start}-{end}"
    req = urllib.request.Request(url, headers=headers)
    for k in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                if start is None and r.status == 200:
                    return r.read(length)
                if start is not None and r.status == 206 and r.headers.get("Content-Range", "").startswith(
                        f"bytes {start}-{end}/"):
                    data = r.read(length + 1)
                    if len(data) == length:
                        return data
                raise OSError("Unexpected byte range")
        except (OSError, IncompleteRead):
            if k == 4:
                raise
            time.sleep(2**k)


def pointer(buf, name):
    # Single compact hard link with creation order.
    pattern = rb"\x01\x04.{8}" + bytes([len(name)]) + name.encode()
    match, = re.finditer(pattern, buf, re.S)
    return struct.unpack_from("<Q", buf, match.end())[0]


def decode(chunk):
    data = chunk[:-4]
    # Fletcher32 of compressed bytes, then deflate and byte unshuffle.
    w = np.frombuffer(data + b"\0"*(len(data) % 2), "<u2").astype("u8")
    # HDF5 one's-complement sums encode positive multiples of 65535 as 0xffff.
    check = tuple((int(a)-1) % 65535 + 1 for a in (w.sum(), w.cumsum().sum()))
    if check != struct.unpack(">HH", chunk[-4:]):
        raise ValueError("Fletcher32 mismatch")
    obj = zlib.decompressobj()
    raw = obj.decompress(data, RATE*4 + 1)
    if len(raw) != RATE*4 or not obj.eof or obj.unused_data:
        raise ValueError("Unexpected compressed chunk")
    return np.frombuffer(raw, "u1").reshape(4, RATE).T.copy().view("<f4").ravel()


class Recording:
    def __init__(self, cache, name):
        self.home = cache / name
        self.home.mkdir(exist_ok=True)
        self.url = ROOT + "Recordings/" + name
        self.buffers = {}
        self.head = self.get(0, 32768, "head")
        self.recorders = pointer(self.head[:800], "recorders")

    def get(self, start, length, name):
        path = self.home / name
        if path.exists():
            data = path.read_bytes()
            if len(data) != length:
                raise ValueError(path)
            return data
        data = request(self.url, start, length)
        tmp = path.with_suffix(".partial")
        tmp.write_bytes(data)
        tmp.replace(path)
        return data

    def meta(self, pos, size):
        for i, buf in self.buffers.items():
            if i <= pos and pos+size <= i+len(buf):
                return buf[pos-i:pos-i+size]
        buf = self.get(pos, size, f"{pos}_{size}.idx")
        self.buffers[pos] = buf
        return buf

    def channels(self, device):
        addr = pointer(self.head[self.recorders:self.recorders+340], "Rec-" + device)
        group = self.meta(addr, 24576)
        h = self.meta(pointer(group[:500], "channels"), 768)
        assert h[:5] == b"OHDR\x02"
        flags = h[5]
        j = 6 + 16*bool(flags & 32) + 4*bool(flags & 16)
        width = 1 << (flags & 3)
        size = int.from_bytes(h[j:j+width], "little")
        blocks = [h[j+width:j+width+size]]
        for block in blocks:
            for match in re.finditer(rb"\x10\x10\0\0\0\0(.{16})", block, re.S):
                addr, size = struct.unpack("<QQ", match[1])
                assert 8 < size < 4096 and len(blocks) < 9
                ext = self.meta(addr, 4096)[:size]
                assert ext[:4] == b"OCHK"
                blocks.append(ext[4:-4])
        for ch in ("Top", "A", "B", "C"):
            dataset = self.meta(pointer(b"".join(blocks), "Tetra-"+ch), 4096)[:268]
            assert all(f in dataset for f in (b"fletcher32", b"deflate", b"shuffle"))
            at = dataset.index(b"\x08\x13\0\0\0\0\x03\x02\x02") + 9
            root, n, item = struct.unpack_from("<QII", dataset, at)
            assert (n, item) == (RATE, 4)
            yield root

    def chunks(self, root, first, end):
        tree = self.meta(root, 2096)
        tag, kind, level, n = struct.unpack_from("<4sBBH", tree)
        assert (tag, kind) == (b"TREE", 1) and 0 < n <= 64
        entries = [struct.unpack_from("<IIQQQ", tree, 24+32*j) for j in range(n)]
        for j, (size, mask, pos, zero, child) in enumerate(entries):
            lo = pos // RATE
            hi = entries[j+1][2] // RATE if j+1 < n else end
            if lo >= end or hi <= first:
                continue
            if level:
                yield from self.chunks(child, max(lo, first), min(hi, end))
            elif first <= lo < end:
                assert mask == zero == 0 and lo*RATE == pos
                yield child, size, lo

    def read(self, root, start, seconds=240):
        chunks = sorted(self.chunks(root, start, start + seconds))
        assert sorted(t for _, _, t in chunks) == list(range(start, start+seconds))
        out = np.empty((seconds, RATE), "<f4")
        # Group close spans into bounded requests.
        i = 0
        while i < seconds:
            left = right = chunks[i][0]
            j = i
            while j < seconds:
                pos, size, _ = chunks[j]
                if pos-right > 16384 or pos+size-left > 12*1024**2:
                    break
                right = pos + size
                j += 1
            assert j > i
            buf = self.get(left, right-left, f"{left}_{right-left}.data")
            for pos, size, t in chunks[i:j]:
                out[t-start] = decode(buf[pos-left:pos-left+size])
            i = j
        return out.ravel()
