"""Call times of animals whose way of calling is known. Structure only, no scoring here.

Every reader returns a list of groups: dict(name, voices={label: [(start, end), ...]}), in seconds.
Labels are plain numbers; names of people or animals never leave this file.
"""
import collections, csv, hashlib, io, os, re, statistics as st, sys, zipfile
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mat5

FILES = {}
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "input.sha256")) \
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "input.sha256")) else []:
    h, name = line.split(None, 1)
    FILES[name.strip()] = h


def raw(root, rel):
    b = open(os.path.join(root, rel), "rb").read()
    if hashlib.sha256(b).hexdigest() != FILES[rel]:
        sys.exit("unexpected input: " + rel)
    return b


def pack(root, rel):
    return zipfile.ZipFile(io.BytesIO(raw(root, rel)))


def tidy(calls, join=0.0):
    """Sort one caller's calls; calls that touch or lie less than `join` apart become one."""
    out = []
    for s, e in sorted(calls):
        if out and s - out[-1][1] < join or out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [tuple(x) for x in out]


# ---------------------------------------------------------------- marmosets

FPS = 41.3302    # frames per second, metadata/fps.txt of the archive


def marmoset_rooms(root):
    """Two marmosets that hear but do not see each other. Each animal is used in one session."""
    z = pack(root, "marmoset-model-11505713/data.zip")
    pre, ses = "vocal_turn_taking_data/two_monkey/", []
    for n in sorted(z.namelist()):
        if n.startswith(pre) and n.endswith("/call_data_v2.mat"):
            a, b = n[len(pre):].lower().split("/")[0].split("_")[:2]
            cells = next(v for k, v in mat5.load(z.read(n)).items() if "call" in k)["cells"]
            v = []
            for c in cells:
                x = c["x"] if isinstance(c, dict) else []
                k = len(x) // 2
                x = [t / FPS for t in x]
                v.append(tidy(zip(x[:k], x[k:])))
            ses.append((a, b, v))
    note = {"sessions": len(ses), "calls": sum(len(x) for *_, v in ses for x in v),
            "sessions with 10 calls from both": sum(min(map(len, v)) >= 10 for *_, v in ses)}
    used, out = set(), []
    for a, b, v in sorted(ses, key=lambda s: (-min(map(len, s[2])), s[0], s[1])):
        if min(map(len, v)) >= 10 and not used & {a, b}:
            used |= {a, b}
            out.append(dict(name=f"rooms {len(out) + 1}", voices=dict(enumerate(v))))
    return out, note


def marmoset_pairs(root):
    """Ten pairs of cage mates with a recorder on each animal, together in the home cage."""
    z = pack(root, "marmoset-pairs-osf-pswqd/annotations.zip")
    d = mat5.load(z.read("annotations.mat"))["dataset"]["items"][:10]
    out = []
    for i, p in enumerate(d):
        v = {k: tidy(zip(p[f"animal{k}_ts"]["x"], p[f"animal{k}_tstp"]["x"])) for k in (1, 2)}
        out.append(dict(name=f"cage {i + 1}", voices=v))
    return out, {"calls of the two": sum(len(x) for g in out for x in g["voices"].values())}


# ---------------------------------------------------------------- people

AMI = "AMI/ami_public_manual_1.6.2.zip"


def people(root, what):
    """AMI meetings ES, IS, TS: 35 groups of four, nobody in two groups. what: talk or laugh."""
    z = pack(root, AMI)
    who = {}
    for m in ET.fromstring(z.read("corpusResources/meetings.xml")):
        for sp in m:
            if sp.tag.endswith("speaker"):
                who[m.get("observation"), sp.get("nxt_agent")] = sp.get("global_name")
    note, groups = collections.Counter(), collections.defaultdict(lambda: collections.defaultdict(dict))
    for f in sorted(z.namelist()):
        q = re.match(r"words/((?:ES|IS|TS)\d{4})(\w)\.(\w)\.words\.xml$", f)
        if not q:
            continue
        g, m, a = q.groups()
        calls = []
        for w in ET.fromstring(z.read(f)):
            laugh = w.tag == "vocalsound" and w.get("type") == "laugh"
            word = w.tag == "w" and w.get("punc") != "true" and re.search(r"\w", w.text or "")
            if not (laugh if what == "laugh" else word):
                continue
            s, e = w.get("starttime"), w.get("endtime")
            if s is None or e is None or float(e) < float(s) or laugh and float(e) == float(s):
                note["without a length, left out"] += 1
                continue
            calls.append((float(s), float(e)))
        groups[g][m][who[g + m, a]] = tidy(calls, 0.5)
    out = []
    for g in sorted(groups):
        # the meetings of a group follow each other on one axis, 10,000 s apart
        v = collections.defaultdict(list)
        for k, m in enumerate(sorted(groups[g])):
            for p, c in groups[g][m].items():
                v[p] += [(s + 1e4 * k, e + 1e4 * k) for s, e in c]
        out.append(dict(name=g, voices={i: v[p] for i, p in enumerate(sorted(v))}))
    names = [p for g in groups for p in {q for m in groups[g].values() for q in m}]
    note["people in two groups"] = len(names) - len(set(names))
    note["calls"] = sum(len(x) for g in out for x in g["voices"].values())
    return out, dict(note)


