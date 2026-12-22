"""Listed starts on the recipient's own tag around the primary tilt alarms."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import csv
import io
import runpy
import sys

import numpy as np


def checked(p,pin):
    if not __debug__ or p.is_symlink() or not p.is_file() or p.stat().st_size>30_000_000:
        raise ValueError("Check file and enable assertions")
    raw = p.read_bytes()
    if sha256(raw).hexdigest()!=pin:
        raise ValueError("Check version")
    return raw.decode("utf-8-sig")


def tables(root,w):
    for source,file,pin in (
        ("S01","S01/sperm-whale-dialogues.csv",
         "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
        ("S19A","S19A/retagged.csv",
         "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")):
        starts = defaultdict(list)
        for row in csv.DictReader(io.StringIO(checked(root/file,pin))):
            tag = row.get("Tag",row["REC"][:6])[2:]
            if D(row["TsTo"]) < w.STOP.get(tag,10**6):
                starts[tag].append(D(row["TsTo"]))
        yield source,starts


def alerts(w,data):
    for a,b in w.PAIRS:
        x,y = w.align(data,(a,b))
        for first,second,actor,other in [(a,b,x,y),(b,a,y,x)]:
            view = w.extract(first,second,actor,other,data[b].start)
            for i in np.flatnonzero(view.cues[:,0]):
                t = int(view.t[i])
                end = None
                if view.hit[i]:
                    high = other.z[t+1:t+11]>=other.z[t]+3
                    end = t+1+int(np.flatnonzero(high[:-1]&high[1:])[0])
                yield second,t-2,end


def overlap(alarms,starts,w,delta=0,skip=True):
    counts = Counter()
    for tag,u,end in alarms:
        if not starts[tag]:
            counts["absent"] += 1
            continue
        times = [s+D(str(w.OFFSET.get(tag,0)))+D(str(delta))
                 +(D("11.23") if tag=="091a" and s>6432 and skip else 0)
                 for s in starts[tag]]
        # Include the boundaries in both checks to favor a possible overlap.
        before = [s for s in times if u-30<=s<=u-2]
        counts["with table"] += 1
        counts["inside listing range"] += min(times)<=u-30 and u+12<=max(times)
        if end is not None:
            counts["hit inside range"] += min(times)<=u-30 and u+12<=max(times)
        counts["before"] += bool(before)
        if before:
            counts["recipient "+tag] += 1
        counts["listed"] += len(before)
        if end is not None:
            counts["hits"] += 1
            counts["hit before"] += bool(before)
            counts["between"] += any(u<=s<=end for s in times)
            # Cover the excluded 2 s and the entire response window as well.
            counts["broad"] += any(u-30<=s<=u+12 for s in times)
            counts["within minute"] += any(u-60<=s<=u+60 for s in times)
    return dict(counts)


if __name__=="__main__":
    root = Path(sys.argv[1])
    path = Path(__file__).with_name("tilt_warning.py")
    checked(path,"b35331f524ef9c03ed4799182b7e83312cc341334a822bb4d80c138bf882647d")
    w = SimpleNamespace(**runpy.run_path(str(path)))
    streams = w.read(root,path.parent/"after-tagging"/"inputs.sha256")
    alarms = list(alerts(w,streams))
    assert len(alarms)==86 and sum(t is not None for _,_,t in alarms)==2
    inputs = dict(tables(root,w))
    x,y = [sorted(d["133a"]) for d in inputs.values()]
    assert len(x)==len(y)==52 and all(abs(a-b-D("7446.3355"))<D(".0001")
                                      for a,b in zip(x,y))
    for label,starts in inputs.items():
        print(label,"absent",sorted({tag for tag,_,_ in alarms if not starts[tag]}))
        if label=="S01":
            print("uncorrected 133a",overlap(alarms,starts,w))
            starts["133a"] = [s-D("7446.3355") for s in starts["133a"]]
        for shift in (-1,0,1):
            print(label,shift,overlap(alarms,starts,w,shift))
        print("omit 091a skip correction",overlap(alarms,starts,w,skip=False))
