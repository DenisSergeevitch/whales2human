"""Second plan. Transfer fixed decisions to T-993's two descriptive blocks."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
import sys

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hidden_position as main
import hidden_position_check as check


HERE = Path(__file__).resolve().parent
BIRTH = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
SHEETS = "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a"
PREVIOUS = "b8602b645191ec6ba4e144e53002d84f91c0eab565dc659f308a61a7a120b3ce"


def inventory(paths):
    birth, *folders = paths
    assert sha256(birth.read_bytes()).hexdigest() == BIRTH
    def manifest(name, pin):
        m = HERE / (name + ".sha256")
        assert sha256(m.read_bytes()).hexdigest() == pin
        return {Path(p).name: h for line in m.read_text().splitlines()
                for h, p in [line.split()] if p.endswith(".xls")}
    sheets = manifest("paired-opening", SHEETS)
    prev = manifest("coda-sonar", PREVIOUS)
    assert len(sheets) == 33 and len(prev) == 12 and prev.items() <= sheets.items()
    result = []
    for name in sorted(sheets, key=lambda n: (n not in prev, n)):
        path = next(root / name for root in folders if (root / name).is_file())
        assert sha256(path.read_bytes()).hexdigest() == sheets[name]
        result.append((name in prev, path))
    return result


def load(paths):
    groups, prior = defaultdict(list), defaultdict(list)
    for old,path in inventory(paths):
        s = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i,row in enumerate(s.get_rows(),1):
            times = [Decimal(str(c.value)) for c in row if c.ctype==2]
            v = [b-a for a,b in pairwise(times)]
            if len(v)<6 or min(v[:6])<=0:
                continue
            if not old:
                if any(k!=path and all(abs(a-b)<Decimal(".002") for a,b in zip(v,u))
                       for k,u in prior[len(v)]):
                    continue
                groups[path.stem[:6]].append((path.stem,i,v[:6]))
            prior[len(v)].append((path,v))
    with paths[0].open(encoding="utf-8-sig") as stream:
        for i,row in enumerate(csv.DictReader(stream),2):
            g = [Decimal(row[f"ICI{j}"]) for j in range(1,7)]
            if min(g)>0:
                groups["S05"].append((row["Recording"],i,g))
    assert {name:len(calls) for name,calls in groups.items()}=={
        "S05":386,"CETI22":1,"CETI23":146}
    return {name:calls for name,calls in groups.items() if len(calls)>=2}


def evaluate(key, records):
    names, lines, original = zip(*records)
    g = np.array(original,float)
    correct = main.score(g)
    clocks = [list(accumulate(v,initial=Decimal(0))) for v in original]
    for j in range(1,6):
        choices = np.array([list(check.choose(t[:j]+t[j+1:])) for t in clocks])
        np.testing.assert_array_equal(choices.transpose(0,2,1),main.choose(main.erase(g,j-1)))
    assert len(set(names))==17
    gains = correct[:,:,1:]-correct[:,:,:1]
    omitted = np.stack([gains[np.array(names)!=n].mean((0,1)) for n in sorted(set(names))])
    scores = correct.mean((0,1))
    print("baseline",key,len(names),len(set(names)),round(scores[0],9),
          *np.round(correct[:,:,0].mean(0),9))
    for j,name in enumerate(main.KEYS):
        x = gains[:,:,j]
        values = [scores[j+1],x.mean(),omitted[:,j].min(),omitted[:,j].max(),
                  x[:,1:4].mean(),*x.mean(0)]
        print("test",key,name,*np.round(values,9))
        if x.min()<0:
            row,slot = np.unravel_index(x.argmin(),x.shape)
            print("miss",key,name,names[row],lines[row],int(slot+2),*correct[row,slot,[0,j+1]])
    # Click 2 was highlighted after looking at the position scores.
    # Uniform tie credit among up to five choices is a multiple of 1/60.
    units = np.rint(gains[:,0,:]*60).astype(int)
    np.testing.assert_allclose(units, gains[:,0,:]*60, atol=1e-10, rtol=0)
    files = sorted(set(names))
    without = np.stack([units[np.array(names)!=f].mean(0)/60 for f in files])
    for j,name in enumerate(main.KEYS):
        print("second",key,name,round(without[:,j].min(),9),round(without[:,j].max(),9))
        for f,v in zip(files,without[:,j]):
            if v>=0:
                print("second exception",key,name,f,round(v,9))
    return len(records)*5*18


if __name__=="__main__":
    groups = load(list(map(Path,sys.argv[1:])))
    print("checked choices",sum(evaluate(key,calls) for key,calls in groups.items()))
