"""Count necessary roster support. No fitted clocks or predictions."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
P = runpy.run_path(str(ROOT/"tag-names"/"second.py"))
DEPLOY = ROOT/"behaviour-labels"/"deployments.csv"


def main(photo, s19):
    for path,pin in [(photo,"10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"),
                     (s19,"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
                     (DEPLOY,"a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")]:
        assert sha256(path.read_bytes()).hexdigest()==pin
    with DEPLOY.open() as stream:
        tags = {r["tag"]:P["day_of"](r["tag"]) for r in csv.DictReader(stream)
                if P["day_of"](r["tag"]) in P["DAYS"]}
    assert set(tags.values())==P["DAYS"]
    votes = defaultdict(Counter)
    with s19.open(encoding="utf-8-sig") as stream:
        for r in csv.DictReader(stream):
            if float(r["Focal"] or 0):
                votes[r["Tag"][2:]][str(int(float(r["IDN"])))] += 1
    book = openpyxl.load_workbook(photo,read_only=True,data_only=True)
    records = book.worksheets[0].values
    head = next(records)
    seen, dives = defaultdict(set),defaultdict(lambda:defaultdict(list))
    for row in records:
        r = dict(zip(head,row))
        t = r["DateTime"]
        day = t.year,t.timetuple().tm_yday
        if day not in P["DAYS"] or r["IDN"] in (None,0,"0"):
            continue
        name = str(r["IDN"])
        seen[day].add(name)
        if str(r["Part"] or "").strip().upper() in P["DIVE"]:
            dives[day][name].append(t.hour*3600+t.minute*60+t.second)
    book.close()
    adequate = defaultdict(set)
    for day, animals in dives.items():
        for name, times in animals.items():
            ordered = sorted(times)
            n = 1+sum(y-x>20 for x,y in zip(ordered,ordered[1:]))
            assert n == len(P["groups"](times,20))
            if n>=3:
                adequate[day].add(name)
    flags = defaultdict(set)
    for tag,day in tags.items():
        v = votes[tag[5:]]
        modes = [k for k in v if v[k]==max(v.values())]
        proxy = modes[0] if len(modes)==1 and modes[0]!="0" else None
        for key,ok in dict(all_tags=True,no_votes=not v,multiple_IDs=len(v)>1,
                           tied_modes=len(modes)>1,zero_mode=modes==["0"],
                           named_mode=bool(proxy),mode_seen=proxy in seen[day],
                           mode_tail=proxy in dives[day],mode_three=proxy in adequate[day],
                           any_two_three=len(adequate[day])>=2,
                           proxy_and_rival=proxy in adequate[day] and len(adequate[day])>=2,
                           single_ID_and_rival=len(v)==1 and proxy in adequate[day]
                           and len(adequate[day])>=2).items():
            if ok:
                flags[key].add(tag)
            else:
                flags.setdefault(key,set())
    print("stage all_tags dates one_clock_tags dates two_clock_tags dates")
    for key,subset in flags.items():
        result = []
        for k in (0,1,2):
            daylist = [tags[t] for t in subset if not k or 1+int(tags[t] in P["LAG"])==k]
            result.extend([len(daylist),len(set(daylist))])
        print(key,*result)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
