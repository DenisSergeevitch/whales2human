"""Selection-only overlap audit with merged #6, no refit or sensor-value imputation."""
import argparse, csv, hashlib, itertools
from collections import Counter, defaultdict
from pathlib import Path
import recipient_pace as p
import tempo_forecast as t

arg=argparse.ArgumentParser();arg.add_argument('--dialogues',type=Path,required=True);arg.add_argument('--sensor-root',type=Path);a=arg.parse_args()
assert hashlib.sha256(a.dialogues.read_bytes()).hexdigest()==t.SHA256
selected,_,pairs=t.load(a.dialogues)
ours,_,_,_=t.select(selected,t.disputed_rows(pairs))
keys={(e.cue.row,e.target.row):e.day for e in ours}
assert len(keys)==54
if a.sensor_root:
    assert hashlib.sha256((a.sensor_root/p.DIALOGUES).read_bytes()).hexdigest()==t.SHA256
    calls,sensors,disputed=p.read_inputs(a.sensor_root)
else:
    calls=defaultdict(list)
    included={tag for tags in p.TAGS.values() for tag in p.views(tags)}
    with a.dialogues.open(newline='',encoding='utf-8-sig') as f:
        for row,r in enumerate(csv.DictReader(f),2):
            tag=r['REC'][2:6]
            if tag not in included: continue
            start=round(float(r['TsTo'])*p.SECOND)
            gaps=[round(float(r[f'ICI{k}'])*p.SECOND) for k in range(1,int(r['nClicks']))]
            calls[tag].append(p.Call(row,r['REC'],int(r['Whale']),tuple(itertools.accumulate(gaps,initial=start))))
    disputed={c.row for tags in p.TAGS.values() for tag in p.views(tags) for c in calls[tag]
              if c.role==1 and len(c.times)>=5 and any(d.role==1 and len(d.times)>=5 and p.alike(c,d)
              for other in p.views(tags) if other!=tag for d in calls[other])}
    # Known time-only bounds from #6's exact movement() and RELEASE truncation;
    # no actual motion values are inferred. All eight published no-motion cases
    # are forced by these bounds. Other missing motion would increase that count
    # because the motion gate precedes the repeat gate.
    def time_gate(tag,onset):
        ends=[(onset-lag*p.SECOND)*10//p.SECOND for lag in (1,6)]
        if ends[1]<4 or (tag in p.RELEASE and ends[0]>=10*(p.RELEASE[tag]-30)):
            return None
        return [0,0,0,0]  # unused by selection; never fit a model
    p.movement=time_gate
    sensors={tag:tag for tags in p.TAGS.values() for tag in tags}
results=[]; logs={}; counts={}
for day,tags in p.TAGS.items():
    r,lg=p.select(day,tags[0],calls,sensors,disputed)
    results+=r;logs.update(lg);counts[day]=len(r)
expected={'no-history':545,'wearer-active':310,'short-cue':268,'competing-cue':123,'scored':114,'repeat':86,'ambiguous-history':29,'missing':21,'ambiguous-target':19,'no-motion':8,'short-target':2}
assert Counter(logs.values())==expected and len(disputed)==92
assert list(counts.values())==[3,4,3,57,11,23,13]
other={(r.cue.row,r.target.row) for r in results}
shared=sorted(other&keys.keys())
assert len(other)==114 and len(shared)==31
print('disputed',len(disputed),'gates',Counter(logs.values()),'scored by date',counts)
print('shared',len(shared),'of',len(keys),'and',len(other),'by date',Counter(keys[k] for k in shared))
print('shared cue/target locators:',shared)
