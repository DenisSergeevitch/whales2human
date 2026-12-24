"""Small inert XDR reader for this explicit RDX3 workspace; no R evaluation."""
import gzip, struct, hashlib
import numpy as np
from dataclasses import dataclass, field

@dataclass
class R:
    kind: int
    val: object
    attr: dict = field(default_factory=dict)

class XDR:
    def __init__(self, path):
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
        data = gzip.decompress(raw)
        assert data[:7] == b"RDX3\nX\n"
        self.data, self.i, self.refs = data, 7, []
        assert self.int() == 3
        self.writer_version = self.int()
        self.reader_version = self.int()
        self.encoding = self.take(self.int()).decode()
    def take(self, n):
        assert 0 <= n <= len(self.data)-self.i
        b = self.data[self.i:self.i+n]
        self.i += n
        return b
    def int(self):
        return struct.unpack(">i", self.take(4))[0]
    def parse(self):
        flags = self.int()
        kind = flags & 255
        attr = bool(flags & 512)
        tag = bool(flags & 1024)
        if kind == 254:
            return R(kind, None)
        if kind == 255:
            index = flags >> 8 or self.int()
            return self.refs[index-1]
        if kind == 1:
            val = R(kind, self.parse().val)
            self.refs.append(val)
            return val
        if kind == 2:
            attributes = self.parse() if attr else None
            name = self.parse().val if tag else None
            car = self.parse()
            cdr = self.parse()
            return R(kind, (name, car, cdr), {} if attributes is None else self.pairs(attributes))
        if kind == 9:
            n = self.int()
            return R(kind, None if n == -1 else self.take(n).decode(self.encoding))
        if kind in (10, 13, 14):
            n = self.int()
            assert 0 <= n < 10000000
            dt = '>f8' if kind == 14 else '>i4'
            val = np.frombuffer(self.take(n * (8 if kind == 14 else 4)), dtype=dt)
        elif kind in (16, 19):
            n = self.int()
            assert 0 <= n < 10000000
            val = [self.parse() for j in range(n)]
        else:
            raise ValueError(f"Unknown kind {kind} flags {flags:#x} offset {self.i-4}")
        return R(kind, val, self.pairs(self.parse()) if attr else {})
    @staticmethod
    def pairs(o):
        result = {}
        while o.kind == 2:
            name, car, o = o.val
            assert name not in result
            result[name] = car
        assert o.kind == 254
        return result

def read_table(path):
    x = XDR(path)
    root = x.pairs(x.parse())
    assert x.i == len(x.data)
    assert set(root) == {"mtab", "fitBool_baseline", "fitBool_exposures"}
    df = root["mtab"]
    assert [r.val for r in df.attr["class"].val] == ["data.frame"]
    columns = {n.val: v for n, v in zip(df.attr["names"].val, df.val)}
    assert [a.val for a in columns["datetime"].attr["tzone"].val] == ["GMT"]
    levels = [a.val for a in columns["ind"].attr["levels"].val]
    tag = np.array([levels[v-1] for v in columns["ind"].val])
    frame = {"tag":tag, "row":df.attr["row.names"].val.astype(int),
             "baseline":root["fitBool_baseline"].val.astype(int)}
    for k in ("datetime","depth_first","BUZZ_pres","fluken","DW_2h","UPAS_2h","TS"):
        frame[k] = columns[k].val.astype(float)
    assert len(set(frame["row"])) == len(frame["row"]) == 17710
    assert all(len(v) == 17710 for v in frame.values())
    return frame
