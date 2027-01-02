"""Cross-check using published pressure excursions independently of posture."""
import json
from pathlib import Path
import sys
import hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import phase


def main():
    for line in (phase.ROOT/"inputs.sha256").read_text().splitlines():
        digest,name=line.split()
        assert hashlib.sha256((phase.DATA/name).read_bytes()).hexdigest()==digest
    periods={}
    table=phase.build()
    for k,tag in zip("ABC",phase.TAGS):
        periods[k]=[]
        for r in phase.read("dives.csv"):
            if r["tag"]!=tag: continue
            start,end,deep=[int(r[f]) for f in ("start_s","end_s","max_depth_m")]
            assert deep!=200 and start in table[k] and end-1 in table[k]
            if deep>=200:
                if periods[k]: assert start>periods[k][-1][1]
                periods[k].append((start,end))
    event={}
    for key,(lo,hi) in phase.timing().items():
        dives=periods[key[0]]
        (a,b),=[(a,b) for a,b in dives if a<=lo and hi<b]
        nxt=min(s for s,e in dives if s>=b)
        event[key]=dict(start=a,end=b,since_start=[float(lo-a),float(hi-a)],
                        until_end=[float(b-hi),float(b-lo)],next_start=nxt,
                        until_next=[float(nxt-hi),float(nxt-lo)],
                        nearby=[s for s,e in dives if lo-120<=s<=hi+120])
        print(key,event[key])
    # Use a binary deep-in-progress state so the same control routine
    # returns only excursion starts and never an intra-dive phase change.
    deep={k:{i:("other",) for i in v} for k,v in table.items()}
    for k,intervals in periods.items():
        for a,b in intervals:
            for t in range(a,b): deep[k][t]=("descent",)
    checks=phase.controls(deep,0,event["A"]["start"])
    last_b=periods["B"][-1][0]
    kept=[r for r in checks if r[1]=="eligible" and r[0]-1438+120<last_b]
    print("Other pressure departures",checks)
    print("Excluding final B dive",kept)
    data=dict(event=event,controls=checks,exclude_final_B=kept)
    (phase.ROOT/"pressure.json").write_text(json.dumps(data,indent=2)+"\n")


if __name__=="__main__":
    main()
