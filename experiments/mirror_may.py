"""Pinned S04 numerical decoder from our PR 879 and exact #737 clocks."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
from math import isfinite
from pathlib import Path
from struct import pack, unpack_from
from typing import NamedTuple
import json
import sys

BASE = "95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c"


def names(b):
    return tuple(f"{tag}_Coda_{part}"
                 for tag, parts in (("sw140a",(2,3,15,16)),("sw140b",b),("sw143a",range(1,10)))
                 for part in parts)


FILES = names((7,8,11,12,13,14,25,27,28,30,31,33,36,38))
RECORDINGS = names((11,12,13,14,25,27))


def require(ok, why="Unexpected pinned worksheet layout"):
    if not ok:
        raise ValueError(why)


def checked(path, expected):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=3_000_000,
            "Expected a regular study file")
    raw = path.read_bytes()
    require(sha256(raw).hexdigest()==expected, "Study checksum mismatch")
    return raw


def manifest(name,needed,digest):
    """Pin only the requested rows. Reject duplicate or missing paths."""
    path = Path(__file__).with_name(name)
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=3_000_000,
            "Expected a regular study manifest")
    pins = {}
    for line in path.read_bytes().splitlines():
        fields = line.split(maxsplit=1)
        if len(fields)!=2:
            continue
        key = fields[1].rstrip().decode("utf-8")
        if key in needed:
            require(key not in pins,"Duplicate study input")
            pins[key] = fields[0].decode("ascii")
    require(pins.keys()==needed,"Missing study input")
    rows = "".join(f"{pins[k]}  {k}\n" for k in sorted(pins))
    require(sha256(rows.encode("ascii")).hexdigest()==digest,"Study checksum mismatch")
    return pins


def u16(b,p):
    return unpack_from("<H",b,p)[0]


def u32(b,p):
    return unpack_from("<I",b,p)[0]


def workbook(raw):
    """Read only the named Workbook stream via the header FAT and directory."""
    require(len(raw)>=512 and len(raw)%512==0 and raw[:8]==bytes.fromhex("d0cf11e0a1b11ae1"))
    require(unpack_from("<HHH",raw,26)==(3,0xfffe,9))
    require(u32(raw,72)==0 and u32(raw,64)==0 and 1<=u32(raw,44)<=109)
    def sector(n):
        require(n<len(raw)//512-1)
        return raw[512*(n+1):512*(n+2)]
    fat = b"".join(sector(u32(raw,76+4*j)) for j in range(u32(raw,44)))
    def stream(n):
        parts,seen = [],set()
        while n!=0xfffffffe:
            require(n not in seen and 4*n+4<=len(fat))
            seen.add(n)
            parts.append(sector(n))
            n = u32(fat,4*n)
        return b"".join(parts)
    index = stream(u32(raw,48))
    name = "Workbook\0".encode("utf-16-le")
    slots = [p for p in range(0,len(index),128) if index[p+66]==2 and
             u16(index,p+64)==len(name) and index[p:p+len(name)]==name]
    require(len(slots)==1)
    p = slots[0]
    size = u32(index,p+120)
    require(4096<=size<=len(raw))
    content = stream(u32(index,p+116))
    require(size<=len(content)<size+512)
    return content[:size]


def records(book, pos, kind):
    require(pos+8<=len(book) and u16(book,pos)==0x809)
    require(u16(book,pos+4)==0x600 and u16(book,pos+6)==kind)
    while pos+4<=len(book):
        code,length = unpack_from("<HH",book,pos)
        pos+=4
        require(length<=8224 and pos+length<=len(book))
        if code==0x0a:
            require(length==0)
            return
        if code in (0x06,0x206,0x406,0x4bc,0x221,0x2f):
            raise ValueError("Formula or encrypted records are unsupported")
        yield code,book[pos:pos+length]
        pos+=length
    raise ValueError("Missing BIFF end marker")


def rk(value):
    """BIFF RK stores a signed 30-bit integer or the high bits of a double."""
    if value & 2:
        number = unpack_from("<i",pack("<I",value))[0] >> 2
    else:
        number = unpack_from("<d",pack("<II",0,value & ~3))[0]
    return number/100 if value & 1 else float(number)


def cells(book):
    # Validate exactly the five expected, unformatted BIFF8 header strings.
    labels = (b" Coda size ",b" Intensity [V] ",b"IPI [ms]",b" ToA [sec] ",b"Focal")
    sst = pack("<II",5,5)+b"".join(pack("<HB",len(z),0)+z for z in labels)
    heads,offsets = [],[]
    for code,body in records(book,0,5):
        if code==0xfc:
            require(body==sst)
            heads.append(body)
        if code==0x85:
            require(len(body)>=8 and u16(body,4)==0)
            offsets.append(u32(body,0))
    require(len(heads)==len(offsets)==1)
    grid = defaultdict(dict)
    header = {}
    shape = None
    def put(r,c,x):
        require(0<r<65536 and c<256 and c not in grid[r] and isfinite(x))
        grid[r][c] = x
    for code,body in records(book,offsets[0],0x10):
        if code==0x200:
            require(shape is None and len(body)==14 and u32(body,0)==u16(body,8)==0)
            shape = (u32(body,4),u16(body,10))
        elif code==0xfd:
            require(len(body)==10 and u16(body,0)==0 and u16(body,2) not in header)
            header[u16(body,2)] = u32(body,6)
        elif code in (0x203,0x27e):
            require(len(body)==(14 if code==0x203 else 10))
            x = unpack_from("<d",body,6)[0] if code==0x203 else rk(u32(body,6))
            put(u16(body,0),u16(body,2),x)
        elif code==0xbd:
            first,last = u16(body,2),u16(body,len(body)-2)
            require(first<=last and len(body)==6+6*(last-first+1))
            for col in range(first,last+1):
                put(u16(body,0),col,rk(u32(body,6+6*(col-first))))
        elif code not in {0x809,0x20b,0x0d,0x0c,0x0f,0x11,0x10,0x5f,0x2a,0x2b,0x82,
                          0x80,0x225,0x81,0x14,0x15,0x83,0x84,0x26,0x27,0x28,0x29,
                          0xa1,0x89c,0x55,0x7d,0x208,0xd7,0x23e,0x88b,0x1d,0xef,0x867}:
            raise ValueError("Unexpected BIFF sheet record")
    require(header=={0:0,1:4,2:1,3:2,4:3})
    require(shape and grid and max(grid)<shape[0] and max(map(max,grid.values()))<shape[1])
    return grid


class Row(NamedTuple):
    sheet: str
    line: int
    role: float | None
    marks: tuple

    @property
    def tag(self):
        return self.sheet[:6]

    @property
    def day(self):
        return self.tag[:5]

    @property
    def start(self):
        return self.marks[0]

    @property
    def end(self):
        return self.marks[-1]


class Wait(NamedTuple):
    sheet: str
    line: int
    origin: F
    length: F
    event: bool
    reach: F


ADDED = ("sw140b_Coda_19","sw140b_Coda_21","sw140b_Coda_26")
EXTRA = "04b0c4924e46ab572dab94181f2f45d88c44ab4e4f0e456bf7c27cc581479c18"


def read(root,extra=None):
    pins = manifest("inputs.sha256",{"S04/"+x+".xls" for x in FILES},BASE)
    assert not (root/"S04").is_symlink()
    groups = defaultdict(list)
    if extra:
        more = manifest("sensor-shape.sha256",{x+".xls" for x in ADDED},EXTRA)
        assert not (extra/"S04").is_symlink()
    for name in FILES+(ADDED if extra else ()):
        path = "S04/"+name+".xls"
        raw = checked(extra/path,more[name+".xls"]) if name in ADDED else checked(root/path,pins[path])
        grid = cells(workbook(raw))
        for line,v in sorted(grid.items()):
            marks = tuple(F.from_float(v[k]) for k in sorted(v) if k>=4)
            assert v[0]==len(marks)>=2 and v.get(1) in (None,0,1)
            assert all(x<y for x,y in pairwise(marks))
            r = Row(name,line+1,v.get(1),marks)
            groups[r.day,len(marks)].append(r)
    by = defaultdict(list)
    disputed = set()
    for block in groups.values():
        for i,r in enumerate(block):
            by[r.sheet].append(r)
            for q in block[:i]:
                if r.tag==q.tag or 1 not in (q.role,r.role):
                    continue
                if all(abs((b-a)-(y-x))<=F(1,500)
                       for (a,b),(x,y) in zip(pairwise(r.marks),pairwise(q.marks))):
                    disputed.update((q,r))
    if extra:
        assert len(disputed)==41
        assert sum(map(len,by.values()))==847
    else:
        assert {(r.sheet,r.line) for r in disputed}=={("sw140a_Coda_16",21),("sw140b_Coda_27",58)}
        assert sum(map(len,by.values()))==758
    sheets = {s:sorted(v,key=lambda r:(r.start,r.line)) for s,v in by.items()
              if s not in ADDED and all(r.role in (0,1) for r in v)}
    assert set(sheets)==set(RECORDINGS)
    assert Counter(r.role for v in sheets.values() for r in v)=={0:241,1:274}
    return sheets,disputed


def prepare(root,extra=None):
    sheets,disputed = read(root,extra)
    groups = defaultdict(list)
    flow = Counter()
    streams = {}
    for key,rows in sheets.items():
        parts = []
        for r in rows:
            if not parts or r.start>parts[-1][0]+30:
                parts.append([r.end,[]])
            parts[-1][1].append(r)
            parts[-1][0] = max(r.end,parts[-1][0])
        reach = {r:limit for limit,block in parts for r in block}
        streams[key] = tuple([r.start for r in rows if r.role==b] for b in (0,1))
        own = [r for r in rows if r.role==1]
        flags = [r for r in rows if r in disputed]
        for j,r in enumerate(own):
            e = r.end
            later = own[j+1] if j+1<len(own) else None
            if any(q.start<=e and q.end>=e-60 for q in flags):
                flow["dispute"]+=1
                continue
            if later and later.start<=e:
                flow["overlap"]+=1
                continue
            wall = min([reach[r],e+60]+[q.start for q in flags if q.start>e])
            event = bool(later and later.start<=wall and later not in disputed)
            end = later.start if event else wall
            if end==e:
                flow["zero"]+=1
                continue
            assert end>e
            groups[r.tag].append(Wait(key,r.line,e,end-e,event,reach[r]))
    if extra:
        assert sum(map(len,groups.values()))==244
        assert sum(r.event for v in groups.values() for r in v)==234
    else:
        assert flow==dict(dispute=1,overlap=1,zero=14)
    return streams,dict(groups)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA")
    streams,groups = prepare(Path(sys.argv[1]))
    print(json.dumps({tag:[len(v),sum(x.event for x in v)] for tag,v in groups.items()}))
