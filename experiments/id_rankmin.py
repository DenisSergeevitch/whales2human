"""Forward two-rank sensitivity using the original paired-profile eligibility."""
import csv
from pathlib import Path
import runpy
from statistics import mean, median
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).parent
views = runpy.run_path(str(HERE/'paired-profiles/views.py'))
models = runpy.run_path(str(HERE/'paired-profiles/models.py'))


def estimate(train, current, side, minimum):
    pairs = sorted((p[side],p[1-side]) for p in train)
    cuts = []
    for split in range(minimum,len(pairs)-minimum+1):
        if pairs[split-1][0] == pairs[split][0]:
            continue
        centers = []
        cost = 0
        for group in (pairs[:split],pairs[split:]):
            x,y = zip(*group)
            mid = median(x)
            cost += sum(abs(v-mid) for v in x)
            centers.append((mid,median(y)))
        cuts.append((cost,split,centers))
    if not cuts:
        return None
    low,high = min(cuts)[2]
    x = current[side]
    rank = int(abs(x-high[0]) < abs(x-low[0]))
    return rank, (low,high)[rank][1], x+median(b-a for a,b in pairs)


def forward(bout):
    _, records = models['evaluate'](bout)
    for row,current,fits,n in records:
        train = [r.values() for r in bout if r.values() is not None
                 and all(end<start for end,start in zip(r.end,row.start))]
        assert len(train)==n
        results = {}
        for m in (3,4,5):
            pair = [estimate(train,current,s,m) for s in (0,1)]
            if None in pair:
                continue
            errors = []
            for s,(rank,pred,offset) in enumerate(pair):
                if m==3:
                    values,ranks,_ = models['predict'](fits[s],current[s])
                    assert (rank,pred,offset)==(ranks[0]-1,values[1],values[4])
                target = current[1-s]
                errors.extend((abs(pred-target),abs(offset-target)))
            results[m] = (pair[0][0],pair[1][0],*errors)
        assert 3 in results
        yield results


def summary(bout, rows, required, m):
    pool = [r for r in rows if required in r]
    a,b,*errors = zip(*(r[m] for r in pool))
    n = len(pool)
    changes = [sum(r[m][s]!=r[3][s] for r in pool) for s in (0,1)]
    return [bout,required,m,len(rows),n,len(rows)-n,n-sum(a),sum(a),n-sum(b),sum(b),
            sum(x!=y for x,y in zip(a,b)),*changes,*(f'{mean(z):.6f}' for z in errors)]


def audit(root):
    checks = [
        [(0,15,15,4.116667,3.5)]*3,
        [(8,8,0,4.866667,11.816667),(1,8,7,4.866667,4.933333),(1,8,7,4.866667,4.366667)]
    ]
    for k,(_,bout) in enumerate(views['prepare'](root)):
        rows = list(forward(bout))
        assert len(rows)==[22,21][k]
        for m,want in zip((3,4,5),checks[k]):
            z = summary(k+1,rows[-15:],m,m)
            assert z[4]==15 and (z[10],z[7],z[9],float(z[13]),float(z[15]))==want
        for required in (3,4,5):
            for m in range(3,required+1):
                yield summary(k+1,rows,required,m)


if __name__ == '__main__':
    source = Path(sys.argv[1]).resolve()
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/'S19A').symlink_to(source/'S19A',target_is_directory=True)
        (root/'pairs.csv').symlink_to(source/'coda-pairs-62225543.csv')
        output = list(audit(root))
    with (HERE/'id-rankmin.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(('bout eligible_min fit_min forward compared omitted low_a high_a low_b high_b '
                      'disagree changes_a changes_b mae_ab offset_ab mae_ba offset_ba').split())
        out.writerows(output)
