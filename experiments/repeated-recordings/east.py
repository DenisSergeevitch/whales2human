"""Do two recordings of ADEON or AEON hold the same sound? FLAC by the checksum in the header, WAV by its length and first samples.

    python3 east.py read FOLDER ...      one table a folder: heads/<folder>.csv.gz     name,kind,samples,key     (can be started again)
    python3 east.py sums                 whole sound of 64 WAV files from every folder of WAV files, for the comparison with FLAC
    python3 east.py compare > east-coast.txt        writes east-coast.csv too

FLAC: 42 bytes a file, key = MD5 of the decoded sound (RFC 9639, section 8.2). WAV has no such checksum, so key = MD5 of the first 960 bytes
of samples. A WAV file and a FLAC file hold the same sound if the MD5 of all samples of the WAV file is the checksum in the FLAC file."""
import csv
import glob
import gzip
import hashlib
import http.client
import json
import os
import ssl
import struct
import sys
import threading
import time
import urllib.parse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

HOST, BUCKET, SITES = "storage.googleapis.com", "noaa-passive-bioacoustic", ("adeon/audio/", "aeon/audio/")
mine = threading.local()


def get(path, first=None, last=None, tries=8):
    """One request, the connection of the thread is kept open."""
    for k in range(tries):
        try:
            if getattr(mine, "c", None) is None:
                p = urllib.parse.urlparse(os.environ.get("HTTPS_PROXY", ""))
                mine.c = http.client.HTTPSConnection(p.hostname or HOST, p.port or 443, timeout=60, context=ssl.create_default_context())
                if p.hostname:
                    mine.c.set_tunnel(HOST, 443)
            mine.c.request("GET", path, headers={} if first is None else {"Range": f"bytes={first}-{last}"})
            r = mine.c.getresponse()
            b = r.read()
            if r.status in (200, 206):
                return b
        except (OSError, http.client.HTTPException):
            pass
        mine.c = None
        time.sleep(1.5 ** k)
    raise SystemExit(f"no answer for {path}")


def listed(prefix):
    token = ""
    while True:
        q = {"prefix": prefix, "maxResults": 1000, "fields": "nextPageToken,items(name,size)", **({"pageToken": token} if token else {})}
        d = json.loads(get(f"/storage/v1/b/{BUCKET}/o?{urllib.parse.urlencode(q)}"))
        yield from ((x["name"], int(x["size"])) for x in d.get("items", []) if x["name"].endswith((".flac", ".wav")))
        token = d.get("nextPageToken")
        if not token:
            return


def chunk(b):
    """Where the samples of a WAV file begin, bytes for one moment, and bits."""
    i, block, bits = 12, 0, 0
    while i + 8 <= len(b):
        name, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if name == b"fmt ":
            block, bits = struct.unpack("<HH", b[i + 20:i + 24])
        if name == b"data":
            return i + 8, block, bits, n
        i += 8 + n + (n & 1)
    return 0, 0, 0, 0


def head(x):
    name, size = x
    url = f"/{BUCKET}/{urllib.parse.quote(name)}"
    if size < 42:
        return name, "short", 0, ""
    if name.endswith(".flac"):
        b = get(url, 0, 41)
        ok = b[:4] == b"fLaC"
        return name, "flac", int.from_bytes(b[18:26], "big") & (1 << 36) - 1 if ok else 0, b[26:42].hex() if ok else ""
    b = get(url, 0, 1099)
    at, block, bits, n = chunk(b) if b[:4] == b"RIFF" else (0, 0, 0, 0)
    if not block or len(b) < at + 960:
        return name, "wav", 0, ""
    s = b[at:at + 960]
    flat = all(s[i:i + block] == s[:block] for i in range(0, 960, block))
    return name, "wav-flat" if flat else "wav" if n else "wav-open", (n or size - at) // block, hashlib.md5(s).hexdigest()


def rows(kinds=("flac", "wav")):
    for f in sorted(glob.glob("heads/*.csv.gz")):
        for r in csv.reader(gzip.open(f, "rt")):
            if r[1].split("-")[0] in kinds:
                yield r


folder = lambda n: "/".join(n.split("/")[2:4])


def read(prefixes):
    os.makedirs("heads", exist_ok=True)
    for p in prefixes:
        out = "heads/" + p.strip("/").replace("/", "_") + ".csv.gz"
        if os.path.exists(out):
            continue
        t = time.time()
        with ThreadPoolExecutor(64) as pool:
            got = list(pool.map(head, listed(p)))
        with gzip.open(out + ".part", "wt") as f:
            csv.writer(f, lineterminator="\n").writerows(got)
        os.rename(out + ".part", out)
        print(time.strftime("%H:%M:%S"), p, len(got), "files", round(time.time() - t), "s", flush=True)


FEW = 64


def whole(name):
    b = get(f"/{BUCKET}/{urllib.parse.quote(name)}")
    at, block, _, n = chunk(b[:1100])
    s = b[at:at + n] if n else b[at:]
    return name, len(s) // block, hashlib.md5(s[:len(s) // block * block]).hexdigest()


