#!/usr/bin/env python3
"""Core 200 kHz HARP reader, 64-bit mended coda detector, HARP-rest-aware surface-departure tracker,
surfacing-cycle ('since') extractor, and secondary caller-vs-departing-whale voice matcher.

Fixes two documented T-2994 bugs upfront:
  1. 64-bit floating-point running energy sum (_energy64, eliminating float32 cancellation drift).
  2. Embedded XWAV 'harp' sector UTC mapping: every 75 s piece is placed at its true UTC,
     internal recorder rests (> 0.5 s) remain explicit zeros in L, and candidate codas crossing
     a rest are rejected before selection.

Works uniformly across NEFSC_HARP (WAT-BP), DCLDE_2018 HF, and PIPAN_200 (all 200 kHz mono FLAC).
"""
import calendar, csv, datetime, fnmatch, hashlib, http.client, io, os, pathlib, re, struct, time
import urllib.parse, urllib.request, warnings
import numpy as np
import soundfile as sf
from numba import njit
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, firwin, hilbert

warnings.simplefilter("ignore")

GCS = "https://storage.googleapis.com/noaa-passive-bioacoustic/"

# --- Signal & click constants (identical to T-2886 / T-2994) ---
FS, Q = 200000, 4
F4 = FS / Q                        # 50,000 Hz
BIN = 12                           # 0.24 ms per level step
FB = F4 / BIN                      # 4166.6667 Hz
THIN = firwin(56, 20500, fs=FS, window=("kaiser", 6.0)).astype("f4")
HIGH = butter(4, 2500, btype="high", fs=F4, output="sos").astype("f4")

CLICK_DB, NEAR = 18.0, int(0.004 * F4)
PRE, LONG_SHAPE = 48, 444
BANDS = (3e3, 6e3, 10e3, 16e3, 25e3, 40e3, 60e3)

# --- Coda constants (Rules B-D of T-2886 / T-2994) ---
LIKE, REACH, STEP_DB, ALONE = 0.65, 0.60, 9.0, 0.60
COLOUR = -7.0
FAST, SLOWEST = 500.0, 850.0
EVEN = 0.13
WIDE = 8
FIRST_ECHO = 21.0
SHARE = 0.30
SAME_ECHO = 0.75

# --- Surface-departure & 1-min echo-piece constants (leaving.py & after.py exact values) ---
STEPS = 4
WIDTH = STEPS / FB                 # 0.00096 s
BIN_MS = WIDTH * 1e3               # 0.96 ms
CAP = 16.0
FAR_MS, NEAR_ECHO_DB = 600.0, 3.0
COLUMN, LONG_COLS, LOW_BIN = 5.0, 48, 20
MOST, REACH_MS, APART_COLS = 2.5, 75.0, 18
ALL_SCORE, MINUTE_SCORE = 6.0, 5.0
AWAY = np.r_[0:1000:125., 1000:3000:200., 3000:6001:400.]
SINK = np.arange(0.7, 1.81, 0.025)

PIECE_COLS, LEAST_PIECE, NEXT_PIECE = 12, 7.0, 12
WAYS = np.arange(-20, 21) / 10.0
SLOPE = 0.3
BEFORE_S, TOTAL_S = 4080.0, 8400.0     # -68 min to +72 min around anchor call
QUARTER_S, KNOWN_S = 900.0, 30.0
WHEN_6_12 = (360.0, 720.0)             # primary pre-registered window: 6 to 12 min
MOMENTS = np.arange(-36, 54, 3) * 60.0 # 30 moments, 3-min grid
WEIGHTS_GULF = (-8.40, 1.63, 1.02)     # fixed Gulf Poisson-regression weights

# --- Voice constants (T-3086 voice.py exact values, secondary diagnostic only) ---
VOICE_DELAYS = 1.5 + 0.04 * np.arange(128)
V_BEFORE, V_AFTER, V_PULSE, V_EDGE, V_LAGS, V_SMOOTH, V_AROUND = 20, 400, 80, 12, 340, 5, 81
V_TAPER = np.ones(V_PULSE)
V_TAPER[:V_EDGE] = np.hanning(2 * V_EDGE)[:V_EDGE]
V_TAPER[-V_EDGE:] = np.hanning(2 * V_EDGE)[V_EDGE:]

# --- Process-local HTTP keep-alive & header cache ---
_LINE = {}
_HEAD = {}
_SEEK = {}
_CRC = []
for _a in range(256):
    _c = _a
    for _ in range(8):
        _c = (_c << 1 ^ 7) & 255 if _c & 128 else _c << 1
    _CRC.append(_c)


def fetch(key, a=None, b=None):
    """Fetch byte range [a, b) or full object for a GCS key."""
    url = GCS + urllib.parse.quote(key)
    u = urllib.parse.urlsplit(url)
    p = urllib.request.getproxies().get("https")
    headers = {} if a is None else {"Range": f"bytes={a}-{b - 1}"}
    err = None
    for k in range(8):
        try:
            if "c" not in _LINE:
                if p:
                    q = urllib.parse.urlsplit(p)
                    _LINE["c"] = http.client.HTTPSConnection(q.hostname, q.port, timeout=120)
                    _LINE["c"].set_tunnel(u.hostname, 443)
                else:
                    _LINE["c"] = http.client.HTTPSConnection(u.hostname, timeout=120)
            _LINE["c"].request("GET", u.path, headers=headers)
            r = _LINE["c"].getresponse()
            d = r.read()
            if r.status not in (200, 206):
                raise OSError(f"HTTP {r.status} for {key}")
            if a is not None and b is not None and len(d) != (b - a):
                raise OSError(f"Short read {len(d)} != {b - a} for {key}")
            return d
        except Exception as e:
            err = e
            _LINE.pop("c", None)
            time.sleep(0.5 + 1.5 * k)
    raise err