# ---------------------------------------------------------------- bushcrickets

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def sheet(root, rel):
    """First worksheet as {row: {column letters: text}}."""
    z = pack(root, rel)
    ss = [("".join(t.text or "" for t in s.iter(NS + "t")))
          for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    out = {}
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
        d = {}
        for c in r:
            v = c.find(NS + "v")
            if v is not None and v.text is not None:
                d[re.match("[A-Z]+", c.get("r")).group()] = ss[int(v.text)] if c.get("t") == "s" else v.text
        out[int(r.get("r"))] = d
    return out


def number(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def letters(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def bushcrickets(root):
    """Four males in a chorus. Their start times are rebuilt from two tables of one archive: each
    male's own chirp periods and his delay behind the first male of each joint chirp."""
    base = "bushcricket-4986196/"
    per, lag = sheet(root, base + "Chorus_vs_Solo_Chirp_period.xlsx"), sheet(root, base + "Mean_time_lag_in_a_chorus.xlsx")
    full = sheet(root, base + "DeltaT_vs_rmsAmplitude_.xlsx")
    length = st.median(number(full[i][c]) for i in full for c in ("I", "O", "U", "AA")
                       if i > 4 and number(full[i].get(c)))
    periods = {}
    for k in range(3, 80, 4):
        name = per[4].get(letters(k)) or per[4].get(letters(k - 1))
        if name:
            first = k if letters(k) in per[4] else k - 1
            m = re.search(r"(\d\d)(\d\d)(\d\d)$", name)
            periods["_".join(m.groups())] = [
                [number(per[i][letters(first + j)]) for i in sorted(per)
                 if i > 4 and number(per[i].get(letters(first + j))) is not None] for j in range(4)]
    delays, cur = collections.OrderedDict(), None
    for i in sorted(lag):
        if i > 3:
            cur = lag[i].get("D", cur)
            x = [number(lag[i].get(c)) for c in "EFGH"]
            if None not in x:
                delays.setdefault(cur, []).append(x)
    out, note, bad = [], {"choruses with delays": len(delays), "chirp length s": length}, []
    for name, d in delays.items():
        p = periods.get(name)
        if not p or min(map(len, p)) < len(d) - 1:
            bad.append(name + " no matching periods")
            continue
        t = [[d[0][j]] for j in range(4)]
        for r in range(len(d) - 1):
            for j in range(4):
                t[j].append(t[j][-1] + p[j][r])
        off = max(abs(t[j][r] - min(t[k][r] for k in range(4)) - d[r][j]) for r in range(len(d)) for j in range(4))
        if off > 0.005:
            bad.append(f"{name} tables disagree by {off:.3f} s")
            continue
        out.append(dict(name=name, voices={j: [(s, s + length) for s in t[j]] for j in range(4)}))
    note["left out"] = bad
    # the one chorus whose positions are given outright
    real = [[number(full[i].get(c)) for i in sorted(full) if i > 4 and i < 98 and number(full[i].get(c))] for c in ("G", "M", "S", "Y")]
    mine = next((g for g in out if g["name"] == "15_12_11"), None)
    if mine:
        z0 = min(x[0] for x in real)
        note["rebuilt against listed positions, chorus 15_12_11, largest error s"] = round(max(
            abs(a - z0 - b[0]) for j in range(4) for a, b in zip(real[j], mine["voices"][j])), 4)
    return out, note


# ---------------------------------------------------------------- tree frogs

FROGS = {"f21947826": "Dataset1_26th_May_2008", "f21947820": "Dataset2_16th_June_2008",
         "f21947823": "Dataset3_17th_June_2008", "f21947832": "Dataset4_29th_May_2009"}
FROG_CALL = 0.1    # s, assumed: the archive lists starts only


def frogs(root):
    out = []
    for f, d in FROGS.items():
        z = pack(root, "treefrog-rsos191693/" + f)
        v = {}
        for k in (1, 2, 3):
            s = sorted({float(x) for x in z.read(f"{d}/CallTiming_Frog{k}.dat").split()})
            v[k] = tidy([(x, x + FROG_CALL) for x in s])
        out.append(dict(name=d.split("_")[0], voices=v))
    return out, {"calls": sum(len(x) for g in out for x in g["voices"].values())}


KINDS = collections.OrderedDict([
    ("marmosets apart", (marmoset_rooms, "turns")),
    ("marmosets in one cage", (marmoset_pairs, "turns")),
    ("people talking", (lambda r: people(r, "talk"), "turns")),
    ("people laughing", (lambda r: people(r, "laugh"), "together")),
    ("bushcrickets", (bushcrickets, "together")),
    ("tree frogs", (frogs, "alternating chorus")),
])