def sums():
    by = defaultdict(list)
    for n, kind, samples, key in rows(("wav",)):
        if kind == "wav":
            by[folder(n)].append(n)
    todo = [n for v in by.values() if len(v) >= 100 for n in (sorted(v)[(2 * i + 1) * len(v) // (2 * FEW)] for i in range(FEW))]
    with ThreadPoolExecutor(8) as pool, open("sums.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        for r in pool.map(whole, todo):
            w.writerow(r)
            f.flush()


def constant(samples, value):
    """MD5 of a recording of one channel and 24 bits in which every sample has the same value."""
    m, one = hashlib.md5(), value.to_bytes(3, "little", signed=True) * 65536
    for _ in range(samples // 65536):
        m.update(one)
    m.update(one[:samples % 65536 * 3])
    return m.hexdigest()


def compare():
    count, bad, flac, wav, flat, seen = defaultdict(Counter), [], defaultdict(list), defaultdict(list), [], defaultdict(set)
    base = lambda n: n.rsplit("/", 1)[1].rsplit(".", 1)[0]
    for n, kind, samples, key in rows():
        samples, k = int(samples), "flac" if n.endswith(".flac") else "wav"
        count[folder(n)][k] += 1
        if not samples or not key.strip("0"):
            bad.append((n, kind))
        elif kind == "wav-flat":
            flat.append(n)
        else:
            (flac if k == "flac" else wav)[samples, key].append(n)
            seen[k].add((folder(n), base(n)))
    total = Counter()
    for c in count.values():
        total += c
    print(f"{total['flac']} FLAC and {total['wav']} WAV files in {len(count)} folders. Could not be compared: {len(bad)}")
    for n, kind in bad:
        print(f"   {kind:5s} {n}")
    out = []
    twins = [(k, sorted(v)) for k, v in sorted(flac.items()) if len(v) > 1]
    print(f"\nFLAC beside FLAC, length and MD5 of all samples: {len(twins)} sounds in {sum(len(v) for _, v in twins)} files")
    for (samples, key), v in twins:
        value = next((x for x in (0, 192) if constant(samples, x) == key), None)
        name = "one value throughout" if value is not None else "same name in two folders" if len(set(map(base, v))) == 1 else "OTHER NAME"
        out += [(name, "" if value is None else value, samples, key, n) for n in v]
    for (name, value), c in sorted(Counter((o[0], o[1]) for o in out).items(), key=str):
        print(f"   {c} files: {name} {value}")
        for f, k in sorted(Counter(folder(o[4]) for o in out if o[:2] == (name, value)).items()):
            print(f"      {k:6d} {f}")
    twins = [(k, sorted(v)) for k, v in sorted(wav.items()) if len(v) > 1]
    print(f"\nWAV beside WAV, length and first 960 bytes of samples: {len(twins)} sounds in {sum(len(v) for _, v in twins)} files. {len(flat)} more begin with one value repeated and are not compared")
    for n in flat[:20]:
        print(f"   flat   {n}")
    for (f, name), k in sorted(Counter((" and ".join(sorted(set(map(folder, v)))), "same name" if len(set(map(base, v))) == 1 else "OTHER NAME") for _, v in twins).items()):
        print(f"   {k:6d} {name}: {f}")
    out += [("WAV, " + ("same name" if len(set(map(base, v))) == 1 else "other name"), "", s, key, n) for (s, key), v in twins for n in v]
    both = seen["flac"] & seen["wav"]
    print(f"\nWAV beside FLAC: {len(both)} WAV files have a FLAC file of the same name in the same folder, {len(seen['wav']) - len(both)} have none")
    if os.path.exists("sums.csv"):
        res = defaultdict(Counter)
        for n, samples, key in csv.reader(open("sums.csv")):
            hit = flac.get((int(samples), key), [])
            res[folder(n)]["the FLAC file of the same name" if any(base(n) == base(h) for h in hit) else "ANOTHER FLAC FILE" if hit else "none, one of the same name is there" if (folder(n), base(n)) in both else "none"] += 1
            if hit and all(base(n) != base(h) for h in hit):
                out.append(("WAV as FLAC, other name", "", samples, key, f"{n} = {hit[0]}"))
        print(f"   whole sound of {sum(sum(c.values()) for c in res.values())} WAV files, {FEW} spread evenly over each folder with 100 or more. Its MD5 is that of")
        for f, c in sorted(res.items()):
            print(f"      {f}: " + ", ".join(f"{k} {v}" for v, k in c.most_common()))
    print("\nfiles by folder (FLAC, WAV, SHA-256 of the sorted lines name,kind,samples,key):")
    lines = defaultdict(list)
    for r in rows():
        lines[folder(r[0])].append(",".join(r))
    for f, v in sorted(lines.items()):
        print(f"   {count[f]['flac']:6d} {count[f]['wav']:6d} {hashlib.sha256(chr(10).join(sorted(v)).encode()).hexdigest()[:16]} {f}")
    with open("east-coast.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "value", "samples", "md5", "file"])
        w.writerows(out)


if __name__ == "__main__":
    {"read": lambda: read(sys.argv[2:]), "sums": sums, "compare": compare}[sys.argv[1]]()
