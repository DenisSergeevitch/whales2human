"""Read the pinned S19A table and numeric May annotations. CPython 3.13 stdlib.

The local BIFF8 reader checks file integrity and reads numbers only.
Use FLAC STREAMINFO for file duration. No audio decoding.
"""
from collections import defaultdict
from csv import DictReader
from hashlib import sha256, file_digest
from io import StringIO
from math import isfinite
from pathlib import Path
from struct import pack, unpack_from
import json
import sys

S = 10**6
DEV = "106a 114b 119a 061b 078a 085a 090b".split()
LATER = "091a 097a 100a 103a 115b 133a 134a".split()
ALT = ["091b","097a","100b",*LATER[3:]]
CUTOFF = dict(zip(DEV,[(v-30)*S for v in (30655,23390,33470,26830,35600,34260,32485)]))
BASE = "95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c"
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
AUDIO = "e3eff854f5fff4db047b217773026cb4b86886f9bf739eb22f6790721c73ddcd"
FILES = tuple(f"{tag}_Coda_{part}"
              for tag, parts in (("sw140a",(2,3,15,16)),
                                 ("sw140b",(7,8,11,12,13,14,25,27,28,30,31,33,36,38)),
                                 ("sw143a",range(1,10)))
              for part in parts)
OMIT = {"sw140b_Coda_27","sw143a_Coda_8"}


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


def duration(path,digest):
    require(path.is_file() and not path.is_symlink() and 42<=path.stat().st_size<=15_000_000)
    with path.open("rb") as stream:
        require(file_digest(stream,"sha256").hexdigest()==digest)
        stream.seek(0)
        head = stream.read(42)
    require(head[:4]==b"fLaC" and head[4]&127==0 and head[5:8]==bytes((0,0,34)))
    field = int.from_bytes(head[18:26],"big")
    sr,frames = field>>44,field%2**36
    require(sr>0 and frames>0)
    return frames*S//sr


def us(x):
    return round(float(x)*S)


def may(root):
    pins = manifest("inputs.sha256",{"S04/"+x+".xls" for x in FILES},BASE)
    timelines,stops = {},{}
    for file,h in sorted(pins.items()):
        path = root/file
        grid = cells(workbook(checked(path,h)))
        if not all(v.get(1) in (0,1) for v in grid.values()):
            continue
        name = path.stem
        rows = []
        for j,v in sorted(grid.items()):
            marks = tuple(us(v[k]) for k in sorted(v) if k>=4)
            require(marks and marks[0]>=0 and marks==tuple(sorted(marks)))
            rows.append((j+1,name,int(v[1]),marks))
        timelines[name] = rows
    audio = manifest("may-audio.sha256",{"S04/"+x+".flac" for x in timelines},AUDIO)
    for name in timelines:
        flac = "S04/"+name+".flac"
        stops[name] = duration(root/flac,audio[flac])
    chosen = [r for f,rows in timelines.items() if f not in OMIT for r in rows]
    require(len(timelines)==19 and len(chosen)==399 and sum(r[2] for r in chosen)==228)
    return timelines,stops


def earlier(root):
    raw = checked(root/"S19A"/"retagged.csv",S19)
    groups = defaultdict(list)
    tags = set(DEV+LATER+ALT)
    for j,r in enumerate(DictReader(StringIO(raw.decode("utf-8-sig"),newline="")),2):
        tag = r["Tag"][2:]
        if tag not in tags:
            continue
        require(r["Focal"] in ("0.0","1.0"))
        clicks = [us(r["TsTo"])]
        for k in range(1,min(40,int(float(r["nClicks"])))):
            v = r["ICI"+str(k)]
            if not v or float(v)<=0:
                break
            clicks.append(clicks[-1]+us(v))
        groups[tag].append((j,r["REC"],int(r["Focal"]=="1.0"),tuple(clicks)))
    require(set(groups)==tags)
    return dict(groups)


def read(data):
    root = Path(data)
    files,stops = may(root)
    return earlier(root)|files,CUTOFF|stops


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA")
    streams,ends = read(sys.argv[1])
    for key,rows in sorted(streams.items()):
        print(json.dumps(dict(key=key,n=len(rows),own=sum(v[2] for v in rows),
                              marks=sum(len(v[3]) for v in rows),stop=ends.get(key))))
