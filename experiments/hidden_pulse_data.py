"""Pinned sources and stereo alignment. Reuse our #1583 and #1770 readers.

S07 WhAM stereo clips (Paradise et al., DSWP and Project CETI, CC BY 4.0),
S19A annotations (Assayag et al.), S82R workbook (Diamant et al.) and
S01 catalogue (Sharma et al.). No output files or external requests.
"""

from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from fractions import Fraction as Q
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import combinations
from math import isfinite
from pathlib import Path
import wave


FS = 120_000
MANIFEST = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
LINES = range(2, 220)
FILES = range(1204, 1423)


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _verified(path, digest):
    _require(path.is_file() and not path.is_symlink(), f"Check file {path.name}")
    _require(path.stat().st_size <= 20_000_000, "Oversized stereo input")
    raw = path.read_bytes()
    _require(sha256(raw).hexdigest() == digest, f"Digest mismatch for {path.name}")
    return raw


def _release(root):
    """Use only the pinned bytes. Check WAV parameters before numerical analysis."""
    manifest = Path(__file__).with_name("stereo-caller-label.sha256")
    lines = _verified(manifest, MANIFEST).decode().splitlines()
    pins = {name: key for key, name in map(str.split, lines)}
    _require(set(pins) == {TABLE, *(f"S07/{n}.wav" for n in FILES)}, "Bad inventory")
    for folder in ("S07", "S19A"):
        _require(not (root / folder).is_symlink(), "Use a regular data directory")
    path = root / TABLE
    if not path.exists():
        path = root / "S19A" / "retagged.csv"
    text = _verified(path, pins[TABLE]).decode("utf-8-sig")
    pcm = {}
    for n in FILES:
        name = f"S07/{n}.wav"
        raw = _verified(root / name, pins[name])
        with wave.open(BytesIO(raw), "rb") as wav:
            _require((wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                      wav.getcomptype()) == (FS, 2, 2, "NONE"), "Unexpected S07 format")
            size = wav.getnframes()
            pcm[n] = wav.readframes(size)
            _require(0 < 4 * size == len(pcm[n]), "Truncated PCM")
    return text, pcm


def _annotations(text):
    """Keep the original positive gap prefix. The header counts as line one."""
    rows = {}
    for i, r in enumerate(csv.DictReader(StringIO(text)), 2):
        if r["Tag"] != "sw061b":
            continue
        n = int(float(r["nClicks"]))
        role = float(r["Focal"])
        _require(role in (0, 1) and n > 0, "Invalid role or click count")
        times = [float(r["TsTo"])]
        gaps = []
        for j in range(1, min(n, 40)):
            s = r[f"ICI{j}"]
            if not s or not float(s) > 0:
                break
            gaps.append(s)
            times.append(times[-1] + float(s))
        _require(all(map(isfinite, times)), "Non-finite click time")
        rows[i] = dict(start=times[0], samples=times, role=int(role), chunk=r["REC"],
                       speaker=r["Whale"], duration=float(r["Duration"]), clip=None,
                       end=times[-1] if n <= 40 and len(times) == n else None,
                       start_text=r["TsTo"], gaps_text=gaps, links={})

    # The entire tag, including the available prefix of incomplete calls,
    # participates in clustering and the other-row mark screen.
    cluster = 0
    reach = float("-inf")
    for i in sorted(rows, key=lambda j: (rows[j]["start"], j)):
        row = rows[i]
        if row["start"] > reach + 30:
            cluster += 1
        reach = max(reach, row["samples"][-1])
        row["cluster"] = cluster
    return rows