def _list_prefix(prefix):
    out, marker = [], ""
    while True:
        q = urllib.parse.urlencode({"prefix": prefix, "marker": marker, "max-keys": 1000})
        u = urllib.parse.urlsplit(GCS + "?" + q)
        p = urllib.request.getproxies().get("https")
        if p:
            pq = urllib.parse.urlsplit(p)
            c = http.client.HTTPSConnection(pq.hostname, pq.port, timeout=60)
            c.set_tunnel(u.hostname, 443)
        else:
            c = http.client.HTTPSConnection(u.hostname, timeout=60)
        c.request("GET", u.path + "?" + u.query)
        x = c.getresponse().read().decode("utf-8", "replace")
        c.close()
        ks = re.findall(r"<Key>(.*?)</Key>.*?<ETag>\"?(.*?)\"?</ETag>.*?<Size>(\d+)</Size>", x, re.S)
        out += [(k, int(sz), et) for k, et, sz in ks]
        if "<IsTruncated>true" not in x or not ks:
            return out
        marker = ks[-1][0]


def list_deployment_files(gcs_prefix_spec, deployment=""):
    """List all .flac files for a deployment (supports '*' wildcard in parent prefix for DCLDE 2018)."""
    if "*" in gcs_prefix_spec:
        base = gcs_prefix_spec.split("*")[0]
        parent = base.rsplit("/", 1)[0] + "/"
        url = GCS + "?" + urllib.parse.urlencode({"prefix": parent, "delimiter": "/", "max-keys": 1000})
        xml = urllib.request.urlopen(url, timeout=30).read().decode("utf-8", "replace")
        sub_prefixes = [p for p in re.findall(r"<Prefix>(.*?)</Prefix>", xml) if p != parent]
        pat_dir = gcs_prefix_spec.rsplit("/audio/", 1)[0] + "/"
        matched = sorted(p for p in sub_prefixes if fnmatch.fnmatch(p, pat_dir))
        files = []
        for mp_dir in matched:
            files += _list_prefix(mp_dir + "audio/")
    else:
        files = _list_prefix(gcs_prefix_spec)
    out = []
    for k, sz, et in files:
        if not k.lower().endswith(".flac"):
            continue
        bn = k.rsplit("/", 1)[-1]
        # Exclude WAT-BP deck test file & DEV Week 1 (2017-06-27..2017-07-03)
        if deployment == "wat_bp_02":
            if "170626_180200" in bn:
                continue
            ts = filename_utc(k)
            if ts is not None and ts < datetime.datetime(2017, 7, 4, 0, 0, 0, tzinfo=datetime.timezone.utc).timestamp():
                continue
        ts = filename_utc(k)
        if ts is not None:
            out.append((k, sz, et, ts))
    out.sort(key=lambda r: (r[3], r[0]))
    return out


def filename_utc(key):
    """Parse YYMMDD_HHMMSS or YYYYMMDD_HHMMSS UTC timestamp from HARP filename."""
    bn = key.rsplit("/", 1)[-1]
    m8 = re.search(r"(\d{8})_(\d{6})", bn)
    if m8:
        return datetime.datetime.strptime(m8.group(1) + m8.group(2), "%Y%m%d%H%M%S").replace(tzinfo=datetime.timezone.utc).timestamp()
    m6 = re.search(r"(\d{6})_(\d{6})", bn)
    if m6:
        return datetime.datetime.strptime(m6.group(1) + m6.group(2), "%y%m%d%H%M%S").replace(tzinfo=datetime.timezone.utc).timestamp()
    return None


def stamp(key):
    """Compact timestamp identifier YYYYMMDD_HHMMSS for a recording key."""
    ts = filename_utc(key)
    if ts is None:
        return key.rsplit("/", 1)[-1].split(".")[0]
    return datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")


def _parse_harp(d):
    """Parse XWAV 'harp' chunk (after 8-byte 'riff' + 'harp' or 12-byte riff header) into pieces array:
    columns = [file_start_s, utc_start_s, dur_s]."""
    idx = d.find(b"harp")
    if idx < 0:
        return None
    h = d[idx + 8:]
    if len(h) < 56:
        return None
    nrows = struct.unpack("<H", h[36:38])[0]
    rows, at = [], 0.0
    for k in range(nrows):
        r = h[56 + 32 * k : 88 + 32 * k]
        if len(r) < 32:
            break
        y, mo, da, hh, mi, ss, ms = struct.unpack("<6BH", r[:8])
        _, sz, _, rate = struct.unpack("<4I", r[8:24])
        if rate <= 0:
            continue
        try:
            ut = calendar.timegm((2000 + y, mo, da, hh, mi, ss)) + ms / 1e3
        except Exception:
            continue
        dur = sz / 2.0 / rate
        rows.append((at, ut, dur))
        at += dur
    if not rows:
        return None
    return np.array(rows, dtype=np.float64)


