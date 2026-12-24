"""Read plain vectors, factors, lists and data frames from an R save file (RDX2/RDX3, binary).

It decodes numbers and text only. Any function, code or environment in the file stops it.
"""
import bz2
import gzip
import lzma
import math
import struct

NA_INT = -2147483648


class Reader:
    def __init__(self, data):
        self.data, self.at, self.refs = data, 0, []

    def int(self):
        v = struct.unpack_from(">i", self.data, self.at)[0]
        self.at += 4
        return v

    def raw(self, n):
        v = self.data[self.at:self.at + n]
        self.at += n
        return v

    def item(self):
        flags = self.int()
        kind, has_attr, has_tag = flags & 255, flags >> 9 & 1, flags >> 10 & 1
        if kind == 254:                                   # NULL
            return None
        if kind == 255:                                   # back reference to a symbol
            return self.refs[(flags >> 8 or self.int()) - 1]
        if kind == 1:                                     # symbol
            name = self.item() or ""
            self.refs.append(name)
            return name
        if kind == 9:                                     # text
            n = self.int()
            return None if n == -1 else self.raw(n).decode("utf8", "replace")
        if kind == 2:                                     # pairlist
            out = []
            while True:
                if has_attr:
                    self.item()
                tag = self.item() if has_tag else None
                out.append((tag, self.item()))
                flags = self.int()
                kind, has_attr, has_tag = flags & 255, flags >> 9 & 1, flags >> 10 & 1
                if kind == 254:
                    return out
                if kind != 2:
                    raise ValueError("unexpected end of list")
        if kind in (10, 13):                              # logical, integer
            n = self.int()
            v = [None if x == NA_INT else x for x in struct.unpack_from(">%di" % n, self.data, self.at)]
            self.at += 4 * n
        elif kind == 14:                                  # double
            n = self.int()
            v = [None if math.isnan(x) else x for x in struct.unpack_from(">%dd" % n, self.data, self.at)]
            self.at += 8 * n
        elif kind in (16, 19):                            # text vector, list
            v = [self.item() for _ in range(self.int())]
        else:
            raise ValueError("type %d refused" % kind)
        return {"v": v, "a": dict(self.item())} if has_attr else v


def load(path):
    data = open(path, "rb").read()
    for unpack in (gzip.decompress, bz2.decompress, lzma.decompress):
        try:
            data = unpack(data)
            break
        except Exception:
            pass
    if data[:7] not in (b"RDX2\nX\n", b"RDX3\nX\n"):
        raise ValueError("not a binary R save file")
    r = Reader(data)
    r.at = 7
    version = r.int()
    r.int(), r.int()
    if version == 3:
        r.raw(r.int())
    return dict(r.item())


def frame(obj):
    out = {}
    for name, col in zip(obj["a"]["names"], obj["v"]):
        if isinstance(col, dict):
            levels = col["a"].get("levels")
            col = [None if x is None else levels[x - 1] for x in col["v"]] if levels else col["v"]
        out[name] = col
    return out
