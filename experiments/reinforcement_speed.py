"""Cross-fit simple corrections to speed, giving dates equal total weight."""
from argparse import ArgumentParser
from pathlib import Path
from random import Random
import runpy

m = runpy.run_path(str(Path(__file__).with_name("reinforcement.py")))
d = m["events"]
group = m["group"]


def measure(rows,root):
    errors = []
    for tag,block in group(rows,lambda r:r.c.tag).items():
        p = d["tag_data"](root,tag)["p"]
        for r in block:
            t = r.c.clicks[4]//d["STEP"]
            j = r.c.clicks[0]//d["STEP"]-1
            def velocity(i):
                return 4*(p[i]-p[i-50])
            assert abs(velocity(j)-20*r.x[4])<1e-10
            assert abs(velocity(j-200)-20*r.prior[4])<1e-10
            errors.append((r,r.y[0]-velocity(t),r.y[0]-velocity(j),r.y[3]-velocity(j-200)))
    assert [r[0] for r in errors]==rows
    return errors


def design(data,k):
    blocks = list(group(range(len(data)),lambda i:data[i][0].c.tag).values())
    residual = [r[k+1] for r in data]
    total = sum(sum(residual[i] for i in v)/len(v) for v in blocks)
    weight = [0]*len(data)
    for v in blocks:
        for i in v:
            weight[i] = 1/len(v)
    n = len(blocks)
    def score(labels,name=None):
        a = sum(weight[i] for i,x in enumerate(labels) if x)
        b = sum(weight[i]*residual[i] for i,x in enumerate(labels) if x)
        loss = [0.]*4
        absolute = [0.]*4
        for v in blocks:
            split = [i for i in v if labels[i]]
            num = a-len(split)/len(v)
            val = b-sum(residual[i] for i in split)/len(v)
            assert 0<num<n-1
            rest = total-sum(residual[i] for i in v)/len(v)
            common = rest/(n-1)
            base = (rest-val)/(n-1-num)
            call = val/num
            if name:
                print("fold",name,k,data[v[0]][0].c.tag,common,base,call,call-base)
                # Recompute the two group estimates from the training rows.
                for flag,pred in enumerate((base,call)):
                    train = [i for block in blocks if block is not v for i in block if labels[i]==flag]
                    avg = sum(residual[i]*weight[i] for i in train)/sum(weight[i] for i in train)
                    assert abs(avg-pred)<1e-10
            for i in v:
                x = residual[i]
                z = labels[i]
                diff = x-common
                aug = x-(call if z else base)
                loss[1] += diff*diff/len(v)
                loss[2] += aug*aug/len(v)
                if name:
                    err = (x,diff,aug,x-call*z)
                    for h,u in enumerate(err):
                        absolute[h] += abs(u)/len(v)
                        if h in (0,3):
                            loss[h] += u*u/len(v)
                    if name=="all":
                        print("case",k,data[i][0].c.row,z,weight[i]/n,*err)
        gain = 1-loss[2]/loss[1]
        if name:
            print("score",name,k,*[v/n for v in loss],gain,*[v/n for v in absolute])
            c = b/a
            optimum = (loss[0]-b*c)/n
            direct = sum(weight[i]*(u-c*labels[i])**2 for i,u in enumerate(residual))/n
            assert abs(direct-optimum)<1e-10
            print("bound",name,k,c,optimum,optimum if c>0 else loss[0]/n)
        return gain
    return score


def analyze(data,draws):
    labels = [r.c.split for r,*_ in data]
    fits = [design(data,k) for k in range(3)]
    obs = [f(labels,"all") for f in fits]
    def subset(block,name):
        design(block,0)([r.c.split for r,*_ in block],name)
    for tag in sorted({r.c.tag for r,*_ in data}):
        subset([u for u in data if u[0].c.tag!=tag],"omit-"+tag)
    last,thin = {},[]
    for u in data:
        tag,now = u[0].c.tag,u[0].c.clicks[4]
        if now-last.get(tag,-100*d["SEC"])>=20*d["SEC"]:
            thin.append(u)
            last[tag] = now
    print("spaced",len(thin))
    subset(thin,"spaced")
    rng = Random(82731)
    cells = group(range(len(data)),lambda i:data[i][0].c.rec)
    mobile = [v for v in cells.values() if len({labels[i] for i in v})>1]
    tails = [1]*4
    for j in range(draws):
        v = labels.copy()
        for block in mobile:
            step = rng.randrange(len(block))
            for i,index in enumerate(block):
                v[index] = labels[block[i-step]]
        current,prior,earlier = [f(v) for f in fits]
        best = max(current,prior)
        for k in range(2):
            tails[k] += int(best>=obs[k]-1e-12)
            tails[k+2] += int(best-earlier>=obs[k]-obs[2]-1e-12)
    print("tails",len(mobile),sum(map(len,mobile)),*tails,draws+1)


if __name__=="__main__":
    p = ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("--draws",type=int,default=9999)
    args = p.parse_args()
    analyze(measure(m["collect"](args.data),args.data),args.draws)
