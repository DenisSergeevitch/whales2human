"""Optional input for the earlier turn and start forecast. Pinned files only."""
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import accumulate, combinations
from math import atan2, cos, floor, hypot, isfinite, log, sin
from pathlib import Path
from statistics import median
import struct
import sys
from typing import NamedTuple
import zlib

DEV = tuple("106a 114b 119b 061b 078a 085a 090b".split())
LATER = tuple("097a 100b 103a 115b 134a".split())
RELEASE = dict(zip(DEV,(30655,23390,31620,26830,35600,34260,32485),strict=True))
FEATURES = ("x","ipi_median","log_ici1","log_ici2","incoming_n","incoming_age",
            "incoming_missing","wearer_n","wearer_age","wearer_missing",
            "depth","pitch","prior","previous")
TOL = F(1,500)
DELAY = F(1,10)
EDGE = F(9,100)
PINS = {
    "S19A/retagged.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S06/sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "S06/sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "S06/sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "S06/sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "S06/sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "S06/sw15_085aprh10.mat": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "S06/sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "S06/sw15_097aprh10.mat": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "S06/sw15_100bprh10.mat": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
    "S06/sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "S06/sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "S06/sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
}


def checked(root,name):
    path = root/name
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing or linked input: "+name)
    blob = path.read_bytes()
    if sha256(blob).hexdigest()!=PINS[name]:
        raise ValueError("Unexpected checksum: "+name)
    return blob