def head(key, size=None):
    """Cached FLAC header parse: (p0, mark, info, block, rate, dur_s, silent, pieces)."""
    if key not in _HEAD:
        nbytes = 120000 if size is None else min(size, 120000)
        b = fetch(key, 0, nbytes)
        p = 4
        info, harp_pcs, seek_raw = None, None, None
        while p + 4 <= len(b):
            t = b[p]
            n = int.from_bytes(b[p + 1 : p + 4], "big")
            if p + 4 + n > len(b):
                b = fetch(key, 0, p + 4 + n + 65536)
            d = b[p + 4 : p + 4 + n]
            kind = t & 127
            if kind == 0:
                info = d
            elif kind == 3:
                seek_raw = d
            elif kind == 2 and b"harp" in d[:32]:
                harp_pcs = _parse_harp(d)
            p += 4 + n
            if t >> 7:
                break
        if info is None:
            raise ValueError(f"No FLAC STREAMINFO in {key}")
        block = int.from_bytes(info[:2], "big")
        max_frame = int.from_bytes(info[7:10], "big")
        rate = int.from_bytes(info[10:13], "big") >> 4
        nsamp = int.from_bytes(info[13:18], "big") & ((1 << 36) - 1)
        dur = nsamp / rate if rate > 0 and nsamp > 0 else 2250.0
        is_silent = 0 < max_frame < 20
        if harp_pcs is None:
            t0 = filename_utc(key) or 0.0
            harp_pcs = np.array([[0.0, t0, dur]], dtype=np.float64)
        if len(_HEAD) > 512:
            _HEAD.clear()
            _SEEK.clear()
        if seek_raw is not None and nsamp > 0:
            q = np.frombuffer(seek_raw, dtype=[("s", ">u8"), ("b", ">u8"), ("n", ">u2")])
            q = q[(q["s"] < nsamp) & (q["s"] != 0xFFFFFFFFFFFFFFFF)]
            if len(q) and int(q["s"][0]) == 0:
                _SEEK[key] = (q["s"].astype(np.int64), q["b"].astype(np.int64), int(nsamp))
        _HEAD[key] = (p, b[p : p + 4], info, block, rate, dur, is_silent, harp_pcs)
    return _HEAD[key]


def pieces(key, size=None):
    return head(key, size)[7]


def file_sec_to_utc(pcs, s):
    """Map file-local second s to true UTC via HARP sector table."""
    k = max(0, int(np.searchsorted(pcs[:, 0], s, "right")) - 1)
    return float(pcs[k, 1] + (s - pcs[k, 0]))


def utc_to_file_sec(pcs, u):
    """Map true UTC u to file-local second via HARP sector table, or None if outside file."""
    for fs0, u0, dur in pcs:
        if u0 - 1.0 <= u <= u0 + dur + 1.0:
            return float(fs0 + max(0.0, min(dur, u - u0)))
    return None


def rests_in_file(pcs):
    """File-local seconds where an embedded HARP rest (> 0.5 s gap or jump) occurs."""
    if len(pcs) < 2:
        return np.zeros(0, dtype=np.float64)
    dt_utc = np.diff(pcs[:, 1])
    dt_file = pcs[:-1, 2]
    bad = np.abs(dt_utc - dt_file) > 0.5
    return pcs[1:, 0][bad]


def crosses_rest(pcs, a, b):
    r = rests_in_file(pcs)
    return bool(((r > a) & (r <= b)).any()) if len(r) else False


