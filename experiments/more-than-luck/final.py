"""final.csv: reader A, but for the rows settled by hand. Reasons: decisions.md"""
import csv
E="experiments/more-than-luck/"
A={}
rows=[r for r in csv.reader(open(E+"a.csv"))][1:]; B=[r for r in csv.reader(open(E+"b.csv"))][1:]
SET={}
for l in open(E+"decisions.csv"):
    r=l.strip().split(",")
    if r[0].isdigit(): SET.setdefault(r[0],[]).append(r[:9])
out=[]; done=set()
for r in rows:
    if r[0] in SET:
        if r[0] not in done: out+=SET[r[0]]; done.add(r[0])
    else: out.append(r)
assert done==set(SET), set(SET)-done
# after review: the limit and the sides of every listener test come from its plan (limits.csv), not from the row
LIM={(r["row"],r["p"]):r for r in csv.DictReader(open(E+"limits.csv"))}
used=set()
for r in out:
    if r[1]=="listener" and r[2]=="yes" and r[3]!="none":
        x=LIM[r[0],r[3]]; r[4],r[5]=x["limit"],x["sides"]; used.add((r[0],r[3]))
assert used==set(LIM), set(LIM)-used
with open(E+"final.csv","w") as f:
    f.write("row,question,planned,p,limit,sides,direction,recordings,passed\n"); f.writelines(",".join(r)+"\n" for r in out)
print(len(out),"tests,",len(done),"rows settled by hand,",len(LIM),"listener tests with the limit of their plan")
