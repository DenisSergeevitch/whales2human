"""Minimal standard-library reader for the first sheet of an Excel 97-2003 (.xls, BIFF8) file.

Written for the T-1132 recount of T-516 so that the S04 worksheets can be read without xlrd.
It reads the OLE2 compound file, finds the Workbook stream, takes the first BOUNDSHEET and
returns its cells as {(row, col): value}. Numbers are Python floats (RK values decoded as in
the BIFF8 specification: integer or truncated double, optionally divided by 100). Strings come
from the shared string table (LABELSST) or LABEL records. Formula cells give their cached
number; other formula results are returned as None. Blank cells are omitted.

Usage as a check:  python3 -I experiments/s04_biff.py FILE.xls   (prints the first rows)
"""
import struct
import sys

_SIG = bytes.fromhex("D0CF11E0A1B11AE1")
_ENDOFCHAIN = 0xFFFFFFFE
_FREESECT = 0xFFFFFFFF


def _ole_stream(data, wanted=("Workbook", "Book")):
    if data[:8] != _SIG:
        raise ValueError("not an OLE2 compound file")
    sec_size = 1 << struct.unpack_from("<H", data, 0x1E)[0]
    mini_size = 1 << struct.unpack_from("<H", data, 0x20)[0]
    n_fat = struct.unpack_from("<I", data, 0x2C)[0]
    dir_start = struct.unpack_from("<I", data, 0x30)[0]
    mini_cutoff = struct.unpack_from("<I", data, 0x38)[0]
    minifat_start = struct.unpack_from("<I", data, 0x3C)[0]
    difat_start = struct.unpack_from("<I", data, 0x44)[0]
    n_difat = struct.unpack_from("<I", data, 0x48)[0]

    def sector(i):
        off = (i + 1) * sec_size
        return data[off:off + sec_size]

    difat = list(struct.unpack_from("<109I", data, 0x4C))
    nxt = difat_start
    for _ in range(n_difat):
        if nxt in (_ENDOFCHAIN, _FREESECT):
            break
        s = sector(nxt)
        k = sec_size // 4 - 1
        difat.extend(struct.unpack_from("<%dI" % k, s, 0))
        nxt = struct.unpack_from("<I", s, k * 4)[0]
    fat_secs = [x for x in difat if x not in (_FREESECT, _ENDOFCHAIN)][:n_fat]
    fat = []
    for fs in fat_secs:
        fat.extend(struct.unpack("<%dI" % (sec_size // 4), sector(fs)))

    def chain(start):
        out, seen, i = [], set(), start
        while i not in (_ENDOFCHAIN, _FREESECT):
            if i in seen or i >= len(fat):
                raise ValueError("bad sector chain")
            seen.add(i)
            out.append(sector(i))
            i = fat[i]
        return b"".join(out)

    dirs = chain(dir_start)
    entries = []
    for off in range(0, len(dirs), 128):
        e = dirs[off:off + 128]
        if len(e) < 128:
            break
        nlen = struct.unpack_from("<H", e, 64)[0]
        name = e[:max(nlen - 2, 0)].decode("utf-16-le", "replace")
        etype = e[66]
        start = struct.unpack_from("<I", e, 116)[0]
        size = struct.unpack_from("<I", e, 120)[0]
        entries.append((name, etype, start, size))
    root = entries[0]
    for name, etype, start, size in entries:
        if etype == 2 and name in wanted:
            if size < mini_cutoff:
                ministream = chain(root[2])
                minifat = struct.unpack("<%dI" % (len(chain(minifat_start)) // 4), chain(minifat_start))
                out, i = [], start
                while i not in (_ENDOFCHAIN, _FREESECT):
                    out.append(ministream[i * mini_size:(i + 1) * mini_size])
                    i = minifat[i]
                return b"".join(out)[:size]
            return chain(start)[:size]
    raise ValueError("no Workbook stream")


def _records(wb, pos=0):
    n = len(wb)
    while pos + 4 <= n:
        rid, ln = struct.unpack_from("<HH", wb, pos)
        yield pos, rid, wb[pos + 4:pos + 4 + ln]
        pos += 4 + ln


def _rk(v):
    if v & 2:
        x = v >> 2
        if x & 0x20000000:
            x -= 0x40000000
        val = float(x)
    else:
        val = struct.unpack("<d", struct.pack("<Q", (v & 0xFFFFFFFC) << 32))[0]
    if v & 1:
        val /= 100.0
    return val


class _Pieces:
    """SST payload split over CONTINUE records; strings may cross record boundaries."""

    def __init__(self, parts):
        self.parts, self.i, self.p = parts, 0, 0

    def take(self, k):
        out = b""
        while k > 0:
            cur = self.parts[self.i]
            if self.p >= len(cur):
                self.i += 1
                self.p = 0
                continue
            chunk = cur[self.p:self.p + k]
            out += chunk
            self.p += len(chunk)
            k -= len(chunk)
        return out

    def chars(self, nchars, high):
        out = []
        while nchars > 0:
            cur = self.parts[self.i]
            if self.p >= len(cur):
                self.i += 1
                self.p = 0
                high = self.parts[self.i][0] & 1  # each CONTINUE restarts with a flag byte
                self.p = 1
                continue
            width = 2 if high else 1
            avail = (len(cur) - self.p) // width
            take = min(avail, nchars)
            raw = cur[self.p:self.p + take * width]
            out.append(raw.decode("utf-16-le") if high else raw.decode("latin-1"))
            self.p += take * width
            nchars -= take
        return "".join(out)


def _parse_sst(parts):
    pc = _Pieces(parts)
    _, nuniq = struct.unpack("<II", pc.take(8))
    strings = []
    for _ in range(nuniq):
        nchars = struct.unpack("<H", pc.take(2))[0]
        flags = pc.take(1)[0]
        nrun = struct.unpack("<H", pc.take(2))[0] if flags & 8 else 0
        next_ext = struct.unpack("<I", pc.take(4))[0] if flags & 4 else 0
        strings.append(pc.chars(nchars, flags & 1))
        if nrun:
            pc.take(4 * nrun)
        if next_ext:
            pc.take(next_ext)
    return strings


def read_first_sheet(path):
    with open(path, "rb") as fh:
        wb = _ole_stream(fh.read())
    sheets, sst_parts, in_sst = [], None, False
    for pos, rid, body in _records(wb):
        if rid == 0x0085:  # BOUNDSHEET
            sheets.append(struct.unpack_from("<I", body, 0)[0])
        if rid == 0x00FC:
            sst_parts, in_sst = [body], True
            continue
        if rid == 0x003C and in_sst:
            sst_parts.append(body)
            continue
        in_sst = False
        if rid == 0x000A:  # EOF of the globals substream
            break
    sst = _parse_sst(sst_parts) if sst_parts else []
    if not sheets:
        raise ValueError("no sheet")
    cells = {}
    first = True
    for pos, rid, body in _records(wb, sheets[0]):
        if rid == 0x0809 and not first:
            break
        first = False
        if rid == 0x000A:
            break
        if rid == 0x0203:  # NUMBER
            r, c = struct.unpack_from("<HH", body, 0)
            cells[(r, c)] = struct.unpack_from("<d", body, 6)[0]
        elif rid == 0x027E:  # RK
            r, c = struct.unpack_from("<HH", body, 0)
            cells[(r, c)] = _rk(struct.unpack_from("<I", body, 6)[0])
        elif rid == 0x00BD:  # MULRK
            r, c0 = struct.unpack_from("<HH", body, 0)
            k = (len(body) - 6) // 6
            for j in range(k):
                cells[(r, c0 + j)] = _rk(struct.unpack_from("<I", body, 4 + 6 * j + 2)[0])
        elif rid == 0x00FD:  # LABELSST
            r, c = struct.unpack_from("<HH", body, 0)
            cells[(r, c)] = sst[struct.unpack_from("<I", body, 6)[0]]
        elif rid == 0x0204:  # LABEL
            r, c = struct.unpack_from("<HH", body, 0)
            n = struct.unpack_from("<H", body, 6)[0]
            hi = body[8] & 1
            raw = body[9:9 + n * (2 if hi else 1)]
            cells[(r, c)] = raw.decode("utf-16-le" if hi else "latin-1")
        elif rid == 0x0006:  # FORMULA (cached result)
            r, c = struct.unpack_from("<HH", body, 0)
            res = body[6:14]
            cells[(r, c)] = None if res[6:8] == b"\xff\xff" else struct.unpack("<d", res)[0]
        elif rid == 0x0205:  # BOOLERR
            r, c = struct.unpack_from("<HH", body, 0)
            cells[(r, c)] = None if body[7] else float(body[6])
    return cells


if __name__ == "__main__":
    cells = read_first_sheet(sys.argv[1])
    nrow = max(r for r, _ in cells) + 1 if cells else 0
    ncol = max(c for _, c in cells) + 1 if cells else 0
    print("rows", nrow, "cols", ncol)
    for r in range(min(nrow, int(sys.argv[2]) if len(sys.argv) > 2 else 4)):
        print(r, [cells.get((r, c)) for c in range(min(ncol, 12))])