def frames(b, key, size=None):
    _, mark, _, _, _, _, _, _ = head(key, size)
    o = []
    i = b.find(mark)
    more = {12: 1, 13: 2, 14: 2}.get(mark[2] & 15, 0) + {6: 1, 7: 2}.get(mark[2] >> 4, 0)
    while 0 <= i < len(b) - 12:
        c = b[i + 4]
        n = 1 if c < 0x80 else 2 if c >> 5 == 6 else 3 if c >> 4 == 14 else 4 if c >> 3 == 30 else 0
        if n:
            v = c if n == 1 else c & (0xFF >> (n + 1))
            for k in range(1, n):
                v = v << 6 | b[i + 4 + k] & 63
            s = 0
            for x in b[i : i + 4 + n + more]:
                s = _CRC[s ^ x]
            if i + 4 + n + more < len(b) and s == b[i + 4 + n + more]:
                o.append((i, v))
        i = b.find(mark, i + 2)
    return [x for x in o if sum(abs(x[1] - y[1]) <= len(b) // 1000 + 2 for y in o) > len(o) / 2]


def decode(b, key, first, size=None):
    p0, _, info, block, rate, _, _, _ = head(key, size)
    if rate != FS:
        raise ValueError(f"Expected {FS} Hz, got {rate} Hz in {key}")
    a = [(p0, 0)] if first else frames(b[:200000], key, size)
    q = max(0, len(b) - 200000)
    z = frames(b[q:], key, size)
    if not a or not z or z[-1][1] <= a[0][1]:
        return np.zeros(0, "f4"), 0.0
    (o, v), (p, u) = a[0], z[-1]
    n = (u - v) * block
    i = bytearray(info)
    i[13] = i[13] & 0xF0 | n >> 32
    i[14:18] = (n & 0xFFFFFFFF).to_bytes(4, "big")
    i[18:34] = bytes(16)
    with sf.SoundFile(io.BytesIO(b"fLaC\x80" + len(i).to_bytes(3, "big") + bytes(i) + b[o : q + p])) as f:
        x = f.read(n, dtype="float32", always_2d=True)[:, 0]
    return x, v * block / FS


def place(key, size, t):
    p0, _, _, block, _, dur, _, _ = head(key, size)
    lo, hi = (p0, 0.0), (size, dur)
    if t <= 0.5:
        return p0
    for _ in range(14):
        g = int(min(max(lo[0] + (hi[0] - lo[0]) * (t - 0.25 - lo[1]) / max(hi[1] - lo[1], 1e-6), lo[0]), max(lo[0], hi[0] - 9000)))
        f = frames(fetch(key, g, min(size, g + 30000)), key, size)
        if not f:
            break
        at, u = g + f[0][0], f[0][1] * block / FS
        if t - 0.5 <= u <= t:
            return at
        if u < t:
            lo = at, u
        else:
            hi = at, u
    return lo[0]


def sound(key, size, a, b):
    p0, _, info, _, rate, dur, is_silent, _ = head(key, size)
    a = max(0.0, a)
    b = min(dur, b)
    if b <= a:
        return np.zeros(0, "f4"), a
    if is_silent:
        return np.zeros(int((b - a) * FS), "f4"), a
    if rate != FS:
        raise ValueError(f"Expected {FS} Hz, got {rate} Hz in {key}")
    if key in _SEEK:
        at_s, bt_s, nsamp = _SEEK[key]
        a_s = int(round(a * FS))
        b_s = min(nsamp, int(round(b * FS)))
        if b_s <= a_s:
            return np.zeros(0, "f4"), a
        i = max(0, int(np.searchsorted(at_s, a_s, side="right")) - 1)
        j = int(np.searchsorted(at_s, b_s))
        ba = p0 + int(bt_s[i])
        bb = p0 + int(bt_s[j]) if j < len(at_s) else size
        n = int((at_s[j] if j < len(at_s) else nsamp) - at_s[i])
        d = fetch(key, ba, min(size, bb))
        inf = bytearray(info)
        inf[13] = inf[13] & 0xF0 | n >> 32
        inf[14:18] = (n & 0xFFFFFFFF).to_bytes(4, "big")
        inf[18:34] = bytes(16)
        with sf.SoundFile(io.BytesIO(b"fLaC\x80" + len(inf).to_bytes(3, "big") + bytes(inf) + d)) as f:
            x = f.read(n, dtype="float32", always_2d=True)[:, 0]
        off = int(a_s - at_s[i])
        end = int(b_s - at_s[i])
        return x[off:end], a_s / FS
    A = place(key, size, a)
    first = A <= p0
    A = 0 if first else A
    B = size if b >= dur - 1.0 else min(size, place(key, size, b + 0.6) + 30000)
    return decode(fetch(key, A, B), key, first, size)


# --- Clicks (64-bit mended running sum!) ---
@njit(fastmath=True)
def _thin(x, h, q):
    m = len(h); half = m // 2; n = (len(x) - m) // q + 1; y = np.empty(n, np.float32)
    for i in range(n):
        s = np.float32(0.0); a = i * q
        for k in range(half):
            s += h[k] * (x[a + k] + x[a + m - 1 - k])
        y[i] = s
    return y


@njit(fastmath=True)
def _high(y, sos):
    z = np.zeros((len(sos), 2), np.float32)
    for i in range(len(y)):
        v = y[i]
        for k in range(len(sos)):
            o = sos[k, 0] * v + z[k, 0]
            z[k, 0] = sos[k, 1] * v - sos[k, 4] * o + z[k, 1]
            z[k, 1] = sos[k, 2] * v - sos[k, 5] * o
            v = o
        y[i] = v


@njit
def _energy64(y, w):
    """64-bit running mean squared energy (mended fix for T-2975/T-2994 float32 drift)."""
    n = len(y); e = np.empty(n, np.float32); s = 0.0; f = 1.0 / w
    for i in range(n + w // 2):
        if i < n:
            v = float(y[i])
            s += v * v
        if i >= w:
            v = float(y[i - w])
            s -= v * v
        if i >= w // 2:
            val = s * f
            e[i - w // 2] = val if val > 1e-20 else 1e-20
    return e


@njit
def _tops(e, noise, b, ratio, w):
    p = []; r = []; i = w
    while i < len(e) - w:
        k = min(i // b, len(noise) - 1)
        if e[i] < ratio * noise[k]:
            i += 1
            continue
        ok = True
        for j in range(i + w, i - w - 1, -1):
            if e[j] > e[i] or (e[j] == e[i] and j < i):
                ok = False
                break
        if ok:
            p.append(i); r.append(e[i] / noise[k]); i += w
        else:
            i += 1
    return np.array(p, np.int64), np.array(r, np.float32)


def clicks(x):
    """Extract level L (quarter dB over running noise, 0.24 ms/step), click times t, levels s, shapes w, 6-band k."""
    if len(x) < 1024:
        return dict(L=np.zeros(0, "u1"), t=np.zeros(0), s=np.zeros(0), w=np.zeros((0, LONG_SHAPE), "i1"), k=np.zeros((0, 6), "f4"))
    n = len(x) // (Q * BIN) * BIN
    y = _thin(np.concatenate([np.zeros(28, "f4"), x, np.zeros(28, "f4")]), THIN, Q)
    _high(y, HIGH)
    e = _energy64(y, 10)
    b = e[:n].reshape(-1, BIN).max(1)
    hop = 1028; m = len(b) // hop + 1
    md = np.array([np.median(b[max(0, k * hop - 4 * hop) : k * hop + 4 * hop : 7]) for k in range(m)])
    noise = np.interp(np.arange(len(b)), np.arange(m) * hop, md).astype("f4")
    p, r = _tops(e, noise, BIN, np.float32(10 ** (CLICK_DB / 10)), NEAR)
    k = (p > PRE) & (p < len(y) - LONG_SHAPE)
    p, r = p[k], r[k]
    if len(p):
        w = y[p[:, None] + np.arange(-PRE, LONG_SHAPE - PRE)]
        w = np.round(127 * w / np.maximum(np.abs(w).max(1, keepdims=True), 1e-9)).astype("i1")
        q = np.clip(p * Q - 128, 0, max(0, len(x) - 512))
        f = np.fft.rfftfreq(512, 1.0 / FS)
        z = np.abs(np.fft.rfft(x[q[:, None] + np.arange(512)] * np.hanning(512).astype("f4"), axis=1)) ** 2
        kk = np.stack([10 * np.log10(np.maximum(z[:, (f >= a) & (f < c)].sum(1), 1e-20)) for a, c in zip(BANDS, BANDS[1:])], 1).astype("f4")
    else:
        w = np.zeros((0, LONG_SHAPE), "i1")
        kk = np.zeros((0, 6), "f4")
    return dict(
        L=np.clip(np.round(40 * np.log10(np.maximum(b / noise, 1.0))), 0, 255).astype("u1"),
        t=p / F4,
        s=10 * np.log10(np.maximum(r, 1.0)),
        w=w,
        k=kk,
    )


# --- Coda grouping & readability (Rules B-D of T-2886 / T-2994) ---
@njit(fastmath=True)
def _pulses(w):
    P = np.zeros((len(w), 2), np.int64)
    for i in range(len(w)):
        for q in range(2):
            v = np.float32(0.0); b = 0
            for k in range(10, 400):
                if abs(k - 48) < 30 or (q == 1 and abs(k - 48 - P[i, 0]) < 30):
                    continue
                if abs(w[i, k]) > v:
                    v = abs(w[i, k]); b = k - 48
            if v >= 0.55 * 127:
                P[i, q] = b
            else:
                break
    return P


@njit(fastmath=True)
def _at(w, i, j, d):
    s = np.float32(0.0); p = np.float32(0.0); q = np.float32(0.0)
    for k in range(max(10, 10 - d), min(400, 400 - d)):
        u = np.float32(w[i, k]); v = np.float32(w[j, k + d])
        s += u * v; p += u * u; q += v * v
    return s / np.sqrt(p * q + np.float32(1e-9))


@njit(fastmath=True)
def _best_shift(w, P, i, j):
    c = np.float32(-1.0); d = 0
    for x in range(-6, 7):
        v = _at(w, i, j, x)
        if v > c:
            c = v; d = x
    if c < 0.72:
        for x in (P[j, 0], P[j, 1], -P[i, 0], -P[i, 1]):
            if x == 0:
                continue
            for y in range(x - 3, x + 4):
                v = _at(w, i, j, y)
                if v > c + 0.08:
                    c = v; d = y
    return c, d


@njit
def _tie(t, s, w):
    n = len(t); P = _pulses(w); nxt = np.full(n, -1, np.int64); cn = np.zeros(n, np.float32); dn = np.zeros(n, np.int64)
    for i in range(n):
        j = i + 1
        while j < n and t[j] - t[i] <= REACH:
            if t[j] - t[i] > 0.012 and abs(s[j] - s[i]) <= STEP_DB:
                c, d = _best_shift(w, P, i, j)
                if c >= LIKE and (nxt[i] < 0 or (t[j] - t[nxt[i]] < 0.04 and c > cn[i] + 0.1)):
                    nxt[i] = j; cn[i] = c; dn[i] = d
            j += 1
    prv = np.full(n, -1, np.int64)
    for i in range(n):
        j = nxt[i]
        if j >= 0 and (prv[j] < 0 or cn[prv[j]] < cn[i]):
            prv[j] = i
    return nxt, prv, dn, P


def _regular(g):
    q = np.log(g / np.median(g))
    return bool(np.all((np.abs(q) < EVEN) | (np.abs(q - np.log(2.0)) < EVEN) | (np.abs(q - np.log(3.0)) < EVEN)))


def _colour(k):
    return float(np.median(np.maximum(k[:, 4], k[:, 5]) - np.maximum(k[:, 1], k[:, 2])))


def groups(z):
    """Exact T-2886 / T-2994 Rule B-C click groups standing alone with whale click colour <= -7 dB."""
    t, s, w, k = z["t"], z["s"].astype("f8"), z["w"].astype("f4"), z["k"]
    if len(t) < 4:
        return []
    nxt, prv, dn, P = _tie(t, s, w)
    out = []
    for i in range(len(t)):
        if prv[i] >= 0 or nxt[i] < 0:
            continue
        c, d = [i], [0]
        while nxt[c[-1]] >= 0 and prv[nxt[c[-1]]] == c[-1]:
            d.append(d[-1] + int(dn[c[-1]]))
            c.append(int(nxt[c[-1]]))
        if not 4 <= len(c) <= 20:
            continue
        idx = np.array(c, np.int64)
        T = t[idx] + np.array(d, np.float64) / F4
        g = 1e3 * np.diff(T)
        if g.min() <= 0 or not 40.0 <= np.median(g) <= 300.0:
            continue
        lev = float(np.median(s[idx]))
        a, b = np.searchsorted(t, (T[0] - ALONE, T[-1] + ALONE))
        other = [j for j in range(a, b) if (j < idx[0] or j > idx[-1]) and abs(s[j] - lev) <= STEP_DB]
        if any(max(_best_shift(w, P, q, j)[0] for q in (idx[0], idx[len(idx) // 2], idx[-1])) >= LIKE for j in other):
            continue
        jump_arr = np.sort(np.abs(np.diff(np.log(g))))[:-1]
        jump = float(jump_arr.max()) if len(jump_arr) else 9.0
        col = _colour(k[idx])
        if jump >= 0.75 or col > COLOUR:
            continue
        out.append(dict(idx=idx, T=T, g=g, s=lev, colour=col, jump=jump))
    return out


def hint(r):
    g, m = r["g"], float(np.median(r["g"]))
    return bool(r["s"] >= 21.0 and r["colour"] <= COLOUR and g.min() >= 30.0 and r["jump"] < 0.75 and m < 200.0 and g[:4].sum() <= (SLOWEST if len(g) > 3 else 640.0) and not (m >= 140.0 and _regular(g)))


def call_kind(r):
    g = r["g"]
    f4 = float(g[:4].sum())
    if not 4 <= len(g) <= 8 or r["s"] < 24.0 or r["colour"] > COLOUR or g.min() < 30.0 or g.max() > 500.0 or r["jump"] >= 0.75:
        return ""
    return "fast" if f4 < FAST else "slower" if f4 < SLOWEST and not (np.median(g) >= 150.0 and _regular(g)) else ""


def echo_window_ms(H):
    x2 = 34000.0 * H
    return min(400.0, float((np.sqrt(x2 + 9.0 * H * H) - np.sqrt(x2 + H * H)) / 1.5))


@njit(fastmath=True)
def _echo_rows(L, at, n, mt, ms, cs, sign):
    R = np.empty((len(at), n))
    for q in range(len(at)):
        w = np.empty(n + WIDE)
        for x in range(n + WIDE):
            k = at[q] + sign * x
            w[x] = 10.0 ** (L[k] / 40.0) if 0 <= k < len(L) else np.nan
        for m in range(len(mt)):
            d = (mt[m] - at[q]) * sign
            if abs(d) <= 18:
                continue
            tail = 123 if ms[m] >= cs - 6.0 else 62
            a, b = (d - 8, d + tail) if sign > 0 else (d - tail, d + 8)
            for x in range(max(0, a), min(n + WIDE, b + 1)):
                w[x] = np.nan
        for x in range(n):
            s = 0.0; c = 0
            for y in range(x, x + WIDE):
                if w[y] == w[y]:
                    s += w[y]; c += 1
            R[q, x] = 10.0 * np.log10(s / c) - cs if c >= 6 else np.nan
    return R


def echo_readability(z, T, lev, H, own_idx=None):
    """Exact T-2994 Rule D clutter, open fraction, loud-echo, and readability check."""
    last_ms = echo_window_ms(H)
    reach = 0.95
    a_step = int(FIRST_ECHO / 1e3 * FB)
    b_step = int(last_ms / 1e3 * FB)
    nsteps = int(reach * FB)
    at = np.array([max(0, i - 3) + int(np.argmax(z["L"][max(0, i - 3) : min(len(z["L"]), i + 4)])) for i in np.round(np.asarray(T) * FB).astype(int)], dtype=np.int64)
    k = (z["t"] > T[0] - reach - 0.1) & (z["t"] < T[-1] + reach + 0.1) & (z["s"] >= lev - 9.0)
    mt = np.round(z["t"][k] * FB).astype(np.int64)
    ms = z["s"][k].astype("f8")

    def _stack(sign):
        R = _echo_rows(z["L"], at, nsteps, mt, ms, float(lev), sign)
        n = np.isfinite(R).sum(0)
        q = np.maximum(1, np.ceil(SHARE * n - 1e-9)).astype(int)
        m = np.take_along_axis(np.sort(R, 0), (q - 1)[None], 0)[0]
        m[n < max(3, np.ceil(0.6 * len(T)))] = np.nan
        return m

    vf = _stack(1)
    vb = _stack(-1)
    win_b = vb[a_step:b_step]
    win_f = vf[a_step:b_step]
    clutter = float(np.nanmax(win_b)) if np.isfinite(win_b).any() else 0.0
    frac_ok = float(np.isfinite(win_f).mean()) if len(win_f) else 0.0

    # Loud echo check (excluding caller's own clicks!)
    t = z["t"]
    own = np.asarray(own_idx, np.int64) if own_idx is not None else np.zeros(0, np.int64)
    other = np.setdiff1d(np.flatnonzero((z["s"] >= lev - STEP_DB) & (t > T[0] - 1.3) & (t < T[-1] + 1.3)), own)
    D = sorted((d, i) for i, u in enumerate(T) for d in (t[other] - u) * 1e3 if FIRST_ECHO <= d <= last_ms)
    best_loud = 0
    for d, _ in D:
        cnt = len({i for e, i in D if d <= e <= d + 2.0 * SAME_ECHO})
        if cnt > best_loud:
            best_loud = cnt
    loud_ok = best_loud >= max(4, int(np.ceil(0.8 * len(T))))
    readable = int((clutter <= -24.0 and frac_ok >= 0.5) or loud_ok)
    return dict(clutter=round(clutter, 2), readable=readable, frac_ok=round(frac_ok, 3))


# --- Surface-departure curves & 1-min echo pieces (leaving.py + after.py exact math) ---
@njit
def delay_ms(x, z, H):
    return (np.sqrt(x * x + (H + z) * (H + z)) - np.sqrt(x * x + (H - z) * (H - z))) / 1.5


@njit
def echo_rows_rawL(L, T, S, t, s, nd, sign):
    """Exact T-2886/T-2994 leaving.py rows(): L is in quarter-dB (0..255), capped at CAP=16 (4 dB)."""
    R = np.full((len(T), nd), np.nan, np.float32)
    lo = 0
    for q in range(len(T)):
        raw = np.full(nd + 30, np.nan)
        for j in range(nd + 30):
            a = int(round(T[q] * FB + sign * j * STEPS - STEPS / 2.0))
            if a >= 0 and a + STEPS <= len(L):
                x = 0.0
                for k in range(STEPS):
                    v = float(L[a + k])
                    x += v if v < CAP else CAP
                raw[j] = x / STEPS
        while lo < len(t) and t[lo] < T[q] - 1.0:
            lo += 1
        m = lo
        while m < len(t) and t[m] < T[q] + 1.0:
            d = (t[m] - T[q]) * sign
            if abs(d) >= 0.0035 and abs(d) <= (nd + 40) * WIDTH and s[m] >= S[q] - NEAR_ECHO_DB:
                k = int(round(d / WIDTH))
                u, v = (k - 2, k + 8) if sign > 0 else (k - 8, k + 2)
                for j in range(max(0, u), min(nd + 30, v)):
                    raw[j] = np.nan
            m += 1
        for j in range(2, nd):
            if raw[j] != raw[j]:
                continue
            b = 0.0; c = 0
            for k in range(max(2, j - 14), j - 3):
                if raw[k] == raw[k]:
                    b += raw[k]; c += 1
            for k in range(j + 6, j + 20):
                if raw[k] == raw[k]:
                    b += raw[k]; c += 1
            if c >= 8:
                R[q, j] = raw[j] - b / c
    return R


@njit
def echo_columns(R, t, nt):
    nd = R.shape[1]
    A = np.zeros((nt, nd), np.float32)
    N = np.zeros((nt, nd), np.float32)
    for q in range(len(t)):
        k = int(t[q] / COLUMN)
        if 0 <= k < nt:
            for d in range(nd):
                r = R[q, d]
                if r == r:
                    A[k, d] += r
                    N[k, d] += 1.0
    return A, N


def echo_table(z, total_s, sign=1):
    t, s = z["t"], z["s"]
    nt, nd = int(total_s / COLUMN), int(FAR_MS / BIN_MS) + 3
    A = np.zeros((nt, nd), np.float32)
    N = np.zeros((nt, nd), np.float32)
    for a in np.arange(0.0, total_s, 300.0):
        q = np.flatnonzero((t >= a) & (t < a + 300.0))
        g = (t > a - 1.2) & (t < a + 301.2)
        if len(q) >= 8:
            R = echo_rows_rawL(z["L"], t[q], s[q], t[g], s[g], nd, sign)
            rms = float(np.sqrt(np.nanmean(R[:, 22:] ** 2)))
            if np.isfinite(rms) and rms > 0:
                B, M = echo_columns(R / rms, t[q], nt)
                A += B; N += M
    return A, N


@njit
def departure_curves(A, N, H):
    nt, nd = A.shape
    K = nt - LONG_COLS + 1
    best = np.full((K, 7), -1e9)
    C = np.full((nt, nd), np.nan, np.float32)
    for k in range(nt):
        for d in range(LOW_BIN, nd - 1):
            m = N[k, d - 1] + N[k, d] + N[k, d + 1]
            if m >= 3:
                v = (A[k, d - 1] + A[k, d] + A[k, d + 1]) / np.sqrt(m)
                C[k, d] = MOST if v > MOST else (-MOST if v < -MOST else v)
    for x in AWAY:
        for v in SINK:
            if delay_ms(x, v * LONG_COLS * COLUMN, H) < REACH_MS:
                continue
            D = np.zeros(LONG_COLS, np.int64)
            for i in range(LONG_COLS):
                D[i] = int(delay_ms(x, v * (i + 0.5) * COLUMN, H) / BIN_MS + 0.5)
            for k in range(K):
                p = np.zeros(4); m = np.zeros(4)
                for i in range(LONG_COLS):
                    d = D[i]
                    if d < LOW_BIN or d + 1 >= nd:
                        continue
                    y = C[k + i, d]
                    if y == y:
                        p[4 * i // LONG_COLS] += y
                        m[4 * i // LONG_COLS] += 1
                if m[2] + m[3] < LONG_COLS // 4:
                    continue
                y = p.sum() / np.sqrt(m.sum())
                if y > best[k, 0]:
                    best[k, 0] = y
                    best[k, 1:5] = p / np.sqrt(np.maximum(m, 1.0))
                    best[k, 5] = x
                    best[k, 6] = v
    return best


def find_departures(A, N, H):
    b = departure_curves(A, N, H)
    ok = (b[:, 0] >= ALL_SCORE) & (b[:, 3] >= MINUTE_SCORE) & (b[:, 4] >= MINUTE_SCORE)
    out = []
    for k in np.argsort(-b[:, 0], kind="stable"):
        if ok[k] and all(abs(int(k) - o[0]) > APART_COLS for o in out):
            out.append((int(k), *[float(v) for v in b[k]]))
    return sorted(out)


@njit
def best_pieces(A, N, ways):
    nt, nd = A.shape
    C = np.full((nt, nd), np.nan, np.float32)
    K = nt - PIECE_COLS + 1
    B = np.full((K, nd), -9.0, np.float32)
    W = np.zeros((K, nd), np.float32)
    for k in range(nt):
        for d in range(LOW_BIN, nd - 1):
            m = N[k, d - 1] + N[k, d] + N[k, d + 1]
            if m >= 3:
                v = (A[k, d - 1] + A[k, d] + A[k, d + 1]) / np.sqrt(m)
                C[k, d] = MOST if v > MOST else (-MOST if v < -MOST else v)
    for k in range(K):
        for d in range(2 * LOW_BIN, nd - 1):
            for v in ways:
                p = 0.0; m = 0
                for i in range(PIECE_COLS):
                    x = int(np.floor(d + v * (i - (PIECE_COLS - 1) / 2.0) * COLUMN / BIN_MS + 0.5))
                    if LOW_BIN <= x < nd - 1 and C[k + i, x] == C[k + i, x]:
                        p += C[k + i, x]; m += 1
                if m >= 8 and p / np.sqrt(m) > B[k, d]:
                    B[k, d] = p / np.sqrt(m); W[k, d] = v
    return B, W


def echo_pieces(A, N):
    B, W = best_pieces(A, N, WAYS)
    k, d = np.nonzero(B >= LEAST_PIECE)
    used = np.zeros(B.shape, bool)
    out = []
    for i in np.argsort(-B[k, d], kind="stable"):
        a, b = int(k[i]), int(d[i])
        if not used[a, b]:
            out.append((a * COLUMN + 30.0, float(W[a, b])))
            used[max(0, a - 5) : a + 6, max(0, b - NEXT_PIECE) : b + NEXT_PIECE + 1] = True
    return np.array(sorted(out), dtype=np.float64).reshape(-1, 2)


def span_harp_aware(file_list, clock_utc, before=BEFORE_S, after=TOTAL_S - BEFORE_S, keep_shapes=False):
    """HARP-rest-aware continuous axis [clock_utc - before, clock_utc + after] across files and pieces.
    Every continuous HARP sector is placed at its true UTC; internal rests & gaps remain zero in L!"""
    a0 = clock_utc - before
    a1 = clock_utc + after
    n = int(round((before + after) * FB)) + 1
    L = np.zeros(n, np.uint8)
    T, S = [np.zeros(0, np.float64)], [np.zeros(0, np.float64)]
    W = [np.zeros((0, LONG_SHAPE), np.int8)] if keep_shapes else None
    used_keys = []

    # Binary search rough file range using filename UTC (allow +/- 4000 s cushion for file duration/clock offset)
    f_ts = np.array([f[3] for f in file_list], dtype=np.float64)
    i0 = max(0, int(np.searchsorted(f_ts, a0 - 4000.0)) - 1)
    i1 = min(len(file_list), int(np.searchsorted(f_ts, a1 + 4000.0)) + 1)

    for key, sz, et, _ in file_list[i0:i1]:
        pcs = pieces(key, sz)
        # Merge adjacent pieces with gap <= 0.5 s into continuous segments (file_start, file_end, utc_start)
        segs = []
        for fs0, u0, dur in pcs:
            if segs and abs(u0 - (segs[-1][2] + (segs[-1][1] - segs[-1][0]))) <= 0.5:
                segs[-1][1] = fs0 + dur
            else:
                segs.append([fs0, fs0 + dur, u0])
        touched = False
        for seg_a, seg_b, seg_u0 in segs:
            seg_u1 = seg_u0 + (seg_b - seg_a)
            if seg_u1 <= a0 or seg_u0 >= a1:
                continue
            touched = True
            ov_a = max(seg_a, seg_a + (a0 - seg_u0))
            ov_b = min(seg_b, seg_a + (a1 - seg_u0))
            for b in np.arange(ov_a, ov_b, 240.0):
                e = min(b + 240.0, ov_b)
                if e - b < 1.0:
                    continue
                x, t0 = sound(key, sz, max(seg_a, b - 1.3), min(seg_b, e + 1.3))
                if len(x) < FS:
                    continue
                z = clicks(x)
                tk = z["t"] + t0
                mask = (tk >= b) & (tk < e)
                utc_offset = seg_u0 - seg_a - a0
                T.append(tk[mask] + utc_offset)
                S.append(z["s"][mask].astype("f8"))
                if keep_shapes:
                    W.append(z["w"][mask])
                j = int(round((b - t0) * FB))
                o = int(round((b + utc_offset) * FB))
                need = int(round((e - b) * FB))
                if o < 0:
                    j += -o; need += o; o = 0
                P = z["L"][j : j + need][: max(0, n - o)]
                if len(P):
                    L[o : o + len(P)] = P
        if touched:
            used_keys.append((key, sz, et))

    t_all = np.concatenate(T)
    s_all = np.concatenate(S)
    order = np.argsort(t_all, kind="mergesort")
    out = dict(L=L, t=t_all[order], s=s_all[order], used_keys=used_keys)
    if keep_shapes:
        out["w"] = np.concatenate(W)[order]
    return out


# --- Secondary diagnostic: voice profile (T-3086 voice.py exact math) ---
def voice_halves(shapes, rate=F4):
    if len(shapes) < 4:
        return None, None
    x = np.asarray(shapes, float)
    k = np.abs(x[:, 24:96]).argmax(1) + 24
    y = np.stack([np.pad(v, (0, V_BEFORE + V_AFTER))[j - V_BEFORE : j + V_AFTER] for v, j in zip(x, k)])
    n = 1024
    m = np.fft.irfft(np.fft.rfft(y, n, axis=1) * np.conj(np.fft.rfft(y[:, :V_PULSE] * V_TAPER, n, axis=1)), n, axis=1)[:, :V_LAGS]
    m = m / np.maximum(np.abs(m[:, :1]), 1e-9)

    def _row(mm):
        e = np.log(uniform_filter1d(np.abs(hilbert(mm.mean(0))), V_SMOOTH) + 1e-3)
        r = np.interp(VOICE_DELAYS, np.arange(V_LAGS) / rate * 1e3, e - uniform_filter1d(e, V_AROUND, mode="nearest"))
        r = np.maximum(r, 0.0)
        r = r - r.mean()
        return r / (np.sqrt((r ** 2).sum()) + 1e-9)

    return _row(m[::2]), _row(m[1::2])


def voice_likeness(o1, e1, o2, e2):
    """Cross-half likeness normalized by geometric mean of self-half likenesses (T-3086 rule C)."""
    if o1 is None or o2 is None:
        return np.nan
    s1 = max(float((o1 * e1).sum()), 0.0)
    s2 = max(float((o2 * e2).sum()), 0.0)
    if s1 <= 0.05 or s2 <= 0.05:
        return np.nan
    cross = 0.5 * (float((o1 * e2).sum()) + float((e1 * o2).sum()))
    return cross / np.sqrt(s1 * s2)
