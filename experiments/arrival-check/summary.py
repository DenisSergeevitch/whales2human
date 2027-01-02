"""Count votes by gap and summarize the fixed checks."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from statistics import mean

SHIFTS = (0, -1920, 1920)


def advantage(data, group, face, field="vote"):
    def score(shift):
        cases = defaultdict(list)
        for probe in group:
            cases[probe.case].append(getattr(data[probe][face,shift],field))
        return mean(F(sum(v),len(v)) for v in cases.values())
    q,early,late = map(score,SHIFTS)
    return q - max(0,early,late), q, early, late


def triple(votes):
    c = Counter(votes)
    return "/".join(str(c[v]) for v in (1,-1,0))


def report(data,direction):
    visible = [p for p in data if p.kind=="visible"]
    gaps = [p for p in data if p.kind=="gap"]
    unlisted = [p for p in gaps if not p.listed]
    coda = [p for p in gaps if p.panel=="coda"]
    assert (len(gaps), len(visible), len(unlisted)) == (65,307,18)
    print("Total, positive instrument z")
    for name,sub in (("visible",visible), ("gap",gaps), ("unlisted",unlisted), ("coda",coda)):
        print(name, len(sub), sum(int(direction(p.bearing,p.height)[2]>0) for p in sub))
    # Diagnostic after scoring: distinguish a change of side from a change of elevation.
    up = direction(90,90)
    def straddles(p):
        u = direction(p.bearing,p.height)
        w = u.copy()
        w[2] *= -1
        return up@u > 0 and up@w < 0
    for name,scope in (("gap",gaps),("unlisted",unlisted)):
        rows = [p for p in scope if straddles(p)]
        print("Above vs below horizontal",name,len(rows),triple(data[p][0,0].vote for p in rows))
    ncase = len({p.case for p in gaps})
    dates,files = sorted({p.day for p in gaps}),sorted({p.file for p in gaps})
    print("Supported gaps, absent, dates, files", ncase,40-ncase,len(dates),len(files))
    print("Votes = earlier direction / mirror / tie. Order of controls: q, early, late")
    for k in range(4):
        print("\nWithheld", k+1)
        def count(sub, shift=0, field="vote"):
            return triple(getattr(data[p][k,shift],field) for p in sub)
        for name,sub in (("visible",visible), ("gap",gaps), ("unlisted",unlisted), ("coda",coda)):
            shifts = (0,) if name=="visible" else SHIFTS
            print(name, *(count(sub,d) for d in shifts), "below .5 sample",
                  sum(int(data[p][k,0].lag < .5) for p in sub))
        wins = [p for p in visible if data[p][k,0].vote==1]
        retained = sum(data[p][k,0].earlier==data[p][k,0].later==1 for p in wins)
        print("visible adjacent retention", retained, "of",len(wins))
        for a in ("vote","earlier","later","signed"):
            vals = advantage(data,gaps,k,a)
            print(a,"visible, gap, advantage, q, early, late",count(visible,0,a),
                  count(gaps,0,a), *(f"{float(v):+.6f}" for v in vals))
        for day in dates:
            sub = [p for p in gaps if p.day==day]
            print(day,len({p.case for p in sub}),"gaps",*(count(sub,d) for d in SHIFTS),
                  "advantage",f"{float(advantage(data,sub,k)[0]):+.6f}")
        min_adv = []
        for name,values in (("day",dates),("file",files)):
            leave = [advantage(data,[p for p in gaps if getattr(p,name)!=x],k)[0] for x in values]
            print("Omit",name,"range",f"{float(min(leave)):+.6f}",f"{float(max(leave)):+.6f}")
            min_adv.append(min(leave))
        if k==0:
            enough = (len(gaps)>=30 and ncase>=10 and len(dates)>=5 and len(visible)>=100
                      and 10*len(wins)>=7*len(visible))
            passed = advantage(data,gaps,0)[0]>=F(15,100) and min(min_adv)>0
            print("Mast verdict", ("PASS" if passed else "FAIL") if enough else "INCONCLUSIVE")

    print("\nAll four wins and within 16 samples / all four wins / probes")
    for name,sub in (("visible",visible), ("gap",gaps), ("unlisted",unlisted), ("coda",coda)):
        for d in ((0,) if name=="visible" else SHIFTS):
            rows = [[data[p][k,d] for k in range(4)] for p in sub]
            four = [row for row in rows if all(s.vote==1 for s in row)]
            spans = [max(s.peak for s in row)-min(s.peak for s in row) for row in four]
            print(name,d,sum(v<=16 for v in spans),len(four),len(rows))
    print("Probe, case, withheld, peak-q, separation, signed correlations, earlier/nominal/later votes")
    for p in gaps:
        if p.index in (168,220) or p.panel=="coda":
            for k in range(4):
                r = data[p][k,0]
                print(p.index,p.case,k+1,r.peak-p.time,f"{r.lag:.4f}",f"{r.a:.4f}",f"{r.b:.4f}",
                      r.earlier,r.vote,r.later)
    # Include all peaks and votes for a comparison with the independent replay.
    combined = []
    for k in range(4):
        for p in data:
            for d in ((0,) if p.kind=="visible" else SHIFTS):
                r = data[p][k,d]
                combined.append(f"{p.index},{d},{r.peak},{r.earlier},{r.vote},{r.later},{r.signed}\n")
        if not k:
            print("Mast rows",len(combined),"SHA-256",sha256("".join(combined).encode()).hexdigest())
    print("All rows",len(combined),"SHA-256",sha256("".join(combined).encode()).hexdigest())
