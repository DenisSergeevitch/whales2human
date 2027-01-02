"""Primitive S2648R vectors, adapted from @gulldan #2648 intervals.audit_columns.
Return tag names in place of numeric IDs. Never deserialize R objects.
"""
import gzip
import struct
from hashlib import file_digest

import numpy as np

OSF = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"


def audit_columns(path):
    with open(path, "rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != OSF:
            raise ValueError("Need OSF g698z experiment_clean.RData v1")
    base = 527381899
    with gzip.open(path) as stream:
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)
    assert struct.unpack_from(">II", data) == (0x313, 17)

    def strings(pos, count):
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii", data, pos)
            assert flag & 255 == 9 and -1 <= size < 65536
            pos += 8
            yield data[pos : pos + size] if size >= 0 else b""
            pos += max(size, 0)

    n = 53567

    def vector(start, dtype):
        pos = start - base
        assert struct.unpack_from(">I", data, pos + 4)[0] == n
        return np.frombuffer(data, dtype, count=n, offset=pos + 8)

    names = list(strings(534988661 - base + 8, 17))
    assert names[:5] == [b"ind", b"sfromtot", b"GMTtime", b"duration", b"label"]
    assert names[8] == b"label_orig"
    levels = data.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = list(strings(levels + 8, 44))
    assert tags[:4] == [b"sw05_196a", b"sw05_199a", b"sw05_199b", b"sw05_199c"]
    assert tags[28:30] == [b"sw19_241a", b"sw19_241b"]
    ids = vector(527381907, ">i4")
    t, utc, dur = [vector(start, ">f8") for start in (527596981, 528025525, 528454145)]
    labels = np.array(list(strings(528882689 - base + 8, n)))
    raw = np.array(list(strings(531172005 - base + 8, n)))
    return np.array(tags)[ids-1], t, utc, dur, labels, raw
