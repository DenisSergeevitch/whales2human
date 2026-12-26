"""Reproduce only the T-429 membership. Do not call the legacy scorers."""
import argparse
from collections import Counter
import csv
import gc
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


SOURCES = {
    "heard_call.py":"66957ed5989a64a1634e6f896cb9807b5195ffb9b44ee955aba3b04e8d280c80",
    "stillness.py":"d7b54667808defb25649016fb7e04246e579f5880240de8f942400812cc403fa",
    "stillness_check.py":"29667fac7914fb970298d0a221cbbdc8432fbf9bf594c5a345cdc12f7f057159",
    "heard-call.sha256":"04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3",
}


def original(root,h):
    """T-429 exact matching calls and matched control index ticks.
    Selection follows stillness.select up to calculations of the outcome.
    """
    tags,spent,_ = h.read(root)
    records = {}
    done = {}
    for name in ("fresh","rest"):
        _,like,least = h.RULES[name]
        for label,tag in tags.items():
            last = -np.inf
            blocked = [] if name=="fresh" else done.get(label,[])
            iteration = h.moments(tag,name,np.array(spent.get(label,[])),
                                  done=np.array(blocked))
            for t,row,options in iteration:
                if tag.talks(t) or t<last+4 or not tag.covered(t):
                    continue
                found = tag.matched(t,options,like)
                if len(found)<least:
                    continue
                last = t
                records[name,row] = tuple(found)
                if name=="fresh":
                    done.setdefault(label,[]).append(t)
    return records


def secondary(root,check):
    """The repository's independent membership rule, no scores."""
    records = {}
    ids = {}
    with (root/"S19A/retag.csv").open(encoding="utf-8-sig",newline="") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            ids.setdefault((r["Tag"],float(r["TsTo"])),[]).append(i)
    for g in check.load(root):
        lead = check.behind_lead(g)
        first = check.against_moments(g,[(lead,13)],60,check.MAIN,.3,3,Counter())
        rest = check.against_moments(g,[(lead,13),(first,4)],300,check.MAIN,.5,2,Counter())
        for name,found in (("fresh",first),("rest",rest)):
            for t,places in found.items():
                candidates = ids[g.name,t]
                assert len(candidates)==1
                records[name,candidates[0]] = tuple(check.index(q) for q in places)
    return records


def old_roster(root,ref,confirm=True):
    for file,want in SOURCES.items():
        if sha256((ref/file).read_bytes()).hexdigest()!=want:
            raise ValueError("Version mismatch in "+file)
    sys.path.insert(0,str(ref.resolve()))
    import stillness,stillness_check
    a = original(root,stillness)
    gc.collect()
    assert len({i for _,i in a})==599
    for label,n,m in (("fresh",302,1653),("rest",297,1357)):
        group=[v for (k,i),v in a.items() if k==label]
        assert (len(group),sum(map(len,group)))==(n,m)
        print(label,"calls",n,"comparisons",m,flush=True)
    serialized = "".join(f"{k} {i}\n" for k,i in sorted(a))
    print("Selection SHA256",sha256(serialized.encode("ascii")).hexdigest(),flush=True)
    if confirm:
        b = secondary(root,stillness_check)
        print("secondary only",sorted(b.keys()-a.keys()))
        print("original only",sorted(a.keys()-b.keys()))
        print("different comparator lists",sum(b[k]!=a[k] for k in a if k in b))
        assert set(a)==set(b)
    return a


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path)
    parser.add_argument("--ref",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--save",type=Path,help="Optional local row keys, do not publish")
    args=parser.parse_args()
    rows=old_roster(args.data,args.ref)
    if args.save is not None:
        args.save.write_text("".join(f"{k} {i}\n" for k,i in sorted(rows)))
