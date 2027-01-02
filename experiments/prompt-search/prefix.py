"""When can a list-based signal enter the one-second forecast? See PREFIX.md."""
import csv
import gzip
import hashlib
import io
from collections import defaultdict, deque
from pathlib import Path
import sys
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forecast as f
import numpy as np
from scipy.io import loadmat
from sources import HERE, files

SEC = 1_000_000
TAGS = {a for a,_ in f.DIR}


def load_clicks(folder):
    for line in (HERE/"clicks.sha256").read_text().splitlines():
        digest, name = line.split()
        with (folder/name).open("rb") as stream:
            if hashlib.file_digest(stream,"sha256").hexdigest()!=digest:
                raise ValueError(name)
    starts = defaultdict(list)
    with gzip.open(files(folder)[0],"rt") as stream:
        for r in csv.DictReader(stream):
            starts[r["ind"]].append(float(r["GMTtime"])-float(r["sfromtot"]))
    epochs = {a:round(np.median(starts[a])*1000)*1000 for a in TAGS}
    depth = epochs.copy()
    comparison = HERE.parent/"buzz-marks/recordings.csv"
    # Freeze this in-tree input too, after verifying the initial run.
    if hashlib.sha256(comparison.read_bytes()).hexdigest() != (
            "5ec623bc03c5932f72ee487e789265c23b5577be56702de17e02d575b8a2763a"):
        raise ValueError("recordings.csv")
    with comparison.open() as stream:
        for r in csv.DictReader(stream):
            a = r["recording"]
            if a in TAGS and a.startswith("sw19_") and r["second_zero"]:
                depth[a] = round(float(r["second_zero"])*SEC)
    want = {f'"{a}"'.encode():a for a in TAGS}
    raw = defaultdict(list)
    with (folder/"clall.txt").open("rb") as stream:
        next(stream)
        for line in stream:
            _,t,key,_ = line.split()
            if key in want:
                raw[want[key]].append(round(float(t)*SEC))
    lists = {k:np.unique(v) for k,v in raw.items()}
    detections = {}
    for number in [2,3]:
        with ZipFile(folder/f"individual{number}.zip") as archive:
            for a in sorted(TAGS):
                member = f"C_table_{a}.mat"
                if member in archive.namelist():
                    mat = loadmat(io.BytesIO(archive.read(member)),variable_names=["sfromtot"])
                    elapsed = mat["sfromtot"].ravel()
                    assert np.isfinite(elapsed).all() and a not in detections
                    detections[a] = np.unique(np.rint(elapsed*SEC).astype("i8"))
    print("raw A list rows and unique times")
    for a in sorted(TAGS):
        print(a,len(raw.get(a,[])),len(lists.get(a,[])))
    assert set(lists)==TAGS-{"sw19_244a"} and len(raw["sw19_259a"])==54580
    assert set(detections)=={a for a in TAGS if not a.startswith("sw19_")}
    return lists,detections,epochs,depth


def scan(clicks,n):
    """Streaming detector. No pending group is allowed to trigger early."""
    q = deque(maxlen=n+1)
    last = None
    for i,x in enumerate(clicks):
        if q and x-q[-1]>=100000:
            q.clear()
        q.append(x)
        if len(q)==n+1:
            if last is None or x-last>SEC:
                yield i-n,i
            last = x


def groups(clicks,n):
    slow = np.r_[0,np.cumsum(np.diff(clicks)>=100000)]
    j = np.flatnonzero(slow[n:]==slow[:-n])+n
    if len(j):
        j = j[np.r_[True,np.diff(clicks[j])>SEC]]
    i = j-n
    assert list(zip(i,j))==list(scan(clicks,n))
    gap = clicks[i]-clicks[i-1]
    return clicks[i],clicks[j],(i>0)&(gap>=200000)&(gap<=2*SEC)


def in_second(emissions, s):
    return emissions.searchsorted(s+SEC)>emissions.searchsorted(s)


