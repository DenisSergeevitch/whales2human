"""Necessary three-tag coverage, never a movement or recipient score."""
import csv, hashlib, json, math, re, sys
from pathlib import Path
from collections import defaultdict, Counter
import runpy
from types import SimpleNamespace
cases=SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("cases.py"))))

PINS = {
    "deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    "next_click.py": "d2da983c70e441029dc44471fbaa7e294741679bddf6a72fcdc3ab345c698b42",
    "clocks.txt": "cc5e4129b3241ace7216d4f4ab629faf0b425696db3bd4a939c09f98550c0f02",
    "s19a.csv": cases.SHA,
}
def main(root):
    root=Path(root)
    for name,pin in PINS.items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==pin,name
    offsets={"sw15_078a":0., "sw15_078b":1224.22,"sw15_078c":2466.84}
    skip=16346.25
    code=(root/"next_click.py").read_text()
    assert '("sw15_078a", "sw15_078b"): 1224.22' in code
    assert '("sw15_078a", "sw15_078c"): 2466.84' in code
    assert f"SKIP = {skip}" in code
    groups=defaultdict(list)
    with (root/"deployments.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            groups[r["tag"][:-1]].append(r)
    trios={g:[r["tag"] for r in rs] for g,rs in groups.items() if len(rs)>=3}
    assert set(trios)=={"sw15_061","sw15_078","sw15_090"}
    ids={}
    fits={}
    for line in (root/"clocks.txt").read_text().splitlines():
        p=line.split()
        if len(p)>4 and re.fullmatch(r"sw078[abc]",p[1]):
            k="sw15_"+p[1][2:];ids[k]=int(p[2]);fits[k]=int(p[4])
    assert len(set(ids.values()))==3
    windows={}
    for r in groups["sw15_078"]:
        tag=r["tag"];shift=offsets[tag]
        stop=min(float(r["off_whale_s"]),skip if tag.endswith("c") else math.inf)
        windows[tag]=[float(r["on_whale_s"])+shift,stop+shift]
    low=max(a for a,b in windows.values());high=min(b for a,b in windows.values())
    tags={k:"sw"+k[-4:] for k in offsets}; reverse={v:k for k,v in tags.items()}
    counters={k:Counter() for k in tags}
    declared_ids=defaultdict(set)
    focal_ids=defaultdict(set)
    marks=defaultdict(list)
    with (root/"s19a.csv").open(newline="") as f:
        for i,r in enumerate(csv.DictReader(f)):
            if r["Tag"] not in reverse:continue
            k=reverse[r["Tag"]];r["_id"]=i
            declared_ids[k].add(r["IDN"])
            focal=r["Focal"]=="1.0" and r["Whale"]=="1"
            counters[k]["source_rows"]+=1
            if focal:
                counters[k]["raw_focal"]+=1
                focal_ids[k].add(r["IDN"])
            if not r["REC"] or not r["Bout"]:continue
            a=cases.valid(r)
            if a is None:continue
            if a["f"]==1:counters[k]["valid_focal"]+=1
            marks[k,r["REC"],r["Bout"]].append(a)
    eligible={m:defaultdict(list) for m in (0,60,120)}
    focal_only={m:defaultdict(list) for m in (0,60,120)}
    for (tag,rec,bout),rows in sorted(marks.items()):
        rows.sort(key=lambda x:(x["t"],x["id"]))
        bad=set()
        for i,a in enumerate(rows):
            for b in rows[i+1:]:
                if b["t"]>=a["end"]+.05:break
                bad.update((a["id"],b["id"]))
        for a in rows:
            if a["f"]!=1 or a["id"] in bad:continue
            counters[tag]["clean_focal"]+=1
            start=a["t"]+offsets[tag];end=a["end"]+offsets[tag]
            for m in eligible:
                if low+m+60<=start and end<=high-m-60:
                    if declared_ids[tag]=={str(ids[tag])}:eligible[m][tag].append(math.floor(end/300))
                    if focal_ids[tag]=={str(ids[tag])}:focal_only[m][tag].append(math.floor(end/300))
    report={"groups":trios,"unresolved":["sw15_061","sw15_090"],
      "potential_date_ceiling":len(trios),"nominal_date_ceiling":1,
      "offsets":offsets,"windows":windows,"common":[low,high],
      "common_seconds":round(high-low,6),"camera_fits":fits,
      "photo_ids":ids,"annotation_ids":{k:sorted(declared_ids[k]) for k in tags},
      "focal_ids":{k:sorted(focal_ids[k]) for k in tags},
      "counts":{k:{f:counters[k][f] for f in ("source_rows","raw_focal","valid_focal","clean_focal")} for k in tags},
      "eligible":{},"scores":0}
    for margin,arr in eligible.items():
        bins={b for a in arr.values() for b in a}
        n=sum(len(v) for v in arr.values())
        report["eligible"][str(margin)]={"anchors":{k:len(arr[k]) for k in tags},"total":n,
                                        "bins":len(bins),"dates":int(n>0)}
    report["post_count_focal_id_sensitivity"]={}
    for margin,arr in focal_only.items():
        bins={b for a in arr.values() for b in a};n=sum(len(v) for v in arr.values())
        report["post_count_focal_id_sensitivity"][str(margin)]={"anchors":{k:len(arr[k]) for k in tags},"total":n,"bins":len(bins),"dates":int(n>0)}
    print(json.dumps(report,indent=2,sort_keys=True))
if __name__=="__main__":main(sys.argv[1])