def _overlap(rows, clips):
    """Verify whole shared PCM spans within ten frames of the inferred offsets."""
    import numpy as np

    gaps = Counter()
    for i, j in combinations(sorted(clips, key=lambda n: rows[n]["start"]), 2):
        a, b = clips[i], clips[j]
        lag = round(FS * (rows[j]["start"] - rows[i]["start"]))
        if lag >= len(a):
            continue
        matches = []
        for shift in range(lag - 10, lag + 11):
            start = max(0, -shift)
            stop = min(len(a) - shift, len(b))
            if start < stop and np.array_equal(a[shift+start:shift+stop], b[start:stop]):
                matches.append(shift)
        if len(matches) == 1:
            rows[i]["links"][j] = matches[0]
            gaps[matches[0] - lag] += 1
        else:
            gaps["unconfirmed"] += 1
            print("PCM offset missing or ambiguous on lines", i, j)
    print("Predicted intersections and matches by signed offset error in frames",
          sum(gaps.values()), dict(gaps))


def load(data):
    """Read all sw061b rows, return them and 218 linked stereo arrays by line."""
    text, pcm = _release(Path(data))
    rows = _annotations(text)
    import numpy as np

    recs = list(dict.fromkeys(rows[i]["chunk"] for i in LINES))
    order = sorted(LINES, key=lambda i: (recs.index(rows[i]["chunk"]),
                                         int(float(rows[i]["speaker"])), i))
    clips = {}
    for i, n in zip(order, (j for j in FILES if j != 1390), strict=True):
        expected = FS * (rows[i]["duration"] + 1)
        matches = [j for j in FILES if abs(len(pcm[j]) / 4 - expected) <= 2.5]
        _require(matches == [n], "Sequence and duration joins disagree")
        rows[i]["clip"] = n
        clips[i] = np.frombuffer(pcm[n], dtype="<i2").reshape(-1, 2)

    # 1390 was left unmapped in #748. Verify its containment without turning
    # a duplicate crop into an extra annotation or an independent observation.
    orphan = pcm[1390]
    _require(len(orphan) == 4 * FS and pcm[1366][4*124500:4*244500] == orphan,
             "Unexpected orphan clip")
    _require(pcm[1389][4*141444:] == orphan[:4*92777], "Orphan overlap mismatch")
    print("1390 verified within 1366 and partly within 1389, no added frames")
    _overlap(rows, clips)
    return rows, clips, text


def m1(window):
    """Signed peak lag in 1/32-sample ticks and normalized correlation.

    Exactly 307 grid points lie inside ±40 µs. Zero padding makes the old
    Nyquist bin an ordinary positive bin, as in #914. First maximum wins.
    """
    import numpy as np

    _require(window.shape == (120, 2), "Expected a 1 ms stereo window")
    left, right = window.T * np.hanning(120)
    norm = np.sqrt((left @ left) * (right @ right))
    if not norm:
        return 0, 0.0
    spectrum = np.fft.rfft(left, 240).conj() * np.fft.rfft(right, 240)
    ticks = np.arange(-153, 154)
    values = np.fft.irfft(spectrum, 7680)[ticks] * 32
    j = values.argmax()
    return int(ticks[j]), float(values[j] / norm)



S01 = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
S82R = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'


