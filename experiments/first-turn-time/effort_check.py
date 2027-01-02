"""Recount the pinned detector's starts by enumerating the samples it uses."""
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import calculate
from first import HERE, verified_source


def verify(codas, folder):
    files, parent = verified_source(codas,folder)
    observed = defaultdict(lambda: np.zeros(12,int))
    tags = parent.L.load(codas,[folder])
    assert set(t["tag"] for t in tags) == set(files)
    lengths = set()
    for tag in tags:
        name = tag["tag"]
        year = 2000 + int(name[2:4])
        day = date(year,1,1) + timedelta(days=int(name[5:8])-1)
        assert tuple(map(int,tag["date"].split("-"))) == (day.year,day.month,day.day)
        m = parent.L.s06.loadmat(files[name], variable_names=["p","fs"])
        fs = float(m["fs"].item())
        sample = np.arange(len(m["p"]))/fs
        second = np.floor(sample).astype(int)
        pad = int(10*fs)//2
        events = tag["acts"]["swims harder"]
        marks = np.flatnonzero(events[0]&events[1])
        rows = sorted((t,t+duration,own) for t,duration,own,*_ in tag["codas"])
        for k,(start,end,own) in enumerate(rows):
            if own or any(start-prev[1]<120 for prev in rows[:k]):
                continue
            l,r = int(start),int(end)+1
            if l-30<tag["start"]+10 or r+30>=tag["n"]:
                continue
            fields = observed[day]
            fields[0] += 1
            for side,lo in enumerate((r,l-30)):
                hi = lo+30
                eligible = 0
                for s in range(lo,hi):
                    direct = np.flatnonzero((second>=s)&(second<s+10))
                    raw = sample[max(0,direct[0]-pad):direct[-1]+1+pad]
                    fits = raw.min()>=lo and raw.max()<hi
                    eligible += int(fits)
                    if s not in marks:
                        continue
                    fields[1+side] += 1
                    if side:
                        fields[3:7] += [second[direct[-1]]>=l,second[direct[-1]]>=r,
                                        raw.max()>=l,raw.max()>=r]
                    else:
                        fields[7] += int(raw.min()<r)
                    fields[8+side] += int(second[direct[-1]]<hi)
                    fields[10+side] += int(fits)
                lengths.add((fs,eligible))
    table = np.array([observed[key] for key in sorted(observed)])
    out = (HERE/"effort.txt").read_text().splitlines()
    dates = [str(key)+" "+" ".join(map(str,observed[key])) for key in sorted(observed)]
    assert dates == [line for line in out if line.startswith("20")]
    print("all", len(dates), "dates agree", *table.sum(0))
    print("fs and starts with full support", sorted(lengths))
    for idx,label in [(1,"published"),(8,"ten seconds"),(10,"sensor samples")]:
        value = calculate(table[None,:,idx],table[None,:,idx+1])
        text = label+" ratio %.5f [%.5f, %.5f]" % tuple(v.item() for v in value)
        assert any(line.startswith(text) for line in out)
        print(text)


if __name__ == "__main__":
    verify(*sys.argv[1:])