def vector(record):
    # Dense little-endian v5 scalar or vector in these pinned PRH files only.
    if len(record)<56 or struct.unpack_from("<I",record)[0]!=14:
        raise ValueError("Unexpected array layout")
    rows,cols = struct.unpack_from("<II",record,32)
    short = struct.unpack_from("<H",record,42)[0]
    if short:
        name,pos = record[44:44+short],48
    else:
        size = struct.unpack_from("<I",record,44)[0]
        name,pos = record[48:48+size],48+8*((size+7)//8)
    if name not in (b"fs",b"head",b"pitch",b"p"):
        return None
    kind,size = struct.unpack_from("<HH",record,pos)
    if size:
        buf = record[pos+4:pos+4+size]
    else:
        size = struct.unpack_from("<I",record,pos+4)[0]
        buf = record[pos+8:pos+8+size]
    code = {1:"b",2:"B",3:"h",4:"H",5:"i",6:"I",7:"f",9:"d"}[kind]
    values = array(code)
    values.frombytes(buf)
    if sys.byteorder!="little":
        values.byteswap()
    assert 1 in (rows,cols) and len(buf)==size and len(values)==rows*cols
    return name.decode("ascii"),values


@lru_cache(maxsize=12)
def sensors(root,tag):
    year = "14" if tag in DEV[:3] else "16" if tag in LATER[2:] else "15"
    suffix = "13" if tag=="134a" else "10"
    data = checked(root,f"S06/sw{year}_{tag}prh{suffix}.mat")
    assert data[126:128]==b"IM"
    cursor,out = 128,{}
    while cursor<len(data):
        kind,count = struct.unpack_from("<II",data,cursor)
        chunk = data[cursor:cursor+8+count]
        assert len(chunk)==8+count
        if kind==15:
            z = zlib.decompressobj()
            chunk = z.decompress(chunk[8:],128_000_000)
            assert z.eof
        result = vector(chunk)
        if result is not None:
            name,values = result
            assert name not in out
            out[name] = values
        cursor += count+8
    rate = F(25,2) if tag=="134a" else F(10)
    assert list(out.pop("fs"))==[rate] and set(out)=={"head","pitch","p"}
    assert len({len(v) for v in out.values()})==1
    return rate,out


class Call(NamedTuple):
    i: int
    day: str
    rec: str
    own: int
    wearer: str
    s: F
    n: int
    gaps: tuple
    pulse: tuple


def ipi(vals):
    # Corrected #685. Do not skip bad slots or convert milliseconds to seconds.
    v = [Decimal(s or "0") for s in vals]
    if any(not x.is_finite() or x<=0 or x==65535 for x in v):
        return ()
    return tuple(map(F,v))


def decode(i,d):
    tag = d["Tag"].removeprefix("sw")
    assert d["REC"].startswith("sw"+tag)
    role = int(d["Whale"]) if d["Whale"] else 0
    own = 1 if d["Focal"]=="1.0" and role==1 else (
        0 if d["Focal"]=="0.0" and role>1 else -1)
    n,s = int(d["nClicks"]),F(d["TsTo"])
    gaps = tuple(F(d[f"ICI{k}"] or 0) for k in range(1,41))
    assert n>0 and min(gaps)>=0
    pulse = ipi(d[f"IPI{k}"] for k in range(1,4)) if n>=3 else ()
    return Call(i,tag,d["REC"],own,d["IDN"],s,n,gaps,pulse)


def flags(calls):
    # Compare equal-length wearer rows between recording views as in #688.
    groups = defaultdict(list)
    marked = set()
    for c in calls:
        if c.own<0:
            marked.add(c.i)
        if c.own==1:
            groups[c.day[:3],c.n].append((c,c.gaps[:c.n-1]))
    for group in groups.values():
        for (c,g),(d,h) in combinations(group,2):
            if c.day!=d.day and 1 in (c.own,d.own) and all(
                    abs(a-b)<=TOL for a,b in zip(g,h,strict=True)):
                marked.update((c.i,d.i))
    return marked


@lru_cache(maxsize=1)
def read(root):
    blob = checked(root,"S19A/retagged.csv")
    reader = DictReader(StringIO(blob.decode("utf-8-sig"),newline=""),strict=True)
    bytag = defaultdict(list)
    days = {t[:3] for t in DEV+LATER}
    for i,d in enumerate(reader,2):
        assert reader.line_num==i and None not in d and None not in d.values()
        if d["Tag"][2:5] in days:
            c = decode(i,d)
            bytag[c.day].append(c)
    assert reader.line_num==3934
    for seq in bytag.values():
        seq.sort(key=lambda c:(c.s,c.i))
    a = [c for c in bytag["061b"] if c.rec=="sw061b00"]
    assert len(a)==838 and [a[k].s-a[k-1].s for k in (74,798)]==[F("629.0118"),F("2734.9907")]
    repl = {c.i:"sw061b00"+str(2+(i>=74)+(i>=798)) for i,c in enumerate(a)}
    bytag["061b"] = [c._replace(rec=repl.get(c.i,c.rec)) for c in bytag["061b"]]
    all_rows = [c for v in bytag.values() for c in v]
    return bytag,flags(all_rows)


def angle(sensor,i,j):
    def axis(k):
        p,h = sensor["pitch"][k],sensor["head"][k]
        return cos(p)*cos(h),cos(p)*sin(h),sin(p)
    a,b,c = axis(i)
    d,e,f = axis(j)
    return atan2(hypot(b*f-c*e,c*d-a*f,a*e-b*d),a*d+b*e+c*f)


def valid(sensor,lo,hi):
    return (0<=lo<=hi<len(sensor["p"]) and
            all(isfinite(x) for v in sensor.values() for x in v[lo:hi+1]))


def features(c,x,hist,t):
    out = [x,median(c.pulse),log(c.gaps[0]),log(c.gaps[1])]
    for role in (0,1):
        times = hist[role]
        a,b = bisect_left(times,t-10),bisect_left(times,t)
        out.extend((b-a,t-times[b-1] if b>a else 10,int(b==a)))
    return out


def response(sure,uncertain,t):
    def present(times):
        return bisect_right(times,t+6)>bisect_right(times,t+2)
    return 1 if present(sure) else None if present(uncertain) else 0


def issue_time(c):
    return c.s+sum(c.gaps[:2])+DELAY


def eligibility(c,starts,marks,mtimes):
    if c.n<3 or min(c.gaps[:2])<=0 or sum(c.gaps[:2])>1:
        return "prefix"
    t = issue_time(c)
    if bisect_right(starts,t)-bisect_left(starts,c.s-1)!=1:
        return "overlap"
    for u in (c.s,c.s+c.gaps[0],t-DELAY):
        i = bisect_left(mtimes,u-TOL)
        j = bisect_right(mtimes,min(t,u+TOL))
        if any(line!=c.i for _,line in marks[i:j]):
            return "collision"
    if not c.pulse:
        return "unrated"
    return None


def tag_rows(tag,seq,rate,sensor,bad,audit,shift):
    ids = {c.wearer for c in seq if c.own==1}
    assert len(ids)==1
    wearer = ids.pop()
    if wearer in ("","0","9999"):
        wearer = "unknown"
    limit = min(F(len(sensor["p"]))/rate,RELEASE.get(tag,10**9)-30)
    seq = [c for c in seq if c.s<limit]
    starts = [c.s for c in seq]
    marks = sorted((t,c.i) for c in seq for t in
                   accumulate((v for v in c.gaps if v>0),initial=c.s) if t<limit)
    mtimes = [t for t,i in marks]
    blocks = defaultdict(list)
    for c in seq:
        blocks[c.rec].append(c)
    hist = {k:tuple([c.s for c in v if c.own==r and c.i not in bad] for r in (0,1))
            for k,v in blocks.items()}
    unknown = {k:[c.s for c in v if c.i in bad] for k,v in blocks.items()}
    incoming = [c for c in seq if c.own==0]
    audit["nonwearer"] = len(incoming)
    audit["all_unrated"] = sum(not c.pulse for c in incoming)
    audit["conflicting_roles"] = sum(c.own<0 for c in seq)
    last = None
    for c in sorted(incoming,key=lambda r:(issue_time(r),r.i)):
        failure = eligibility(c,starts,marks,mtimes)
        if failure:
            audit[failure]+=1
            continue
        t = issue_time(c)
        block = blocks[c.rec]
        if block[0].s>c.s-10:
            audit["history"]+=1
            continue
        i = floor(rate*t)
        if not valid(sensor,floor(rate*(t-4)),i):
            audit["past_sensor"]+=1
            continue
        disjoint = last is None or t>=last+6
        if disjoint:
            last = t
            audit["reserved"]+=1
        # The disjoint slots are now fixed, even for later exclusions.
        covered = block[-1].s>t+6
        if t+6>=limit or not covered:
            audit["horizon"]+=1
            continue
        if not valid(sensor,i,floor(rate*(t+2))):
            audit["future_sensor"]+=1
            continue
        a,u = c.s,t
        i0,i1,i2,i3 = [floor(rate*(u+shift+k)) for k in (-4,-2,0,2)]
        if u+shift+2>=limit or not valid(sensor,i0,i3):
            audit["control_sensor"]+=1
            continue
        previous = angle(sensor,i0,i1)
        prior = angle(sensor,i1,i2)
        m = int(angle(sensor,i2,i3)<prior)
        w = response(hist[c.rec][1],unknown[c.rec],u)
        x = int(max(c.pulse)-min(c.pulse)<=EDGE)
        vec = features(c,x,hist[c.rec],a)
        vec.extend((sensor["p"][i2],sensor["pitch"][i2],prior,previous))
        assert len(vec)==len(FEATURES) and all(map(isfinite,vec))
        audit["kept"]+=1
        yield dict(day=tag,wearer=wearer,id=c.i,section=c.rec,x=x,m=m,w=w,
                   prior=prior,features=tuple(map(float,vec)),disjoint=disjoint)


def assemble(root,shift):
    assert shift in (0,-1,1)
    root = Path(root).resolve()
    data,bad = read(root)
    rows,counts = [],{}
    for day in DEV+LATER:
        audit = Counter()
        rate,sensor = sensors(root,day)
        rows.extend(tag_rows(day,data[day],rate,sensor,bad,audit,shift))
        extra = {"nonwearer","conflicting_roles","all_unrated","reserved"}
        assert audit["nonwearer"]==sum(n for k,n in audit.items() if k not in extra)
        counts[day] = dict(audit)
    assert len(rows)==len({r["id"] for r in rows})
    return rows,counts
