"""T-3048. Independent Decimal reconstruction directly from S19A, S01 and T-1632."""
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys

getcontext().prec = 60
FORK = 5151
MS = D(".001")
Row = namedtuple("Row", "t line role slot key clicks complete")
Case = namedtuple("Case", "day owner x b third k age gap block off shared")


def read(path, digest, lf=False):
    src = path.read_bytes()
    assert sha256(src.replace(b"\r\n", b"\n") if lf else src).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def blocks(root):
    raw = read(root/"S19A"/"dswp-2014-2016-retagged-maor-2025.csv",
               "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    dates = read(root/"S01"/"DominicaCodas.csv",
                 "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    bounds = read(Path("experiments/behaviour-labels/deployments.csv"),
                  "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    spans = {r["tag"]: (D(r["on_whale_s"]), D(r["off_whale_s"])) for r in bounds}
    labels = {r["codaNUM2018"]: r["Date"].replace("/", "-") for r in dates}
    votes, owners, timeline = defaultdict(Counter), defaultdict(set), defaultdict(list)
    for i, r in enumerate(raw, 2):
        tag, t = r["Tag"], D(r["TsTo"])
        role, n = int(D(r["Focal"] or -1)), int(r["nClicks"])
        k = r["codaNUM2018"].removesuffix(".0")
        if k in labels:
            votes[tag][labels[k]] += 1
        if role == 1:
            owners[tag].add(int(r["IDN"]))
        seq = [t]
        for j in range(1, min(41, n)):
            g = D(r[f"ICI{j}"] or 0)
            if g <= 0:
                break
            seq.append(seq[-1]+g)
        block = tag, r["REC"], int(r["Bout"])
        timeline[tag].append(Row(t, i, role, int(r["Whale"]), block, seq, len(seq) == n <= 40))
    for tag, rr in sorted(timeline.items()):
        if len(owners[tag]) != 1 or owners[tag] & {0, 9999}:
            continue
        day = max(votes[tag], key=votes[tag].get)
        start, stop = spans["sw"+day[-2:]+"_"+tag[2:]]
        times = Counter(r.t for r in rr)
        by = defaultdict(list)
        for r in sorted(rr):
            by[r.key].append(r)
        for block in by.values():
            yield day, next(iter(owners[tag])), block, start, stop, times


def decisions(source, span=7, either=False, shift=0):
    for day, who, block, on, off, times in source:
        for x in block:
            t = x.t
            if x.role or times[t] != 1 or t-span < on or t+4 >= off:
                continue
            prior = [r for r in block if r.t < t]
            seen = {r.slot for r in prior if r.role == 0}
            if len(seen) != 1 or any(r.role < 0 for r in prior):
                continue
            past = [r for r in prior if t-span < r.t]
            if {r.role for r in past} != {0, 1} or past[-1].t == past[-2].t:
                continue
            if not either and not past[-1].role:
                continue
            b = max(r for r in past if r.role == 1)
            ticks = [v for v in b.clicks if v < t+MS*shift]
            if not ticks:
                continue
            shared = any(abs(a-j) <= MS for r in past for a in r.clicks for j in x.clicks)
            yield Case(day, who, x, b, x.slot not in seen, len(ticks),
                       t-b.t, t+MS*shift-ticks[-1], block, off, shared)


def outcomes(c, h=4, end=False):
    t = c.x.t
    start = max(t, c.b.clicks[-1]) if end else t
    if end and (not c.b.complete or any(t < r.t <= start and r.role for r in c.block)):
        return None
    if start+h >= c.off:
        return None
    after = [r for r in c.block if start < r.t <= start+h]
    events = [(r.t, r.role) for r in after if r.role != 0]
    if events:
        hit, role = min(events)
        if role < 0:
            return None
        z = after[0].role == 1 and sum(r.t == hit for r in after) == 1
        return 1, int(z), F(hit-start)
    if any(start+h < r.t <= start+h+30 for r in c.block):
        return 0, 0, F(h)


def candidates(c, cohort, rule="kag", factor=D(1)):
    for r in cohort:
        if r.third or c.x.key[0] != r.x.key[0]:
            continue
        if "k" in rule and c.k != r.k:
            continue
        if "a" in rule and abs(c.age-r.age) > 250*MS*factor:
            continue
        if "g" in rule and abs(c.gap-r.gap) > 100*MS*factor:
            continue
        yield r


def display(v):
    return "-" if v is None else f"{float(v):+.8f}"


def effect(pairs, h=4, end=False, pos=0, fill=None):
    days = defaultdict(list)
    def value(c):
        y = outcomes(c, h, end)
        if y is not None:
            return F(y[pos])
        if fill is not None:
            return F(fill if c.third else 1-fill)
    cnt, n = 0, 0
    for c, controls in pairs:
        e = value(c)
        donors = [v for r in controls if (v := value(r)) is not None]
        if e is not None and donors:
            days[c.day].append(e-mean(donors))
            cnt += 1
            n += len(donors)
    return (len(days), cnt, n, mean(map(mean, days.values())) if days else None)


def show(label, pairs):
    days, n, m, score = effect(pairs)
    z = effect(pairs, pos=1)[3]
    print(label, len(pairs), sum(bool(rr) for _, rr in pairs),
          len({r.x.line for _, rr in pairs for r in rr}), days, n, m,
          display(score), display(z))


def main(root):
    source = list(blocks(root))
    print("label C supported-C unique-R days-scored C-scored R-uses-scored Y Z")
    for span in (7, 15, 30):
        for either in (False, True):
            seq = list(decisions(source, span, either))
            pairs = [(c, list(candidates(c, seq))) for c in seq if c.third]
            stem = f"h{span}-"+("either" if either else "B")
            for scope in ("block", "tag"):
                ps = [(c, [r for r in rs if scope == "tag" or r.x.key == c.x.key])
                      for c, rs in pairs]
                show(stem+"-"+scope, ps)
                show(stem+"-"+scope+"-FORK", [(c, rs) for c, rs in ps if c.owner == FORK])
    seq = list(decisions(source))
    print("C R", sum(c.third for c in seq), sum(not c.third for c in seq))
    for rule in ("none", "k", "a", "ka", "kag"):
        pairs = [(c, list(candidates(c, seq, rule))) for c in seq if c.third]
        show("block-"+rule, [(c, [r for r in rs if r.x.key == c.x.key]) for c, rs in pairs])
        show("tag-"+rule, pairs)
    for shift in (-1, 1):
        other = list(decisions(source, shift=shift))
        p = [(c, list(candidates(c, other))) for c in other if c.third]
        show("shift"+str(shift), p)
        show("shift"+str(shift)+"-FORK", [(c, rs) for c, rs in p if c.owner == FORK])
    show("no-share", [(c, [r for r in rs if not r.shared]) for c, rs in pairs if not c.shared])
    for name, sub in [("all", pairs), ("FORK", [(c, rs) for c, rs in pairs if c.owner == FORK])]:
        fixed = [(c, list(candidates(c, seq, ""))) for c, rr in sub
                 if outcomes(c) and any(outcomes(r) for r in rr)]
        show(name+" same-C/all-R", fixed)
        for d in sorted({c.day for c, rs in sub if rs}):
            show(name+" omit-"+d, [(c, rs) for c, rs in sub if c.day != d])
        print(name, "Y lower upper", *(display(effect(sub, fill=f)[3]) for f in (0, 1)))
        for day in sorted({c.day for c, rs in sub if rs}):
            picks = [(c, rs) for c, rs in sub if c.day == day]
            show(name+" "+day, picks)
            print(name, day, "known (Y,Z) C and R",
                  sorted(Counter(outcomes(c)[:2] for c, rs in picks if rs and outcomes(c)).items()),
                  sorted(Counter(outcomes(r)[:2] for c, rs in picks for r in rs if outcomes(r)).items()))
        for label, h, end, pos in [("Y2", 2, False, 0), ("Y6", 6, False, 0), ("Y8", 8, False, 0),
                                   ("wait12", 12, False, 2), ("end4", 4, True, 0), ("endZ", 4, True, 1)]:
            days, n, m, delta = effect(sub, h, end, pos)
            print(name, label, "days C R effect", days, n, m, display(delta))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