def count(part, tag, group):
    starts, ends, regular = group
    s = part[:,1].astype("i8")*1000
    gold = part[:,27].astype(bool)
    onset = tag.buzz[tag.buzz.searchsorted(s[gold]//1000)]*1000
    assert np.all((s[gold]<=onset)&(onset<s[gold]+SEC))
    g = s[gold]
    first = in_second(starts,s)
    ready = in_second(ends,s)
    # Check half-open joins by assigning each emission to one UTC bin.
    for times, flags in [(starts,first),(ends,ready)]:
        bins = set(times//SEC)
        assert np.array_equal(flags,[x//SEC in bins for x in s])
    i = starts.searchsorted(g)
    active = i<starts.searchsorted(g+SEC)
    # A row can contain at most one completion. Do not assume unique first points.
    before, live, crosses = [np.zeros(len(g),dtype=bool) for _ in range(3)]
    tied, timely, previous = [np.zeros(len(g),dtype=bool) for _ in range(3)]
    for k in range(len(g)):
        t = g[k]+SEC
        if active[k]:
            sl = slice(i[k],starts.searchsorted(t))
            live[k] = np.any(ends[sl]<t)
            before[k] = np.any((ends[sl]<t)&(starts[sl]<onset[k]))
            crosses[k] = np.any(ends[sl]>=t)
        sl = slice(starts.searchsorted(onset[k]-1000),starts.searchsorted(onset[k]+1000,"right"))
        tied[k] = sl.stop>sl.start
        timely[k] = np.any(ends[sl]<t)
        previous[k] = np.any(regular[sl])
    assert np.array_equal(active,first[gold])
    counters = [len(s),gold.sum(),first.sum(),(first&gold).sum(),ready.sum(),(ready&gold).sum(),
                (first&ready&gold).sum(),(~first&~ready&gold).sum(),live.sum(),before.sum(),
                crosses.sum(),(crosses&~ready[gold]).sum(),tied.sum(),timely.sum(),previous.sum()]
    return np.array(counters),ready


def summarize(label,counts):
    pool = defaultdict(list)
    print(label,"rows cues first firstHit ready readyHit both neither same pre cross lost close timely prev")
    for d,c in counts.items():
        print(f.DIR[d][0],*c)
        pool[d//2].append(c)
    blocks = {g:sum(v) for g,v in pool.items()}
    passed = []
    for g,c in blocks.items():
        good = bool(2*c[5]>max(c[1],c[4]))
        passed.append(good)
        print("block",f.PAIRS[g][0],*c,good)
    largest = max(blocks,key=lambda g:blocks[g][1])
    print("total",*sum(blocks.values()),all(passed))
    print("without",f.PAIRS[largest][0],*sum(c for g,c in blocks.items() if g!=largest),
          all(v for g,v in zip(blocks,passed) if g!=largest))


def scenario(label,data,tags,clicks,epochs,n,move=0,refit=False):
    counts,masked = {},{}
    variants = [[],[],[]]
    for d,(a,_) in enumerate(f.DIR):
        part = data[data[:,0]==d]
        if a not in clicks:
            print(label,"no list",a,len(part),int(part[:,27].sum()))
            continue
        grp = groups(clicks[a]+epochs[a]+move*SEC,n)
        counts[d],masked[d] = count(part,tags[a],grp)
        if not refit:
            continue
        variants[0].append(part)
        for output,marks in zip(variants[1:],grp[:2]):
            copy = part.copy()
            for j,dt in enumerate((0,-21,21)):
                copy[:,27+j] = in_second(marks,part[:,1].astype("i8")*1000+dt*SEC)
            output.append(copy)
    summarize(label,counts)
    if refit:
        tables = [np.vstack(v) for v in variants]
        valid = []
        for g in range(7):
            flags = [m[m[:,0]//2==g,27] for m in tables]
            if all(x.any() and not x.all() for x in flags):
                valid.append(g)
        print("common blocks",*[f.PAIRS[g][0] for g in valid])
        if len(valid)>=4:
            for name,m in zip(("audit","first","completion"),tables):
                sub = m[np.isin(m[:,0]//2,valid)]
                f.Folds(sub).score(label+"-"+name,detail=True)
        else:
            print("abstain")
    return masked


def main(folder):
    tags,clean = f.load(folder)
    data = f.build(tags,clean)
    assert len(data)==95518 and data[:,27].sum()==805
    lists,marked,epoch,depth = load_clicks(folder)
    print("scores: votingBlocks decisions flags negativeSlopes wins",f.LABELS,"C-F cue",f.LABELS,"C-F")
    for gap,move in [(10,0),(5,0),(10,-1),(10,1)]:
        key = f"{gap}gaps{move:+d}s"
        a = scenario("list"+key,data,tags,lists,epoch,gap,move,move==0)
        b = scenario("marked"+key,data,tags,marked,epoch,gap,move)
        print("same decision completion overlap: tag cues list marked both")
        joined = []
        for d in b:
            gold = data[data[:,0]==d,27].astype(bool)
            row = [gold.sum(),(gold&a[d]).sum(),(gold&b[d]).sum(),(gold&a[d]&b[d]).sum()]
            print(f.DIR[d][0],*row)
            joined.append(row)
        print("shared",*np.sum(joined,axis=0))
    scenario("depth",data,tags,lists,depth,10,refit=True)
    print("verified scan for both gap counts and every clock")


if __name__=="__main__":
    main(Path(sys.argv[1]))
