"""Read only pinned numeric annotations for the timing and rhythm census."""
from collections import Counter, defaultdict
from csv import DictReader
from datetime import date
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import accumulate, pairwise, takewhile
from math import isfinite
from pathlib import Path
from struct import pack, unpack_from
from typing import NamedTuple

PS = 10**12
TOL = 2*PS//1000
BASE = "95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c"
EXTRA = "04b0c4924e46ab572dab94181f2f45d88c44ab4e4f0e456bf7c27cc581479c18"
EARLIER = "a5a117b2a27bdaa2b7b4ff8140490202c751a0d5e7231450a7fca9cbb5e561c7"
S19_INPUT = "retagged/dswp-2014-2016-retagged-maor-2025.csv"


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


class Call(NamedTuple):
    tag: str
    day: str
    rec: str
    line: int
    role: int | None
    clicks: tuple[int,...]
    complete: bool
    flag: bool

    @property
    def s(self):
        return self.clicks[0]

    @property
    def e(self):
        return self.clicks[-1]


def link(records,tolerance):
    """Match nominal gaps before filtering any views or incomplete tails."""
    buckets = defaultdict(list)
    for call,n,gaps in records:
        # S19A stores at most 40 gaps. One auxiliary S04 row stores 41.
        require(n>=2 and len(gaps) in (min(n-1,40),n-1),"Unexpected gap count")
        buckets[call.day,n].append((gaps,call))
    flagged = set()
    for block in buckets.values():
        block.sort(key=lambda t:t[0])
        left = 0
        for j,(g,a) in enumerate(block):
            while g[0]-block[left][0][0]>tolerance:
                left+=1
            for h,b in block[left:j]:
                if a.tag!=b.tag and 1 in (a.role,b.role) and all(
                        abs(x-y)<=tolerance for x,y in zip(g,h,strict=True)):
                    flagged.update((a.line,b.line))
    require(len({a.line for a,_,_ in records})==len(records),"Duplicate row id")
    return [a._replace(flag=a.line in flagged) for a,_,_ in records]


def picoseconds(value):
    return round(F(repr(value))*PS)


def sheet_rows(tag,rec,grid,first):
    day = {"sw140a":"2018-05-20","sw140b":"2018-05-20","sw143a":"2018-05-23"}[tag]
    line = first
    for _,v in sorted(grid.items()):
        ts = tuple(picoseconds(v[j]) for j in sorted(v) if j>=4)
        if len(ts)<2:
            continue
        role = v.get(1)
        require(role in (0,1,None),"Unexpected focal value")
        role = None if role is None else int(role)
        gaps = tuple(b-a for a,b in pairwise(ts))
        prefix = tuple(accumulate(takewhile(lambda g:g>0,gaps),initial=ts[0]))
        complete = len(prefix)==len(ts)<=40
        row = Call(tag,day,rec,line,role,prefix,complete,False)
        yield row,len(ts),gaps
        line+=1


ADDED = ("sw140b_Coda_19","sw140b_Coda_21","sw140b_Coda_26")



@lru_cache(maxsize=2)
def may(data,extra):
    pins = manifest("inputs.sha256",{"S04/"+x+".xls" for x in FILES},BASE)
    more = manifest("sensor-shape.sha256",{x+".xls" for x in ADDED},EXTRA)
    stems = sorted(FILES+ADDED,key=lambda s:(s[:6],int(s[12:])))
    rows = []
    for stem in stems:
        name = stem+".xls"
        path = "S04/"+name
        raw = checked(extra/path,more[name]) if stem in ADDED else checked(data/path,pins[path])
        grid = cells(workbook(raw))
        rows.extend(sheet_rows(stem[:6],stem,grid,len(rows)+1))
    result = link(rows,TOL)
    require(len(result)==847 and sum(a.flag for a in result)==41,"Check May worksheet joins")
    selected = [a for a in result if a.rec in RECORDINGS]
    require(len(selected)==515 and sum(a.role==1 for a in selected)==274 and
            sum(a.role==0 for a in selected)==241 and sum(a.flag for a in selected)==21,
            "Check May sample totals")
    return tuple(selected)


def table(path,pin):
    stream = StringIO(checked(path,pin).decode("utf-8-sig"),newline="")
    reader = DictReader(stream,strict=True)
    for i,r in enumerate(reader,2):
        require(reader.line_num==i and None not in r and None not in r.values(),"Unexpected CSV layout")
        yield i,r


@lru_cache(maxsize=1)
def earlier(data):
    pins = manifest("inputs.sha256",{"S01/DominicaCodas.csv",S19_INPUT},EARLIER)
    calendar = {}
    for _,r in table(data/"S01/DominicaCodas.csv",pins["S01/DominicaCodas.csv"]):
        day,month,year = map(int,r["Date"].replace("-","/").split("/"))
        when = date(year,month,day).isoformat()
        require(calendar.setdefault(r["codaNUM2018"],when)==when,"Ambiguous S01 date")
    votes = defaultdict(set)
    rows = []
    for i,r in table(data/"S19A/retagged.csv",pins[S19_INPUT]):
        tag = r["Tag"]
        if r["codaNUM2018"] in calendar:
            votes[tag].add(calendar[r["codaNUM2018"]])
        n = int(r["nClicks"])
        raw = tuple(F(r[f"ICI{k}"] or 0) for k in range(1,min(n,41)))
        # Retain exact printed gaps for the cross-recorder comparison.
        times = accumulate(takewhile(lambda x:x>0,raw),initial=F(r["TsTo"]))
        marks = tuple(round(v*PS) for v in times)
        complete = len(marks)==n<=40
        role = {"0.0":0,"1.0":1,"":None}[r["Focal"]]
        rows.append((Call(tag,"",r["REC"],i,role,marks,complete,False),n,raw))
    require(len(rows)==3933 and len(votes)==23 and all(len(v)==1 for v in votes.values()),
            "Unexpected S19A date coverage")
    dated = [(a._replace(day=next(iter(votes[a.tag]))),n,g) for a,n,g in rows]
    linked = link(dated,F(1,500))
    require(sum(c.flag for c in linked)==457,"Check S19A duplicate guard")
    ordered = sorted(linked,key=lambda a:(a.day,a.tag,a.s,a.line))
    chunk = [a for a in ordered if a.tag=="sw061b" and a.rec=="sw061b00"]
    require(len(chunk)==838 and [chunk[k].s-chunk[k-1].s for k in (74,798)]==
            [629011800000000,2734990700000000],"Unexpected sw061b sections")
    changes = {a.line:"sw061b00"+str(2+(j>=74)+(j>=798)) for j,a in enumerate(chunk)}
    return tuple(a._replace(rec=changes.get(a.line,a.rec)) for a in ordered)
