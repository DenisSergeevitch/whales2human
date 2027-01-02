"""Second count for plan.md. Shares no code with marmosets.py, tables.py or T-2637. NumPy and SciPy.
Counts the pairs again, compares like with like in boxes, and shuffles inside the boxes.
    python3 -I experiments/marmoset-call-again/check.py DATA --count     # types not shown
    python3 -I experiments/marmoset-call-again/check.py DATA             # after the score
"""
import random
import re
import sys
import zipfile
from collections import defaultdict
from io import BytesIO

from scipy.io import loadmat

CODES = "BLA Male_2 PIR Male_5 OLI Female_8 GRA Female_3 LIN Female_6 LEI Female_5 VER Male_9 SPO Female_9 REY Male_6 EST Female_2 HAN Male_3 NAL Female_10 SCA Male_7 SIM Male_8 ANA Male_1 LUK Male_4 MON Female_7".split()
CODES = dict(zip(CODES[::2], CODES[1::2]))


def pairs(calls, me, box):
    """calls: (start, end, who, kind). Yields box, answered, same."""
    calls = sorted(calls)
    mine = [c for c in calls if c[2] == me]
    for a, b in zip(mine, mine[1:]):
        gap = b[0] - a[1]
        if not 0 < gap <= 30:
            continue
        reach, broken = a[1], False          # 60 s of silence cannot fit into a gap of 30 s; kept as a check
        for c in calls:
            if a[0] < c[0] <= b[0]:
                broken |= c[0] - reach > 60
                reach = max(reach, c[1])
        assert not broken
        heard = any(c[2] != me and a[0] + .15 < c[0] < b[0] - .15 for c in calls)
        yield box, a[3], sum(gap > g for g in (1.5, 2.5, 3.5, 5, 8, 14)), heard, a[3] == b[3]


def wild(path):
    z = zipfile.ZipFile(path)
    s = z.read("xl/sharedStrings.xml").decode()
    s = ["".join(re.findall(r"<t[^>]*>([^<]*)</t>", x)) for x in re.findall(r"<si>(.*?)</si>", s, re.S)]
    rec, names = defaultdict(list), None
    for row in re.findall(r"<row .*?</row>", z.read("xl/worksheets/sheet1.xml").decode(), re.S):
        d = {}
        for col, attr, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)><v>([^<]*)</v>', row):
            d[col] = s[int(v)] if 't="s"' in attr else v
        if names is None:
            names = {v: k for k, v in d.items()}
            continue
        g = lambda n: d[names[n]]
        rec[g("File")].append((int(g("Begin_Time")) / 1e3, int(g("End_Time")) / 1e3, g("ID").strip(), g("Vocalization")))
    for f, v in rec.items():
        who = {CODES[c] for c in re.findall("[A-Z]{3}", f) if c in CODES}
        if len(who) == 1:
            yield from pairs(v, who.pop(), f)


def cage(path):
    d = loadmat(BytesIO(zipfile.ZipFile(path).read("annotations.mat")), squeeze_me=False)["dataset"]
    for i in range(d.shape[0]):
        for k in range(d.shape[1]):
            v = []
            for a in "12":
                t, e = d[i, k][f"animal{a}_ts"].ravel(), d[i, k][f"animal{a}_tstp"].ravel()
                kinds = [str(x.ravel()[0]) if x.size else "" for x in d[i, k][f"animal{a}_type"].ravel()]
                assert len(t) == len(e) == len(kinds)
                v += [(float(x), float(y), a, z) for x, y, z in zip(t, e, kinds)]
            for a in "12":
                yield from ((f"{i + 1}|{k}|{a}", *p[1:]) for p in pairs(v, a, ""))


def compare(rows, silence):
    box = defaultdict(lambda: ([], []))
    for b, kind, gap, heard, same in rows:
        box[(b, kind, gap) if silence else (b, kind)][heard].append(same)
    box = [b for b in box.values() if b[0] and b[1]]

    def effect(bs):
        w = [len(q) * len(h) / (len(q) + len(h)) for q, h in bs]
        return sum(x * (sum(q) / len(q) - sum(h) / len(h)) for x, (q, h) in zip(w, bs)) / sum(w)
    real, rnd, far = effect(box), random.Random(1), 0
    for _ in range(1000):
        fake = []
        for q, h in box:
            z = q + h
            rnd.shuffle(z)
            fake.append((z[:len(q)], z[len(q):]))
        far += abs(effect(fake)) >= abs(real) - 1e-12
    return f"{100 * real:+.1f} points, p {(1 + far) / 1001:.3f}, {sum(len(q) + len(h) for q, h in box)} pairs in {len(box)} boxes"


for name, rows in (("wild", list(wild(sys.argv[1] + "/marmoset-hallmarks-2026/Data_Hallmarks.xlsx"))),
                   ("cage", list(cage(sys.argv[1] + "/marmoset-pairs-osf-pswqd/annotations.zip")))):
    q, h = [r[4] for r in rows if not r[3]], [r[4] for r in rows if r[3]]
    print(f"{name}: {len(rows)} pairs, {len(q)} unanswered, {len(h)} answered")
    if "--count" not in sys.argv:
        print(f"  same type: unanswered {sum(q)}/{len(q)}, answered {sum(h)}/{len(h)}")
        print("  boxes of recording and first call           ", compare(rows, False))
        print("  boxes of recording, first call and silence  ", compare(rows, True))