def checked(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Check local input')
    with path.open('rb') as f:
        blob = f.read(8 * 1024**2 + 1)
    if len(blob) > 8 * 1024**2 or sha256(blob).hexdigest() != expected:
        raise ValueError(f'Check release for {path.name}')
    return blob


def xml(book, name, limit):
    if book.namelist().count(name) != 1 or book.getinfo(name).file_size > limit:
        raise ValueError('Unexpected workbook layout')
    with book.open(name) as f:
        raw = f.read(limit + 1)
    if len(raw) > limit or b'\x00' in raw or any(x in raw.upper() for x in (b'<!DOCTYPE', b'<!ENTITY')):
        raise ValueError('Unsafe XML')
    return ET.fromstring(raw)


def sheet(data):
    with ZipFile(BytesIO(checked(data / 'S82R/Results.xlsx', S82R))) as book:
        strings = [''.join(t.text or '' for t in s.iterfind('.//{*}t'))
                   for s in xml(book, 'xl/sharedStrings.xml', 1024**2)]
        rows = xml(book, 'xl/worksheets/sheet1.xml', 24 * 1024**2).find('{*}sheetData')

    def read(row):
        for cell in row.findall('{*}c'):
            key = cell.get('r').rstrip('0123456789')
            value = cell.findtext('{*}v', '')
            if value:
                yield key, strings[int(value)] if cell.get('t') == 's' else value

    header = dict(read(rows[0]))
    if header.get('BF') != 'URN' or 'codaNUM2018' not in header.values():
        raise ValueError('Missing allcodas headers')
    yield header
    for row in rows[1:]:
        yield {header[k]: v for k, v in read(row) if k in header}


def catalogue(data):
    raw = checked(data / 'S01/DominicaCodas.csv', S01)
    return csv.DictReader(StringIO(raw.decode('utf-8-sig'), newline=''))


def day(row):
    return datetime.strptime(row['Date'].replace('-', '/'), '%d/%m/%Y').date()


def gaps(row, n):
    return tuple(Decimal(row[f'ICI{i}']) for i in range(1, n))


def shape(g):
    return (len(g) == 4 and min(g[:2]) > max(g[2:]) and 5 * sum(g[:2]) >= 7 * sum(g[2:]))



def times(r):
    out=[Q(0)]
    for v in r['gaps_text']:
        out.append(out[-1]+Q(v))
    return out


def roster(root,rows,clips,text):
    with StringIO(text,newline='') as f:
        source={i:r for i,r in enumerate(csv.DictReader(f),2) if r['Tag']=='sw061b'}
    targets=[]
    joined=[]
    by_id=defaultdict(list)
    for r in catalogue(root):
        by_id[int(r['codaNUM2018'])].append(r)
    book=sheet(root)
    next(book)
    for r in book:
        if (r.get('Tag')!='sw061b' or r.get('Focal')!='1' or r['nClicks']!='4'
             or r.get('URN') not in ('0','1') or min(gaps(r,4))<Decimal('.01')):
            continue
        key=int(r['codaNUM2018'])
        z,=by_id[key]
        assert day(z)==date(1899,12,30)+timedelta(days=int(r['Date']))==date(2015,3,2)
        assert all(r[t]==z[t] for t in ('IDN','Unit','nClicks'))
        found=[i for i,y in source.items() if int(y['codaNUM2018'])==key]
        if len(found)!=1:
            print('nonunique or absent join',len(found))
            continue
        i,=found
        y=source[i]
        if (y['Unit']!=r['Unit'] or y['IDN']!=r['IDN'] or Q(y['Focal'])!=1 or Q(y['nClicks'])!=4
            or max(abs(Q(y[t])-Q(r[t])) for t in ('TsTo','ICI1','ICI2','ICI3'))>Q(1,10**8)):
            print('mismatch',i)
            continue
        print("Matched four line, REC, S19A REC, direct clip",i,r['REC'],y['REC'],i in clips)
        joined.append(i)
        if i in clips:
            targets.append(i)
    print("S82R mapped fours",len(targets))
    if targets or len(joined)!=3:
        raise ValueError("Recheck coverage for this pinned roster")
    print("Mapped four, five counts before eligibility",
          Counter(int(float(source[i]['nClicks'])) for i in clips))
    for i in clips:
        r=source[i]
        if Q(r['nClicks'])==5 and len(rows[i]['gaps_text'])==4 and min(map(Q,rows[i]['gaps_text']))>=Q(1,100):
            targets.append(i)
    return targets


def clusters(rows,clips):
    parts=[{i} for i in clips]
    for i in clips:
        for j in rows[i]['links']:
            u,v=(next(z for z in parts if k in z) for k in (i,j))
            if u!=v:
                u.update(v)
                parts.remove(v)
    print("Components",len(parts),Counter(map(len,parts)))
    return sorted(parts,key=lambda z:(-len(z),min(z)))
