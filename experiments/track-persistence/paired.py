"""Paired count generator for track persistence. Does not compute test results."""
from hashlib import sha256
import argparse
import csv
import gzip
import json
from pathlib import Path
import struct
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"pause-sensitivity"))
from replay import Counter, check, shift, table, dump

N = 200
ARMS = ["uncut", "case20", "track20", "case10", "track10"]
DROP = ["1706-41", "1706-285", "1705-264"]
FIELDS = ("eligible paths selected chosen_paths removed empty_cut lost_links new_links "
          "later lost_later lost_after_selection selected_to_pause new_pause paired_after "
          "all_pauses all_losses selected_unlinked").split()
BASE = "5c33c4d4c33ae69d023193bcab58c31d1f440664a8971a88a531c6dfe805b36b"


def digest(data):
    return sha256(data).hexdigest()


def baseline(folder):
    assert digest((folder/"observed.i32").read_bytes()) == BASE
    groups, cubes, _ = check(folder)
    assert len(groups)==28 and all(v in groups for v in DROP)
    return groups, cubes[2:6]


def single(counter, k):
    rng = np.random.default_rng((20261225, 2256, k))
    moves = [float(shift(rng)) for item in counter.data]
    cases = []
    counter.command(4)
    for d, (name, group, _, _) in zip(moves, counter.data):
        counter.job.stdin.write(struct.pack("<d", d))
        counter.job.stdin.flush()
        n = int(counter.receive(1)[0])
        assert 0 <= n < 100000
        first = {}
        for row, origin, anchor, t in struct.iter_unpack("<iiid", counter.read(20*n)):
            u = float(rng.random())
            l = t+rng.uniform(.3, 2)
            h = l+rng.uniform(4.5, 8)
            shared = first.setdefault(origin,u)
            counter.job.stdin.write(struct.pack("<ddd",u,l,h))
            cases.append(dict(table=name, row=row, origin=origin, anchor=anchor,
                              case20=int(u<.2), track20=int(shared<.2),
                              case10=int(u<.1), track10=int(shared<.1), l=l, h=h))
        counter.job.stdin.flush()
    assert int(counter.receive(1)[0]) == len(FIELDS)
    metrics = counter.receive(5, counter.n, len(FIELDS))
    cubes = counter.receive(5, 4, 1000, counter.n, 4)
    verify(cubes, metrics)
    totals = metrics.sum(1)
    assert np.all(totals[:, FIELDS.index("eligible")]==len(cases))
    for a, tag in enumerate(ARMS[1:], 1):
        assert sum(c[tag] for c in cases)==totals[a, FIELDS.index("selected")]
        assert len({(c["table"],c["origin"]) for c in cases if c[tag]})==totals[a, 3]
    return metrics, cubes, moves, cases


def verify(q, m):
    assert q.shape==(5,4,1000,28,4) and m.shape==(5,28,len(FIELDS))
    assert q.min()>=0 and q.max()<=65535 and m.min()>=0
    assert np.all(q[...,0]+q[...,1]<=q[...,2]) and np.all(q[...,3]<=q[...,2])
    use = lambda label: m[:,:,FIELDS.index(label)]
    assert not np.any(use("lost_links")[0]) and not np.any(use("new_links")[0])
    assert np.array_equal(use("paired_after"), q[:,0,0,:,2])
    assert np.array_equal(use("all_pauses"), q[:,0,0,:,0])
    assert np.array_equal(use("all_losses"), q[:,0,0,:,1])
    assert np.all(use("eligible")==q[0,0,0,:,2])
    assert np.all(use("paired_after")==use("eligible")-use("lost_links")+use("new_links"))
    assert np.all(use("selected_unlinked")+use("selected_to_pause")<=use("selected"))
    assert np.all(use("new_pause")<=use("selected_to_pause"))
    assert np.all(use("lost_later")<=use("later"))
    for f in ("paths", "eligible", "later"):
        assert np.all(use(f)==use(f)[0])
    for f in ("removed", "selected", "chosen_paths"):
        assert not np.any(use(f)[0])
        assert np.all(use(f)[1:3]>=use(f)[3:])
    assert np.all(use("chosen_paths")[[2,4]]<=use("chosen_paths")[[1,3]])


def read_trial(folder,k):
    record=json.loads((folder/f"seed{k:03}.json").read_text())
    assert record["index"]==k
    data=gzip.decompress((folder/f"seed{k:03}.gz").read_bytes())
    assert digest(data)==record["count_sha256"]
    q=np.frombuffer(data,dtype="<u2").reshape(5,4,1000,28,4)
    m=np.array(record["metrics"],np.int32)
    verify(q,m)
    return q, m


def batch(root,program,restored,folder,start,end):
    assert 0<=start<end<=N
    groups,_=baseline(restored)
    reader=Counter(root,program)
    assert reader.groups==groups
    folder.mkdir(exist_ok=True)
    header=dict(groups=groups, metrics=FIELDS, arms=ARMS, observed=BASE,
                reference_shifts=digest(reader.refs.tobytes()))
    manifest=folder/"shape.json"
    if manifest.exists():
        assert header==json.loads(manifest.read_text())
    else:
        dump(manifest,header)
    for k in range(start,end):
        dest=folder/f"seed{k:03}.gz"
        side=folder/f"seed{k:03}.json"
        assert not dest.exists() and not side.exists()
        m,q,moves,cases=single(reader,k)
        if k==0:
            table(folder/"first-private.tsv",cases)
        data=q.astype("<u2").tobytes()
        with dest.open("xb") as f:
            f.write(gzip.compress(data,compresslevel=1,mtime=0))
        dump(side,dict(index=k,count_sha256=digest(data),metrics=m.tolist(),
                       moves_sha256=digest(np.array(moves,dtype="<f8").tobytes()),
                       cases_sha256=digest(json.dumps(cases,sort_keys=True).encode())))
        q2,m2=read_trial(folder,k)
        assert np.array_equal(q2,q) and np.array_equal(m2,m)
        print(k,digest(data),flush=True)
    reader.close()


if __name__=="__main__":
    assert __debug__ and np.__version__=="1.26.4"
    p=argparse.ArgumentParser(description=__doc__)
    for param in ["root","program","restored","folder"]:
        p.add_argument(param,type=Path)
    p.add_argument("start",type=int)
    p.add_argument("end",type=int)
    batch(**vars(p.parse_args()))
